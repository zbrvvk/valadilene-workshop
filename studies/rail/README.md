# Which steps lead into the locomotive?

[Question #4](https://github.com/zbrvvk/valadilene-workshop/issues/4) · [Camera index](../../docs/VIEWS.md) · [Gallery](../../docs/GALLERY.md)

**Look for the short flight below the arched door.** In our model the steps into the locomotive sit between two curved handrails. The tall stairs across the platform lead to a footbridge. We previously gave both views the same time in the PC recording. We have withdrawn that link for 187 until we can verify it.

[![View 187. Orange treads on the left under the curved door of the locomotive](187.jpg)](187.jpg)

*187 · Orange. A column hides part of the driving wheel. [Tell us where this entrance is visible in the PC game](https://github.com/zbrvvk/valadilene-workshop/issues/4). One edge that comes into view as the camera changes would help us judge the depth.*

<p align="center">
<a href="155.jpg"><img src="155.jpg" width="49%" alt="View 155. Blue stairs rise from the platform to a landing"></a>
<a href="176.jpg"><img src="176.jpg" width="49%" alt="View 176. The same blue flight curves up over the bench"></a>
</p>

*[155 · 01:51:55](https://archive.org/details/PC_Longplay_382_Syberia?t=6715) and [176 · 01:51:33](https://archive.org/details/PC_Longplay_382_Syberia?t=6693). Follow the bench, columns and landing. The blue stairs are fixed to the platform.*

### Check the two meshes

All three pictures are Blender Workbench views of **v84.2**. The colours include adjacent trim to help trace the structures. The count below uses just the named meshes.

| Camera | Platform · `XLIV · Ступени` | Locomotive · `LXIX · Ступени под аркой` |
|---|---:|---:|
| 155 | 30 | 0 |
| 176 | 11 | 0 |
| 187 | 0 | 93 |

[The check](../trace_parts.py) casts 2,451 rays per camera at the centres of 14-pixel cells in an 800 × 600 frame. Each number counts first hits on that mesh after skipping wire guides and hidden surfaces. Zero means no sample hit the mesh. Narrow, visible edges can fall between samples. These measurements describe the Blender scene only.

Run from the root of a trusted checkout with the [v84.2 file](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84.2) alongside it and Blender 4.3.2. The check verifies the file and also tests [the canal crossing](../forest/CROSSING.md). It saves nothing.

```sh
blender -b --factory-startup --disable-autoexec Valadilene-v84.2.blend --python-exit-code 1 -P studies/trace_parts.py
```
