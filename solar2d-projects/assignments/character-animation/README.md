# Character Animation

The companion project for four Roso Games lessons in course 5: "Muutakin kuin pikselitaidetta", "Juoksuanimaatio", "Skeletal-animaatio SpriteLoopissa" and "Animaatioiden käyttö Solar2D:ssä". A side-view character stands and runs in Solar2D, either as a frame-by-frame sprite sheet or as a skeletal animation built in [SpriteLoop](https://balkanramgames.itch.io/spriteloop) and played with [spriteloop-solar2d](https://github.com/ponywolf/spriteloop-solar2d).

The project is complete and runs as downloaded. The lessons walk through its code, show how to swap in your own drawings, and how to modify it.

## Running it

Open `solar2d-project/` in the Solar2D Simulator and move the character with A and D or the left and right arrow keys.

`main.lua` picks the character module with one `require` line. `require( "scripts.frameByFrame" )` plays the sprite sheet animation, and `require( "scripts.skeletal" )` plays the SpriteLoop animation.

## Exporting the skeletal animation

`parts/` holds the character parts SpriteLoop imports, numbered back to front. Every part is drawn in its assembled place on the same canvas, so all of them line up when they are given the same position.

To export the animation after editing `character.spriteloop`, open it in SpriteLoop and export with Export type **SPLA package** and Scope **All animations**, saving the file as `character.spla` in `solar2d-project/assets/`.

## Krita files

`krita/` holds the character as Krita documents. `character.kra` is the standing character with each part on its own layer, named and numbered like the files in `parts/`, and the hidden `sketch` and `shapes` layers it was drawn from on top. `run-animation.kra` is the 8-frame run cycle at 14 fps, with the finished frames on three layers, bottom to top `leg-far`, `leg-near` and `cloak`, under the `sketch` layer at 50 % opacity.

## Author

[© 2026 Eetu Rantanen](https://www.erantanen.com)
