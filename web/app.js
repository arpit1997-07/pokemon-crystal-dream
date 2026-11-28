(() => {
    "use strict";

    const SCREEN_WIDTH = 160;
    const SCREEN_HEIGHT = 144;
    const SAMPLE_RATE = 44100;
    const AUDIO_FRAMES = 2048;
    const CPU_TICKS_PER_SECOND = 4194304;
    const ROM_URL = "/rom/crystal_dream.gbc";

    const canvas = document.getElementById("screen");
    const ctx = canvas.getContext("2d", { alpha: false });
    const imageData = ctx.createImageData(SCREEN_WIDTH, SCREEN_HEIGHT);
    const startOverlay = document.getElementById("start-overlay");
    const rerollToast = document.getElementById("reroll-toast");

    let moduleInstance = null;
    let emulatorPtr = 0;
    let joypadPtr = 0;
    let audioCtx = null;
    let scriptNode = null;
    let audioStarted = false;
    let isRerolling = false;
    let animationFrameId = null;
    let lastTimestamp = 0;

    // Ring buffer for stereo 44.1 kHz WebAudio output
    const RING_CAPACITY = SAMPLE_RATE * 2; // 1 second stereo float capacity
    const ringBuffer = new Float32Array(RING_CAPACITY);
    let ringRead = 0;
    let ringWrite = 0;
    let ringCount = 0;

    function pushAudioSamples(uint8StereoPtr, byteLength) {
        if (!moduleInstance || byteLength <= 0) return;
        const src = new Uint8Array(moduleInstance.HEAPU8.buffer, uint8StereoPtr, byteLength);
        // binjgb outputs unsigned 8-bit stereo PCM (L, R)
        for (let i = 0; i < src.length; i++) {
            if (ringCount >= RING_CAPACITY) {
                // Drop oldest sample on overflow to stay low-latency
                ringRead = (ringRead + 1) % RING_CAPACITY;
                ringCount--;
            }
            ringBuffer[ringWrite] = (src[i] - 128) / 128.0;
            ringWrite = (ringWrite + 1) % RING_CAPACITY;
            ringCount++;
        }
    }

    function initAudio() {
        if (audioStarted) {
            if (audioCtx && audioCtx.state === "suspended") {
                audioCtx.resume();
            }
            return;
        }

        const AudioContextClass = window.AudioContext || window.webkitAudioContext;
        if (!AudioContextClass) return;

        audioCtx = new AudioContextClass({ sampleRate: SAMPLE_RATE });
        scriptNode = audioCtx.createScriptProcessor(AUDIO_FRAMES, 0, 2);
        scriptNode.onaudioprocess = (event) => {
            const left = event.outputBuffer.getChannelData(0);
            const right = event.outputBuffer.getChannelData(1);
            const frames = left.length;

            for (let i = 0; i < frames; i++) {
                if (ringCount >= 2) {
                    left[i] = ringBuffer[ringRead];
                    ringRead = (ringRead + 1) % RING_CAPACITY;
                    right[i] = ringBuffer[ringRead];
                    ringRead = (ringRead + 1) % RING_CAPACITY;
                    ringCount -= 2;
                } else {
                    left[i] = 0;
                    right[i] = 0;
                }
            }
        };

        scriptNode.connect(audioCtx.destination);
        if (audioCtx.state === "suspended") {
            audioCtx.resume();
        }
        audioStarted = true;
    }

    function dismissOverlay() {
        if (!startOverlay.classList.contains("dismissed")) {
            startOverlay.classList.add("dismissed");
        }
        initAudio();
    }

    function destroyEmulator() {
        if (animationFrameId !== null) {
            cancelAnimationFrame(animationFrameId);
            animationFrameId = null;
        }
        if (joypadPtr && moduleInstance) {
            moduleInstance._joypad_delete(joypadPtr);
            joypadPtr = 0;
        }
        if (emulatorPtr && moduleInstance) {
            moduleInstance._emulator_delete(emulatorPtr);
            emulatorPtr = 0;
        }
        ringRead = 0;
        ringWrite = 0;
        ringCount = 0;
    }

    async function loadRomIntoEmulator(romBytes) {
        destroyEmulator();

        const romPtr = moduleInstance._malloc(romBytes.length);
        moduleInstance.HEAPU8.set(romBytes, romPtr);

        emulatorPtr = moduleInstance._emulator_new_simple(
            romPtr,
            romBytes.length,
            SAMPLE_RATE,
            AUDIO_FRAMES
        );
        moduleInstance._free(romPtr);

        if (!emulatorPtr) {
            throw new Error("Failed to initialize binjgb emulator instance.");
        }

        joypadPtr = moduleInstance._joypad_new();
        moduleInstance._emulator_set_default_joypad_callback(emulatorPtr, joypadPtr);

        // Automatically advance past the Game Freak / Title screen on fresh boot if desired
        // so the player enters Mt. Silver smoothly
        lastTimestamp = performance.now();
        animationFrameId = requestAnimationFrame(stepFrame);
    }

    function renderVideoFrame() {
        const frameBufPtr = moduleInstance._get_frame_buffer_ptr(emulatorPtr);
        const frameBufSize = moduleInstance._get_frame_buffer_size(emulatorPtr);
        const src = new Uint8Array(moduleInstance.HEAPU8.buffer, frameBufPtr, frameBufSize);
        imageData.data.set(src);
        ctx.putImageData(imageData, 0, 0);
    }

    function drainAudioBuffer() {
        const audioBufPtr = moduleInstance._get_audio_buffer_ptr(emulatorPtr);
        const audioBufSize =
            typeof moduleInstance._get_audio_buffer_size === "function"
                ? moduleInstance._get_audio_buffer_size(emulatorPtr)
                : typeof moduleInstance._get_audio_buffer_capacity === "function"
                    ? moduleInstance._get_audio_buffer_capacity(emulatorPtr)
                    : AUDIO_FRAMES * 2;
        if (audioBufPtr && audioBufSize > 0) {
            pushAudioSamples(audioBufPtr, audioBufSize);
        }
    }

    function stepFrame(now) {
        if (!emulatorPtr || !moduleInstance) return;

        const elapsedSec = Math.min((now - lastTimestamp) / 1000, 0.05);
        lastTimestamp = now;

        const targetTicks = moduleInstance._emulator_get_ticks_f64(emulatorPtr) +
            elapsedSec * CPU_TICKS_PER_SECOND;

        while (true) {
            const event = moduleInstance._emulator_run_until_f64(emulatorPtr, targetTicks);
            if (event & 1) {
                renderVideoFrame();
            }
            if (event & 2) {
                drainAudioBuffer();
            }
            if (event & 4) {
                break;
            }
        }

        animationFrameId = requestAnimationFrame(stepFrame);
    }

    function setButtonState(code, isDown) {
        if (!joypadPtr || !moduleInstance) return;
        switch (code) {
            case "ArrowUp":
                moduleInstance._set_joyp_up(joypadPtr, isDown);
                break;
            case "ArrowDown":
                moduleInstance._set_joyp_down(joypadPtr, isDown);
                break;
            case "ArrowLeft":
                moduleInstance._set_joyp_left(joypadPtr, isDown);
                break;
            case "ArrowRight":
                moduleInstance._set_joyp_right(joypadPtr, isDown);
                break;
            case "KeyA":
                moduleInstance._set_joyp_A(joypadPtr, isDown);
                break;
            case "KeyS":
                moduleInstance._set_joyp_B(joypadPtr, isDown);
                break;
            case "Enter":
                moduleInstance._set_joyp_start(joypadPtr, isDown);
                break;
            case "ShiftLeft":
            case "ShiftRight":
                moduleInstance._set_joyp_select(joypadPtr, isDown);
                break;
            default:
                break;
        }
    }

    async function fetchRomBytes() {
        const response = await fetch(`${ROM_URL}?t=${Date.now()}`, { cache: "no-store" });
        if (!response.ok) {
            throw new Error(`ROM fetch failed (${response.status})`);
        }
        const buffer = await response.arrayBuffer();
        return new Uint8Array(buffer);
    }

    async function rerollSeed() {
        if (isRerolling) return;
        isRerolling = true;
        rerollToast.classList.remove("hidden");

        try {
            const res = await fetch("/api/reroll", { method: "POST" });
            if (!res.ok) {
                throw new Error(`Reroll request failed (${res.status})`);
            }
            const romBytes = await fetchRomBytes();
            await loadRomIntoEmulator(romBytes);
        } catch (err) {
            console.error("Seed reroll failed:", err);
        } finally {
            isRerolling = false;
            rerollToast.classList.add("hidden");
        }
    }

    window.addEventListener("keydown", (e) => {
        if (
            e.code === "ArrowUp" ||
            e.code === "ArrowDown" ||
            e.code === "ArrowLeft" ||
            e.code === "ArrowRight"
        ) {
            e.preventDefault();
        }

        dismissOverlay();

        if (e.code === "KeyR" && !e.repeat) {
            rerollSeed();
            return;
        }

        setButtonState(e.code, 1);
    });

    window.addEventListener("keyup", (e) => {
        setButtonState(e.code, 0);
    });

    startOverlay.addEventListener("click", () => {
        dismissOverlay();
    });

    async function bootstrap() {
        if (typeof Binjgb !== "function") {
            throw new Error("Binjgb WASM runtime not loaded. Ensure web/vendor/binjgb.js exists.");
        }
        moduleInstance = await Binjgb({
            locateFile: (file) => `/vendor/${file}`,
        });
        const romBytes = await fetchRomBytes();
        await loadRomIntoEmulator(romBytes);
    }

    bootstrap().catch((err) => {
        console.error("Emulator bootstrap error:", err);
    });
})();