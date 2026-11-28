RedsHouse2F_MapScripts:
	def_scene_scripts
	scene_script RedsHouse2FNoop1Scene, SCENE_REDSHOUSE2F_NOOP
	scene_script RedsHouse2FDreamEndScene, SCENE_REDSHOUSE2F_DREAM_END

	def_callbacks
	callback MAPCALLBACK_NEWMAP, RedsHouse2FCheckDreamWarpCallback

RedsHouse2FCheckDreamWarpCallback:
	ld a, [wPrevMapGroup]
	cp GROUP_SILVER_CAVE_ROOM_3
	jr nz, .done
	ld a, [wPrevMapNumber]
	cp MAP_SILVER_CAVE_ROOM_3
	jr nz, .done
	setscene SCENE_REDSHOUSE2F_DREAM_END
.done
	endcallback

RedsHouse2FNoop1Scene:
	end

RedsHouse2FDreamEndScene:
	sdefer RedsHouse2FDreamCutsceneScript
	end

RedsHouse2FDreamCutsceneScript:
	setscene SCENE_REDSHOUSE2F_NOOP
	playmusic MUSIC_PALLET_TOWN
	pause 30
	opentext
	writetext RedDreamWakeText
	waitbutton
	closetext
	pause 20
	special FadeOutToWhite
	halloffame
	end

RedDreamWakeText:
	text "... was it all"
	line "a dream?"
	done

RedsHouse2FN64Script:
	jumptext RedsHouse2FN64Text

RedsHouse2FPCScript:
	jumptext RedsHouse2FPCText

RedsHouse2FN64Text:
	text "<PLAYER> played the"
	line "N64."

	para "Better get going--"
	line "no time to lose!"
	done

RedsHouse2FPCText:
	text "It looks like it"
	line "hasn't been used"
	cont "in a long time…"
	done

RedsHouse2F_MapEvents:
	db 0, 0 ; filler

	def_warp_events
	warp_event  7,  0, REDS_HOUSE_1F, 3

	def_coord_events

	def_bg_events
	bg_event  3,  5, BGEVENT_READ, RedsHouse2FN64Script
	bg_event  0,  1, BGEVENT_READ, RedsHouse2FPCScript

	def_object_events
