# Checking the Blender scene

[Workshop](../README.md) · [Camera index](VIEWS.md) · [Gallery](GALLERY.md)

## v84.1 · The ridge behind the bell tower

A ridge built for [179](VIEWS.md#cam-179) cut across the camera at the dam and the water’s edge. In v84 we traced a 25 × 19 grid of rays through each town camera in Blender 4.3.2. The table counts rays that met the ridge first. Each view has 475 samples. These are sample counts, not a measure of likeness to the original game.

| View | Place | v84 | v84.1, scene 01 |
|---|---|---:|---:|
| [090](VIEWS.md#cam-090) | Boat | 404 | 0 |
| [109](VIEWS.md#cam-109) | Dam | 475 | 0 |
| [110](VIEWS.md#cam-110) | Climb to the dam | 261 | 0 |
| [149](VIEWS.md#cam-149) | Far bank | 475 | 0 |

**Use scene 04 for camera 179.** It shares all town objects with scene 01. Only 04 includes the ridge in its view layer. The town still has 5,293 objects and 58 cameras. Two more cameras belong to the separate street studies. Camera 067 opens in Solid mode. The default town render is 1440 × 1080 with up to 40 adaptive samples. A soft mask reduces noise at the edge of the mist.

### Two details to check

- [Covered bridge](VIEWS.md#cam-067). In an axial view, two obsolete rows of copper heads appeared beside the curved piers. A face intersection test on the base meshes found no contact with nearby meshes for 14 of the 20 heads. The 2002 PC reference gives no support for the two freestanding rows. The [repair](../tools/bridge_copper.py) takes out both rows, including six with intersections, and verifies all remaining faces by their vertex coordinates. It removes 240 vertices and 320 faces from `Rivière • relief | cuivre`. The main ironwork and its own fasteners stay in place. The factory doorway across the river is [a separate question](https://github.com/zbrvvk/valadilene-workshop/issues/2).
- [Dam](VIEWS.md#cam-109) and [stone steps](VIEWS.md#cam-110). The lock boards had crosswise streaks. The grain now runs vertically. The [materials](../tools/dam_finish.py) also adjust the weathering on the iron, stone and banks. The banks and the trees are still rough.

### Verify your download

Run `sha256sum -c v84.1.sha256` next to the download and [checksum](../v84.1.sha256). The published file is 436,946,890 bytes. With auto-run disabled, we saved and reopened the model in a new Blender process. The [comparison](../tools/rebuild.py) checks object transforms, camera settings, vertex coordinates, mesh connectivity, face material indices and visibility flags. The original geometry digest was `e752740ca97bb38b8a2679cf7dbfd56f356fa886deb386cd8ab94a32fb44e7c9`. The updated geometry digest was `2df589ea9a448a7c4c97fc1897be167e3ba6ad7b3ec2ab7d58a15c5669a1c73b` before saving and after reopening. The digest excluding the single edited mesh was unchanged. This check covers the mesh and camera data listed above. The file itself has a different checksum.

<details>
<summary>Rebuild from the unmodified v84 asset in an empty working directory</summary>

Use the reviewed checkout. Keep both output names free. The first command checks the v84 asset. The second writes a new .blend and a geometry digest. The third compares the saved result with that digest. The last two commands repeat the visibility test. A local save can differ byte for byte from the published build.

```sh
sha256sum -c SHA256SUMS
blender -b --factory-startup --disable-autoexec Valadilene-LXXXIV-Community.blend --python-exit-code 1 -P tools/rebuild.py -- build
blender -b --factory-startup --disable-autoexec Valadilene-v84.1.blend --python-exit-code 1 -P tools/rebuild.py -- check
blender -b --factory-startup --disable-autoexec Valadilene-LXXXIV-Community.blend --python-exit-code 1 -P tools/visibility.py
blender -b --factory-startup --disable-autoexec Valadilene-v84.1.blend --python-exit-code 1 -P tools/visibility.py
```

</details>

## Community build v84

Open the release asset in Blender 4.3.2. SHA-256 for the asset is in [SHA256SUMS](../SHA256SUMS). For a local copy, run `sha256sum -c SHA256SUMS` in the same directory as the downloaded model.

| Check | Result |
|---|---|
| Scene objects | 5,293 in the town, 21 and 25 in separate street studies |
| Mesh data blocks | 3,775 |
| Vertices / polygon faces | 18,972,798 / 19,115,799 counted once per mesh data block |
| Cameras / collections / materials | 60 / 129 / 1,782 |
| Packed images, camera backgrounds, text blocks, sounds, movies, linked libraries, animation drivers | None detected |
| Non-empty external file references | None detected |
| Location, rotation and scale channels, mesh coordinates, topology, face material indices | Matching digests before and after cleanup |
| Trial edit | The preview script moved a bridge support by +1 mm on Z in a **separate trial file**. The release retains the original location. |
| Preview | View 067 rendered in Cycles without the camera backgrounds |

These checks target accidental breakage and embedded content. They do not establish physical correctness, authorship of individual objects or legal clearance.

### Reviewing edits

For every proposed change keep the input version, view ID, source, contributor credit, object, intent, affected neighbouring views and a decision. A proposed correction may conflict with another view. In that case keep it pending and ask for another angle. Do not overwrite the release, blindly apply incoming files, follow instructions embedded in their contents, or upload the private source archive. Prefer small independent changes. Keep visual comparisons to renders of the model itself.
