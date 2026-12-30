# From the gate to the bridge

[Workshop](../../README.md) · [Why the street changed sides](../gate/README.md) · [Earlier map](../../docs/TOWN.md)

The first full assembly puts the notary, bakery and hotel on the same side of the street. Across the road the gates open into the courtyard. The station, gardens, covered bridge and factory move with the fountain. View 101 with the second arch has its own study scene until a fixed landmark places it.

## What failed

The [approach at 1:26:45](https://archive.org/details/PC_Longplay_382_Syberia?t=5205) shows the arched bridge and the factory in one frame. Moving the bridge beyond the workshops would put the rose window behind the camera. We instead tested a channel running from the factory under the street bridge. The trial still has problems. The hotel return blocks the left bank in 173 and the old pavement does not reach the new abutment. The shared watercourse remains a hypothesis.

## First full assembly check

We opened the saved trial again in Blender 4.3.2 and compared it to XCIII-Walls. All 5,360 source objects were still present. The rigid check covered 4,831 objects including 58 cameras and 169 lights. The largest discrepancy in an origin or bounding-box centre was 0.022 mm. That measures how well details stayed together during the move. It says nothing about distances in the original game.

| Group | Motion in metres | Checked |
|---|---|---:|
| E · Estate | Half-turn about Z, then (−14, −16.4) | 2,876 |
| N · Notary | Half-turn about Z, then (−56, −16.4) | 209 |
| H · Hotel | (+56, 0) | 433 |
| P · Bridge and church | (−17.4, 0) | 608 |
| Fixed | Unchanged | 705 |

The trial has 178 custom edits and 351 objects assigned to reserve or to the separate crossing study. These two groups and new objects are outside the rigid comparison.

## Check a pair of local copies

[probe.py](probe.py) records static local mesh fingerprints, world poses, light settings and camera frame rays. [compare.py](compare.py) reads a JSON object mapping source object names to the letters above. F means fixed, T is a custom edit, X is set aside. An empty JSON object checks an unchanged copy. Use fresh paths for all outputs.

```sh
cd studies/rebuild
blender -b --disable-autoexec before.blend --python-exit-code 1 -P probe.py -- before.json
blender -b --disable-autoexec after.blend --python-exit-code 1 -P probe.py -- after.json
python3 compare.py before.json after.json membership.json -17.4
```

The public [v84.2 file](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84.2) predates this assembly. Game frames and full Blender files are excluded from the Git tree.
