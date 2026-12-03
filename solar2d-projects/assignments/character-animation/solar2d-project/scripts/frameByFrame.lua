local character = {}

-- Image sheet kertoo, miten kuva leikataan frameiksi: yhden framen leveys ja korkeus pikseleinä sekä framejen määrä.
local idleSheet = graphics.newImageSheet( "assets/images/idle.png", {
	width = 128,
	height = 128,
	numFrames = 1
} )

local runSheet = graphics.newImageSheet( "assets/images/run-sheet.png", {
	width = 128,
	height = 128,
	numFrames = 8
} )

-- Hahmon animaatiot. Animaatio valitaan myöhemmin nimellä, ja sheet kertoo, mistä image sheetistä sen framet otetaan.
local animations = {
	{
		name = "idle",
		sheet = idleSheet,
		start = 1,
		count = 1
	},
	{
		name = "run",
		sheet = runSheet,
		start = 1,
		count = 8,
		-- Yhden kierroksen kesto millisekunteina: framejen määrä kertaa yhden framen kesto.
		time = 560
	}
}

-- Luodaan hahmo kohtaan x, y.
function character.new( x, y )
	local player = display.newSprite( idleSheet, animations )
	player.x = x
	player.y = y

	character.stand( player )

	return player
end

-- Vaihdetaan hahmo juoksemaan.
function character.run( player )
	player:setSequence( "run" )
	player:play()
end

-- Vaihdetaan hahmo seisomaan.
function character.stand( player )
	player:setSequence( "idle" )
	player:play()
end

return character
