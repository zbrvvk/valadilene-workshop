# Where the railings meet the stone

[Workshop](../../README.md) · [Station approach](../../docs/VIEWS.md#cam-072) · [Station door](../../docs/VIEWS.md#cam-074) · [Progress](../../docs/PROGRESS.md)

From the garden, the ironwork looks continuous. At ground level you can see daylight between the foot of a post and the coping. In the second row, look at the doubled rings where the railing turns.

![Two studio close-ups of the station model. Left column before repair, right column after repair.](feet.webp)

**Left column · XCII. Right column · XCIII.** These are close-ups of selected model parts under the same studio light. They do not reproduce a game camera.

## What changed

The terrace railing and its return now share one corner post. We extended the stone coping beneath it, fitted the socket bottoms to the slope and adjusted the collars at the top of the stairs. The eight stair posts meet both rails. The walking surface of the stairs stayed in place.

| Model measurement | XCII | XCIII |
| --- | ---: | ---: |
| Terrace sockets | 19 | 18 |
| Terrace centres without stone contact | 19 | 0 |
| Stair centres without stone contact | 6 of 8 | 0 of 8 |

Two old terrace centres had no stone in the probe range. Of the other seventeen, the largest measured gap was 36.03 mm. These numbers come from the development meshes. The public v84.2 download may give different values.

## Check a scene

Open scene 01 in Blender 4.3.2. From the repository root, run this read-only check with a local path to your copy.

```sh
blender -b --disable-autoexec /path/to/model.blend --python-exit-code 1 -P studies/station/check_feet.py
```

[The script](check_feet.py) finds the socket meshes by size, location and vertex count. It casts a ray down from 80 mm above each lower ring centre for 300 mm against the kerb and road meshes. Positive values indicate clearance, negative values indicate embedment. A clearance of at most 0.1 mm passes. Append `-- --require-contact` to require exactly 18 terrace and eight stair sockets with support. This strict mode targets the repaired geometry.

A centre probe can miss edge overhangs. We also checked mesh intersections for the repaired posts and inspected both sides of the landing. None of these measurements establishes the original game dimensions.

Independent, AI-assisted Blender work. [Rights and credits](../../RIGHTS.md).
