# Ecosystem Dioramas

Interactive 3D dioramas of ecosystems. Each one can be turned, zoomed and explored, with sound effects and narration.

| Diorama | Folder |
|---|---|
| Hydrothermal Vent | `hydrothermal-vent/` |
| Amazon Rainforest | `amazon-rainforest/` |
| Hawaiian Coral Reef | `hawaiian-coral-reef/` |

Live pages are in `/<slug>/index.html`. Each is one self-contained file. The source for each is here, in `_source/<slug>/`.

## Rebuild a page

```
npm install
python3 build.py      # bundles main.js, shell.html, models and audio into index.html
python3 test.py       # clicks through every control at desktop and phone sizes
```

Copy the resulting `index.html` to `/<slug>/`.

## Files

| File | What it does |
|---|---|
| `geo.py`, `noise.py` | Models the scene and bakes shading in Blender (`pip install bpy numba scikit-image opencv-python-headless`). Writes `scene.json` and `scene.bin.gz` |
| `common.py` | Amazon and reef: shared modelling helpers |
| `animals.py`, `plants.py` | Amazon only: feathers and coat, leaves and flowers. `geo.py` runs them |
| `corals.py`, `reef.py`, `fish.py`, `fish2.py`, `shark.py`, `turtle.py`, `macro.py`, `pack.py` | Reef only, instead of `geo.py`: each models one part of the scene and paints its textures. Run them in this order after `tex.py`. `macro.py` makes the extra detail for the closest views, and `pack.py` joins the parts into `scene.json` and `scene.bin.gz` |
| `fishkit.py`, `coralkit.py` | Reef only: shared tools for building fish and corals |
| `tex.py` | Rock and smoke textures |
| `voice.py` | Narration with Kokoro. Needs `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx releases, saved as `tts/kokoro.onnx` and `tts/voices.bin`. For the reef it also writes `script.json`, the captions and the cue times that the animation follows. Name subjects to speak only those: `python3 voice.py worm lava` |
| `audio.py` | Sound effects, mixed with the narration into the MP3s |
| `main.js` | Three.js scene, camera, audio and controls |
| `shell.html` | Page layout and styling. The scene fills the screen, and text and buttons scale with it |
| `shot.py` | Renders still frames for checking the look |

## Add a diorama

1. Copy an existing source folder to `_source/<new-slug>/`. Keep the camera, audio, controls and layout. Replace the models, textures, sounds and the `SUBJECTS` list. The reef's `main.js` and `shell.html` take any number of subjects. Set `COMP` in `main.js` to the part of the 4:5 opening view that the case takes up. The page uses it to fit the case around the title and menu at every screen size.
2. Build and test it, then copy `index.html` to `/<new-slug>/`.
3. Save an 800 x 1000 still as `/<new-slug>/cover.webp`.
4. Add one `<a class="case">` block to `/index.html`, and a row to the table above.
