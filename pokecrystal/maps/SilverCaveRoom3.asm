	object_const_def
	const SILVERCAVEROOM3_OAK

SilverCaveRoom3_MapScripts:
	def_scene_scripts
	scene_script SilverCaveRoom3SpawnScene, SCENE_SILVERCAVEROOM3_SPAWN
	scene_script SilverCaveRoom3NoopScene, SCENE_SILVERCAVEROOM3_NOOP

	def_callbacks

SilverCaveRoom3SpawnScene:
	sdefer SilverCaveRoom3FaceOakScript
	end

SilverCaveRoom3NoopScene:
	end

SilverCaveRoom3FaceOakScript:
	setscene SCENE_SILVERCAVEROOM3_NOOP
	turnobject PLAYER, UP
	end

SilverCaveRoom3OakScript:
	faceplayer
	opentext
	writetext OakSummitIntroText
	waitbutton
	closetext
	winlosstext OakSummitWinText, OakSummitLossText
	loadtrainer POKEMON_PROF, 1
	startbattle
	reloadmapafterbattle
	opentext
	writetext OakSummitAfterText
	waitbutton
	closetext
	playsound SFX_WARP_TO
	special FadeOutToWhite
	waitsfx
	warpfacing DOWN, REDS_HOUSE_2F, 3, 2
	end

OakSummitIntroText:
	text "OAK: ...So you"
	line "finally reached"
	cont "the summit, RED."

	para "No words are"
	line "needed. Show me"
	cont "the bond you've"
	cont "forged!"
	done

OakSummitWinText:
	text "..."
	line "Incredible..."
	done

OakSummitLossText:
	text "Still so much"
	line "to learn, RED..."
	done

OakSummitAfterText:
	text "OAK: Remarkable..."
	line "Truly, you are"
	cont "unmatched, RED."
	done

SilverCaveRoom3_MapEvents:
	db 0, 0 ; filler

	def_warp_events
	warp_event  9, 33, SILVER_CAVE_ROOM_2, 2

	def_coord_events

	def_bg_events

	def_object_events
	object_event  9,  8, SPRITE_OAK, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, SilverCaveRoom3OakScript, -1
