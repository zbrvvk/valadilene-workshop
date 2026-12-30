## What the forest path misses

[Back to the town plan](../../docs/TOWN.md#the-forest-gate-and-the-bridge) · [Observation by vespry](https://github.com/zbrvvk/valadilene-workshop/issues/5#issuecomment-8190515594) · [Compare the two paths](README.md)

**A clear path behind the manor would still leave the crossing unexplained.** At [01:14:51](https://archive.org/details/PC_Longplay_382_Syberia?t=4491) the camera is already looking across the bridge. In the model, the line we tested begins beyond the deck and the stairs. We have no measured connection between them and the gate.

[![Overhead detail of v84. The near bridge crosses the canal, a second railing lies beyond and the red test line starts clear of both.](crossing.svg)](crossing.svg)

[![View 101 in Blender with the second railing above the bridge and the stairs on the left](../../docs/plates/viewport-101.jpg)](../../docs/plates/viewport-101.jpg)

*Camera 101 in the model. The arrow in the plan shows which way it looks. The outlines show the bounds of three objects, not a reconstruction of the riverbanks.*

### What we measured

The [v84 test line](../../routes/forest.json) starts at **(53, −7)**. Its smallest X is 47 m and its smallest Y is −7 m. Allowing 0.6 m to either side for the 1.2 m corridor gives conservative lower bounds of **46.4** in X and **−7.6** in Y. Each object below falls entirely outside at least one of those limits.

| Selected mesh | X extent in metres | Y extent in metres |
|---|---:|---:|
| Near deck | 27.220 to 40.780 | −10.220 to −6.160 |
| Stair stonework | 43.790 to 49.783 | −13.423 to −10.874 |
| Far ironwork | 27.128 to 40.868 | −27.324 to −24.900 |

These are world-axis bounds of specific Blender objects. We have not located the gate in the game. The red line shows the start of the proposed route only.

### Reproduce the test

From a trusted checkout, with the [release asset](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84/Valadilene-LXXXIV-Community.blend) in the root, run

```sh
blender -b --factory-startup --disable-autoexec Valadilene-LXXXIV-Community.blend --python-exit-code 1 -P studies/forest/check_crossing.py
```

[The script](check_crossing.py) verifies the file against the release checksum and reads the mesh bounds. It saves nothing.

### Can you match the landing?

Look at [the steps by the curved roof](https://archive.org/details/PC_Longplay_382_Syberia?t=4471) and [the far end of the crossing](https://archive.org/details/PC_Longplay_382_Syberia?t=4498). Try comparing a railing end, a corner or the orientation of a stair landing. Repeated ironwork on its own may identify a style rather than a place. [Add both times and what you can see to #5](https://github.com/zbrvvk/valadilene-workshop/issues/5). A contradiction helps too.
