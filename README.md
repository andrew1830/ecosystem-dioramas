# Ecosystem Dioramas

Interactive 3D dioramas of ecosystems. Each one can be turned, zoomed and explored, with sound effects and narration.

| Diorama | Folder |
|---|---|
| Hydrothermal Vent | `hydrothermal-vent/` |
| Amazon Rainforest | `amazon-rainforest/` |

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
| `common.py`, `animals.py`, `plants.py` | Amazon only: shared modelling helpers, feathers and coat, leaves and flowers. `geo.py` runs them |
| `tex.py` | Rock and smoke textures |
| `voice.py` | Narration with Kokoro. Needs `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx releases, saved as `tts/kokoro.onnx` and `tts/voices.bin` |
| `audio.py` | Sound effects, mixed with the narration into the MP3s |
| `main.js` | Three.js scene, camera, audio and controls |
| `shell.html` | Page layout and styling |
| `shot.py` | Renders still frames for checking the look |

## Add a diorama

1. Copy an existing source folder to `_source/<new-slug>/`. Keep the camera, audio, controls and layout. Replace the models, textures, sounds and the `SUBJECTS` list.
2. Build and test it, then copy `index.html` to `/<new-slug>/`.
3. Save an 800 x 1000 still as `/<new-slug>/cover.webp`.
4. Add one `<a class="case">` block to `/index.html`, and a row to the table above.
