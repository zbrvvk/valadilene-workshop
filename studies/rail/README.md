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

## Rear flight in CXIX

[![Both flights beside the wheel in camera 187, rendered from CXIX](cab187.webp)](cab187.webp)

Look to the **left** of the large column in 187. There are two flights on this side of the engine. The one under the arch has seven treads. The five beside the wheel belong to a different opening. The tall stairs in 155 and 176 are on the platform.

[![The upper tread and a section through the riser foot before and after the repair](tread.svg)](tread.svg)

[![Close detail under the arch in the same camera, before on the left and after on the right](incline.webp)](incline.webp)

*The same crop from 187. CXVIII on the left and CXIX on the right.*

The plan above rotates each tread until its front edge is horizontal. The old back edge was displaced about 78 mm along that line. The enlarged section shows the joint at the bottom of a riser.

The seven old tread tops were parallelograms. The [new flight](../rebuild/footboard.py) has rectangular treads 440 mm across, 208 mm deep and 42 mm thick. Consecutive tops rise by 161 mm. Each riser used to end about 2.5 mm above the tread below. Its lower edge now sits 3.5 mm inside that tread. Both upper handrail sockets keep their positions in the arch.

The dimensions and 43° plan angle are modelling choices. The reference does not establish them. The cab wall still covers more of the station on the left of 187 than expected. We kept that wall, the adjacent carriage and the numbered camera.

[Build CXIX](../../docs/BUILD.md#locomotive-steps--cxix), then compare these views.

| Scene | Camera | Question |
|---|---|---|
| 01 | 187 | Which tread edges can you see under the arch? |
| 08 | Street · Foot of the cab stairs | Do the cheek and the two rails clear the steps? |
| 08 | Street · Engine and carriage | Where does the cab end in relation to the first carriage? |

[![From between the engine and the carriage in scene 08, the cab wall and the edge of the platform](engine.webp)](engine.webp)

The reopened layout check tests all seven tread shapes, fourteen side contacts, six risers, the landing and both ends of both rails. The clearance to the platform is a separate question. [Issue #4](https://github.com/zbrvvk/valadilene-workshop/issues/4) still needs an identifiable frame.
