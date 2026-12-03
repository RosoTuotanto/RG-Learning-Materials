local character = {}

local spriteloop = require( "com.ponywolf.spriteloop" )

-- Luodaan hahmo kohtaan x, y. Hahmon osat ja animaatiot ovat SpriteLoopista viedyssä .spla-tiedostossa.
function character.new( x, y )
	-- forceReload purkaa .spla-tiedoston jokaisella käynnistyksellä uudelleen.
	-- Ilman sitä käytettäisiin aiemmin purettua versiota, eikä SpriteLoopista viety uusi versio näkyisi.
	local player = spriteloop.new( "assets/character.spla", { forceReload = true } )
	player.x = x
	player.y = y

	character.stand( player )

	return player
end

-- Vaihdetaan hahmo juoksemaan. Animaation nimen pitää olla sama kuin SpriteLoopissa.
function character.run( player )
	player:play( "Run" )
end

-- Vaihdetaan hahmo seisomaan.
function character.stand( player )
	player:play( "Idle" )
end

return character
