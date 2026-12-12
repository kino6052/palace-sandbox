# Prompts that worked

- Send the picture with the prompt
  - reference: `reference-equirect.jpg` (blockout, doorway centred)
  - or the current room: `panos/atrium-equirect.jpg`

## The room

```
Redraw this equirectangular 360° panorama of a room as a stylised low-poly palace
chamber, keeping it an equirectangular panorama: 2:1, horizon on the middle line,
the doorway dead centre, left edge continuing into the right edge, ceiling curving
over the top, floor over the bottom, same fisheye stretch at the poles. Do not turn
it into a normal photo or a wide-angle shot.

Keep the layout exactly: stone-block walls, four square pillars, a doorway on one
wall, an octagonal plinth with a small floating cube in the middle, a red rug with
checkered stone around it, three wooden beams across a blue ceiling, wall torches.

Style: flat-shaded low-poly game art, chunky low-resolution textures, one warm
torchlight from the walls and one cool blue from the ceiling, and the same light on
every wall — no wall brighter or bluer than another. No people, no text, no UI, no
watermark. Same 2048x1024 size.
```

## Sprite icons

```
Three flat game icons on a fully transparent background, separate images, low-poly
chunky style, 512x512, no text, no shadow on the background, slight isometric angle,
palette: deep green, cyan, warm gold.

1. a green stone plinth with a small glowing cyan cube floating above it
2. a closed wooden door with an iron handle, arched top
3. a small glowing lantern on a chain
```

## Rules

- The layout lines matter more than the style words
  - "same 2048x1024", "doorway dead centre", "left edge joining the right edge"
- "The same light on every wall" kept the seam from stepping in brightness
- One image can stay coherent; six separate faces cannot
