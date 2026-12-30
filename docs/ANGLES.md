# Render a view from the gallery

[Gallery](GALLERY.md) · [Download v84.2](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend) · [Camera settings](../tools/stills.json) · [Blender script](../tools/stills.py)

Choose one of five views. Each name sets up the lens, lamps, sunlight, mist and reflections for one still. We kept four presentation cameras separate from the numbered views used to compare the model with the PC game. The canal uses camera 101 as saved.

| Name | Picture | Camera | Lens | Frame |
|---|---|---|---:|---|
| `bridge` | [The lanterns](plates/bridge-lanterns.jpg) | Copy of [067](VIEWS.md#cam-067) | 32 mm | 16:9 |
| `street` | [Past the bakery](plates/street-morning.jpg) | Copy of [058](VIEWS.md#cam-058) | 33.8 mm | 16:9 |
| `station` | [The station clock](plates/station-clock.jpg) | Copy of [072](VIEWS.md#cam-072) | 40.45 mm | 16:9 |
| `hotel` | [The hotel doors](plates/hotel-lanterns.jpg) | Copy of [053](VIEWS.md#cam-053) | 30 mm | 16:9 |
| `canal` | [The two bridges](plates/101.jpg) | [101](VIEWS.md#cam-101) | 33.536 mm | 4:3 |

## Make a small proof

Place the unmodified model at the root of a trusted checkout. With Blender 4.3.2 on your path, run this from that directory.

```sh
blender -b --factory-startup --disable-autoexec Valadilene-v84.2.blend --python-exit-code 1 -P tools/stills.py -- hotel hotel.jpg --width 800 --samples 6
```

Open `hotel.jpg` to check the composition. Replace `hotel` with another name from the table and choose a new output filename for each run. Rendering uses Cycles on the CPU. The script checks the download against the repository checksum and leaves the Blender file untouched. It refuses to overwrite a picture.

## Check the composition

In [stills.json](../tools/stills.json), `based_on` is the camera to copy. For a copy, `eye` gives the world position in metres and `rotation` gives XYZ Euler angles in radians. All four copies have a 36 mm sensor width, zero shift and no depth of field. The model keeps its original cameras. `sun` gives the travel direction of sunlight. `veil` gives mist start and depth in metres, mix strength and RGB tint.

Try a full-size view after checking a small proof.

```sh
blender -b --factory-startup --disable-autoexec Valadilene-v84.2.blend --python-exit-code 1 -P tools/stills.py -- bridge bridge.jpg --width 3840 --samples 60
```

The [gallery](GALLERY.md#back-to-the-bridge) includes pictures from v84.1 and development builds. A fresh render can differ in materials, geometry and noise. For a placement proposal, start with the [numbered camera](VIEWS.md) and the original game time. Keep presentation changes separate from measurements.
