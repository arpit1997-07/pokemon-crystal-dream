FROM debian:bookworm-slim AS builder

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    curl \
    git \
    libpng-dev \
    pkg-config \
    python3 \
    && rm -rf /var/lib/apt/lists/*

# Build and install rgbds from source
RUN git clone --depth 1 --branch v0.8.0 https://github.com/gbdev/rgbds.git /tmp/rgbds && \
    make -C /tmp/rgbds -j"$(nproc)" && \
    make -C /tmp/rgbds install && \
    rm -rf /tmp/rgbds

WORKDIR /app

# Shallow clone pret/pokecrystal
RUN git clone --depth 1 https://github.com/pret/pokecrystal.git /app/pokecrystal

COPY scripts/ /app/scripts/
COPY web/ /app/web/
COPY server.py /app/server.py

# Fetch binjgb WASM assets and compile the initial randomized ROM
RUN mkdir -p /app/web/vendor /app/web/rom && \
    curl -fsSL "https://binji.github.io/binjgb/binjgb.js" -o /app/web/vendor/binjgb.js && \
    curl -fsSL "https://binji.github.io/binjgb/binjgb.wasm" -o /app/web/vendor/binjgb.wasm && \
    python3 /app/scripts/generate_seed.py

FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PORT=8080 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    git \
    libpng-dev \
    python3 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /usr/local/bin/rgb* /usr/local/bin/
COPY --from=builder /app /app

WORKDIR /app
EXPOSE 8080

CMD ["python3", "/app/server.py"]