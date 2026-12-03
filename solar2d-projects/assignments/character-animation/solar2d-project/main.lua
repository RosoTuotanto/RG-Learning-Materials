display.setStatusBar( display.HiddenStatusBar )
display.setDefault( "background", 0.17, 0.2, 0.25 )

-- Valitaan, kumpaa hahmomoduulia käytetään. Skeletal-animaatiota varten vaihda nimeksi "scripts.skeletal".
local character = require( "scripts.frameByFrame" )

-- Maanpinnan y-koordinaatti.
local groundY = 500

-- Maa piirretään maanpinnasta alaspäin. anchorY = 0 tarkoittaa, että suorakulmion y on sen yläreuna eikä keskikohta.
local ground = display.newRect( display.contentCenterX, groundY, display.actualContentWidth, display.actualContentHeight )
ground.anchorY = 0
ground:setFillColor( 0.12, 0.14, 0.17 )

-- Hahmon y on sen kuvan keskikohta, joten hahmoa nostetaan maanpinnasta niin paljon, että sen jalat osuvat maahan.
local player = character.new( display.contentCenterX, groundY - 61 )

-- Puolet hahmon kuvan leveydestä. Hahmon keskikohta pidetään vähintään tämän matkan päässä ruudun reunoista, jotta hahmo näkyy kokonaan.
local halfWidth = 64

-- Hahmon vauhti pikseleinä millisekunnissa. Se on sovitettu juoksuanimaatioon, jotta jalat eivät liu'u maata pitkin.
local speed = 12 / 70

-- Kertovat, onko vasemmalle tai oikealle liikuttava näppäin pohjassa.
local leftDown = false
local rightDown = false

-- Hahmon kulkusuunta: -1 vasemmalle, 1 oikealle ja 0, kun hahmo seisoo.
local direction = 0

local function onKeyEvent( event )
	local isDown = ( event.phase == "down" )

	-- Hahmoa liikutetaan A- ja D-näppäimillä tai nuolinäppäimillä.
	if event.keyName == "a" or event.keyName == "left" then
		leftDown = isDown
	elseif event.keyName == "d" or event.keyName == "right" then
		rightDown = isDown
	end

	-- Lasketaan suunta pohjassa olevista näppäimistä. Jos sekä vasemmalle että oikealle liikuttava näppäin on pohjassa, ne kumoavat toisensa ja hahmo seisoo.
	local newDirection = 0

	if rightDown then
		newDirection = newDirection + 1
	end

	if leftDown then
		newDirection = newDirection - 1
	end

	-- Vaihdetaan animaatio vain, kun hahmo lähtee liikkeelle tai pysähtyy. Muuten juoksuanimaatio alkaisi alusta aina, kun jotain näppäintä painetaan.
	if newDirection ~= 0 and direction == 0 then
		character.run( player )
	elseif newDirection == 0 and direction ~= 0 then
		character.stand( player )
	end

	-- Käännetään hahmo katsomaan kulkusuuntaansa. xScale -1 näyttää hahmon peilikuvana ja 1 sellaisenaan.
	if newDirection ~= 0 then
		player.xScale = newDirection
	end

	direction = newDirection
end

Runtime:addEventListener( "key", onKeyEvent )

local previousTime = system.getTimer()

local function onEnterFrame( event )
	-- Siirtymä lasketaan edellisestä framesta kuluneen ajan mukaan, joten hahmo etenee yhtä nopeasti, vaikka FPS vaihtelisi.
	local deltaTime = event.time - previousTime
	previousTime = event.time

	player.x = player.x + direction * speed * deltaTime

	-- Pidetään hahmo ruudun sisällä. math.min estää hahmoa menemästä oikean reunan yli ja math.max vasemman reunan yli.
	local left = display.screenOriginX + halfWidth
	local right = display.screenOriginX + display.actualContentWidth - halfWidth
	player.x = math.max( left, math.min( right, player.x ) )
end

Runtime:addEventListener( "enterFrame", onEnterFrame )
