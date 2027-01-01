## What the forest path misses

[Back to the town plan](../../docs/TOWN.md#the-forest-gate-and-the-bridge) · [Observation by vespry](https://github.com/zbrvvk/valadilene-workshop/issues/5#issuecomment-8190515594) · [Compare the two paths](README.md)

**A clear path behind the manor would still leave the crossing unexplained.** At [01:14:51](https://archive.org/details/PC_Longplay_382_Syberia?t=4491) the camera is already looking across the bridge. In the model, the line we tested begins beyond the deck and the stairs. We have no measured connection between them and the gate.

[![Overhead detail of v84. The near bridge crosses the canal, a second railing lies beyond and the red test line starts clear of both.](crossing.svg)](crossing.svg)

[![View 101 in Blender with the second railing above the bridge and the stairs on the left](../../docs/plates/viewport-101.jpg)](../../docs/plates/viewport-101.jpg)

*Camera 101 in the model. The arrow in the plan shows which way it looks. The outlines show the bounds of three objects, not a reconstruction of the riverbanks.*

### Across the canal and back

<p align="center">
<a href="101.jpg"><img src="101.jpg" width="49%" alt="101. The blue deck in front, an orange stairway to the left and a gold railing behind"></a>
<a href="102.jpg"><img src="102.jpg" width="49%" alt="102. Looking back along the same blue deck to the street"></a>
</p>

In our model the **blue deck** is the same in [101 · 01:14:51](https://archive.org/details/PC_Longplay_382_Syberia?t=4491) and [102 · 01:26:49](https://archive.org/details/PC_Longplay_382_Syberia?t=5209). The second view is from a later walk. It can help identify the deck. It cannot fill in the missing walk from the gate.

| Camera | Blue deck | Orange staircase | Gold ironwork on the second bridge |
|---|---:|---:|---:|
| 101 | 109 | 43 | 10 |
| 102 | 476 | 0 | 0 |

These are [sampled hits in v84.2](../trace_parts.py) on the deck surface, stair stone and second bridge ironwork. The colours include neighbouring parts. A zero can miss a thin edge. [Method and command](../rail/README.md#check-the-two-meshes) · [View 101 with materials](../../docs/plates/101.jpg)

### What we measured

The [v84 test line](../../routes/forest.json) starts at **(53, −7)**. Its smallest X is 47 m and its smallest Y is −7 m. Allowing 0.6 m to either side for the 1.2 m corridor gives conservative lower bounds of **46.4** in X and **−7.6** in Y. Each object below falls entirely outside at least one of those limits.

| Selected mesh | X extent in metres | Y extent in metres |
|---|---:|---:|
| Near deck | 27.220 to 40.780 | −10.220 to −6.160 |
| Stair stonework | 43.790 to 49.783 | −13.423 to −10.874 |
| Far ironwork | 27.128 to 40.868 | −27.324 to −24.900 |

These are world-axis bounds of specific Blender objects. We have not located the gate in the game. The red line shows the start of the proposed route only.

### How much is missing?

The 1.2 m test corridor stays about **4.44 m** from the box enclosing the stairs. The deck lies more than eleven metres from the start of the corridor.

| v84 outline | Closest point to the start (m) | To centreline (m) | To corridor (m) |
|---|---|---:|---:|
| Near deck | (40.780, −7.000) | 12.22 | 11.62 |
| Stair stonework | (49.783, −10.874) | 5.04 | 4.44 |
| Far ironwork | (40.868, −24.900) | 21.62 | 21.02 |

The first segment heads north at X = 53. The deck spans the starting Y and the other boxes lie south. Later segments all stay at Y ≥ 19. For each box the shortest distance to the line therefore occurs at its start, (53, −7). Subtract 0.60 m for a corridor with a round end. For example, the stair gap is √(3.217² + 3.874²) − 0.60 m.

These plan distances are lower bounds on separation from the actual surfaces. The selected deck and stair boxes are themselves about 3.08 m apart. Other paving could fill that interval. The measurements do not establish a missing stretch of pavement or a walkable connection. In the later rebuild, 101 is a separate study in scene 07. Keep its coordinates separate from 102 in the town.

### Reproduce the test

From a trusted checkout, with the [release asset](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84/Valadilene-LXXXIV-Community.blend) in the root, run

```sh
blender -b --factory-startup --disable-autoexec Valadilene-LXXXIV-Community.blend --python-exit-code 1 -P studies/forest/check_crossing.py
```

[The script](check_crossing.py) verifies the file against the release checksum and reads the mesh bounds. It saves nothing.

### Can you match the landing?

Look at [the steps by the curved roof](https://archive.org/details/PC_Longplay_382_Syberia?t=4471) and [the far end of the crossing](https://archive.org/details/PC_Longplay_382_Syberia?t=4498). Try comparing a railing end, a corner or the orientation of a stair landing. Repeated ironwork on its own may identify a style rather than a place. [Add both times and what you can see to #5](https://github.com/zbrvvk/valadilene-workshop/issues/5). A contradiction helps too.
