# Daylight through the masonry

[Workshop log](../../docs/PROGRESS.md) · [Station approach](../../docs/VIEWS.md#cam-072) · [Canal](../../docs/VIEWS.md#cam-173)

At the station, look along the terrace to the left of the steps. A sliver of terrace paving shows through one of the vertical joints. At the canal, the same effect runs horizontally between courses of stone.

![Before and after. A peg reaches the stone, a vertical slot loses its view of the building behind it, and an open bed joint receives backing.](joints.webp)

These are close-ups of selected Blender meshes with temporary materials. The columns use the same camera and light for each pair. The numbered cameras above locate the neighbourhoods. The close-ups use separate inspection angles.

[Which view reveals the gap? Compare the numbered cameras, check the plan and try a street or crane question.](SIGHTLINES.md)

## What changed in XCIII-Walls

- **Station.** Eleven vertical joints measured 44 mm across. The last measured 23.5 mm. Recessed strips meet both blocks and their coping stones. Two short shanks span 11 mm from the backs of existing pegs to the wall.
- **Canal.** Four open joints between courses 035 and 039 measured 13, 38, 5 and 12 mm from bottom to top. The lower courses already had backing in the sections we checked. We left them alone.

The repair adds three mesh objects and retains the original stones, railings and cameras. It is an experiment on XCIII. The [downloadable release](../../docs/BUILD.md) remains v84.2. These measurements describe the model only. They give no evidence of a route between camera views.

## Check the joints

Use Blender 4.3.2 and a copy of the scene. The [read-only script](check_joints.py) uses the base meshes in scene 01. From the repository root, replace the example path with your copy.

```sh
blender -b --disable-autoexec copy.blend --python-exit-code 1 -P studies/walls/check_joints.py
```

The check samples the station at three heights, nine positions across each joint and two directions. At the canal it samples 101 positions along each joint from both sides. A separate triangle intersection test checks contact with each neighbour.

| Section | Rays hitting the new backing in XCIII | In XCIII-Walls | Inserts touching both neighbours |
| --- | ---: | ---: | ---: |
| Station | 0 / 648 | 648 / 648 | 12 / 12 |
| Canal | 0 / 808 | 808 / 808 | 4 / 4 |

Append `-- --require-contact` to fail on missing backing or a missed contact. We tested the script on XCIII and XCIII-Walls. It expects their object names and block order. The probe counts cover the named stonework and inserts only. They exclude plants, other scenery and the two pegs. A sample can miss a hole between probes.

Independent, AI-assisted Blender study. [Rights and credits](../../RIGHTS.md).
