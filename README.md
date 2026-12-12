# Palace sandbox

- A click-through memory palace
  - one room = one cubemap
  - you turn and look; sprites and doors sit at fixed angles
  - no walking, no collision, no multiplayer
  - the browser draws it with Photo Sphere Viewer; everything is local

## Run

- Serve the folder, open it
  ```bash
  python3 -m http.server 8787     # then http://127.0.0.1:8787/
  ```
- Keys
  - `E` toggles edit mode
  - arrows turn; `Delete` removes the selected marker
  - Export / Import move `scenes.json` in and out of the browser

## Rooms

- A room is one entry in `scenes.json`
  - `cube` — the six face files
  - `markers` — what you can click
    - `link` marker = a door, `to` names the next room
    - `object` marker = a sprite standing in for a thing to remember
    - placed at `yaw` / `pitch` in degrees, 0 = straight ahead
- Candidate rooms come from two places
  - `panos/atrium` — the live AI room
  - `panos/atrium-render` — the Blender blockout it came from
  - `panos/hall` — the placeholder second room

## One room, end to end

- Start from a real 3D room
  - `tools/make-room.py` builds it and renders the six faces
  - Blender, Eevee, 8 samples, 1024² a face, ~25 s
- Or start from one image
  - ask for an **equirectangular 360° panorama**, 2:1, doorway dead centre
  - the prompt that worked is in [README-prompts.md](README-prompts.md)
- Cut the image into six faces
  ```bash
  tools/equirect-to-cube.sh panos/atrium-equirect.jpg panos/atrium 1024
  ```
- Bump `ASSET_V` in `app.js`
  - the filenames never change, so without this the browser keeps the old faces
- Check the whole sphere at once
  ```bash
  tools/room-equirect.py panos/atrium /tmp/check.jpg
  ```
  - it rebuilds the sphere from the six faces, so every seam shows in one image
  - `--swap` gives the orientation the viewer shows

## Orientation rules

- Faces are used exactly as they come out of the renderer or the cutter
  - no rotation anywhere in the viewer
  - `cube-to-equirect.py` samples with Photo Sphere Viewer's own axes, so a seam
    there is a real seam
- `front` in the viewer sits behind you
  - `cubeOf()` swaps front↔back and left↔right
  - this is why the door is at yaw 0
- If a ceiling or floor looks rolled, fix it in the image files, then bump `ASSET_V`
  - the viewer never flips

## Sprites

- Transparent PNGs in `sprites/`
  - any pixel size; the viewer only positions them
  - `box-green.png`, `box-blue.png`, `box-amber.png` are placeholders
  - `tools/make-placeholders.sh` regenerates them

## Tools

- `make-room.py` — build the blockout room, render six faces
  - knobs: `W`, `H`, `SAMPLES`, `ENGINE`, `GIST=1` for one reference view
- `equirect-to-cube.sh` — one 2:1 panorama to six faces (ffmpeg `v360`)
- `cube-to-equirect.py` — six faces to one sphere, PSV's axes
- `room-equirect.py` — the six-face-to-sphere check, on-disk files as-is
- `dewatermark.py` — lift the generator's stamp off a face or the panorama
- `make-placeholders.sh` — placeholder sprites and faces

## Gotchas

- The cubemap adapter is exclusive: hand it an equirect URL and it fails
- Photo Sphere Viewer v5 speaks radians in click events, degrees in our markers
- Doubao stamps its watermark bottom-right; `dewatermark.py` mirrors nearby pixels over it
- The viewer keeps state in `localStorage`; `Reset` clears it
