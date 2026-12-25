# Ecosystem Dioramas

Interactive 3D dioramas of ecosystems. Each one can be turned, zoomed and explored, with sound effects and narration.

| Diorama | Folder |
|---|---|
| Hydrothermal Vent | `hydrothermal-vent/` |
| Amazon Rainforest | `amazon-rainforest/` |
| Hawaiian Coral Reef | `hawaiian-coral-reef/` |
| Five Prehistoric Worlds | `prehistoric-worlds/` |
| Yosemite Valley Floor | `yosemite-valley-floor/` |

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

## Loading screen

`shell.html` opens with a small animation and a progress bar, ahead of everything heavy, so they show within the first 20 KB. `build.py` splits the models, textures and sound into pieces of about 250 KB. Each piece calls `__part()` as it arrives and moves the bar. `__go()` then builds the scene.

The page is too busy to run any script while it builds, so the animation uses only CSS `transform` and `opacity`, which browsers keep running regardless. Keep to those two when you change it. `__fail()` shows a message if WebGL 2 is missing or the scene fails to build, and a stalled download says so after 15 seconds.

## Five Prehistoric Worlds

This one works differently from the others: five scenes share one case, and a slider moves between them.

| File | What it does |
|---|---|
| `kit.py` | Builds an animal from curves: blends them into one skin, meshes it, weights it to bones, bakes shading |
| `theropod.py`, `b_rex.py`, `b_thero.py`, `b_quad.py`, `b_perm.py` | The fifteen animals. Name some to rebuild only those: `python3 b_quad.py stego` |
| `plants.py` | Plants of each period, leaf by leaf |
| `layout.json`, `land.py` | Where the animals stand, the five landscapes, their painted ground and every plant's place |
| `pack.py` | Joins everything into `scene.json` and `scene.bin.gz` |
| `voice.py`, `audio.py` | Narration, effects and one loop of air for each period |
| `main1.js`, `main2.js`, `main3a.js`, `main3b.js`, `main4.js` | The page. `build.py` joins them in order |
| `shot.py`, `test.py` | Stills and tests. `shot.py a:e2:1` shows a whole period, `b:t2.5:0` a moment between two, `c:16:5` a close-up |

Order: `tex.py`, the `b_` files, `plants.py`, `land.py`, `pack.py`, `voice.py`, `audio.py`, `build.py`.

In the shaders, `uFr` is the front that crosses the case: its direction, its position, and whether it is moving. Land blends between two height maps across it, plants grow behind it, and animals dissolve at it.

## Yosemite Valley Floor

Thirteen subjects, on the reef's camera, controls and layout.

| File | What it does |
|---|---|
| `land.py` | The valley as one solid: cliffs, Half Dome, talus, meadow and the river cut through to the rim. Also the slab that split off Half Dome |
| `trees.py` | Every plant, the granary snag and its acorns, and where each one stands |
| `mammals.py` | The bear and the deer, built with `kit.py` and weighted to bones. `python3 preview.py bear` gives a quick look |
| `birds.py` | Jay, woodpecker and dipper, feather by feather, and the antlers |
| `creatures.py` | Treefrog and trout |
| `marks.py` | Measures the ground where things touch it, for the page |
| `m1.js` to `m4.js` | The page. `build.py` joins them into `main.js`, so edit the parts |
| `view.py`, `close.py`, `sheet.sh`, `cover.py` | Checking tools and the gallery cover |

Order: `tex.py`, `trees.py`, `land.py`, `trees.py` again if the ground changed, `mammals.py`, `birds.py`, `creatures.py`, `marks.py`, `pack.py`, `voice.py`, `audio.py`, `build.py`.

Fur is not in the file. The page grows it from the skin when it loads, one blade per hair, and phones get fewer.

## Add a diorama

1. Copy an existing source folder to `_source/<new-slug>/`. Keep the camera, audio, controls and layout. Replace the models, textures, sounds, the `SUBJECTS` list and the loading animation (`.art` in `shell.html`). The reef's `main.js` and `shell.html` take any number of subjects. Set `COMP` in `main.js` to the part of the 4:5 opening view that the case takes up. The page uses it to fit the case around the title and menu at every screen size.
2. Build and test it, then copy `index.html` to `/<new-slug>/`.
3. Save an 800 x 1000 still as `/<new-slug>/cover.webp`.
4. Add one `<a class="case">` block to `/index.html`, and a row to the table above.
