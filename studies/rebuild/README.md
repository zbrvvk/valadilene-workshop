# The two bridges of Grand-Rue

[Workshop](../../README.md) · [Why the street changed sides](../gate/README.md) · [Earlier map](../../docs/TOWN.md)

![Blender plan of the road, gateway, courtyard and the two crossings](road.webp)

## XCIV · Crossing the street

The entrance faces the hotel side of Grand-Rue. The gate is 8 m west of the hotel door along the model’s X axis. The fountain is 24 m inside the estate. These are working dimensions. The [street sequence](../gate/README.md) supports the order of the buildings and the side of the road.

The camera looking back from across the bridge shows the two arched windows again. The first assembly had trees in front of the lens and a house cutting through the hotel wing.

![View 102 looking back across the rebuilt bridge](102.webp)

[Compare the PC view at 1:26:49](https://archive.org/details/PC_Longplay_382_Syberia?t=5209). In the opposite direction, the near lamp still falls outside the frame of 173. The corner of the hotel, the wall end and the width of the approach need a second pass.

### How the model changed

- [Layout](layout.py) and [assembly](assemble.py) turn the estate and notary through 180° and move the hotel. The streets in 145 and 146 stay in their original study scenes. View 101 and the second arch move to scene 07.
- [The channel and pavement](bank.py) use 19 ground sections. The sidewalk opening now meets the gate. The two water levels differ by about 42 cm. A short spill joins them. Their connection is a model test.
- [The bend at the bridge](bridge.py) keeps the glass and ironwork together as the two windows move. [The wall](frontage.py) extends towards the bridge. The linked overview no longer draws retired parts and multiple gate poses at once.

After reopening XCIV, [the surface check](check_bank.py) sampled 7,563 points on the road, 1,640 on the sidewalks, 4,134 across the channel and 666 on the spill. The three longitudinal road traces had continuous support. The visible water stayed above its bed along six transects. The [covered bridge render](067.webp) and plan use XCIII-Walls as the starting point. The public build follows the same layout with the earlier model’s details.

## Build from v84.2

Download [Valadilene-v84.2.blend](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend) to a trusted checkout. In Blender 4.3.2, run these commands from the repository root. The original file stays intact. Choose unused names for the output files.

```sh
sha256sum -c v84.2.sha256
blender -b --disable-autoexec Valadilene-v84.2.blend --python-exit-code 1 -P studies/rebuild/probe.py -- before.json
blender -b --disable-autoexec Valadilene-v84.2.blend --python-exit-code 1 -P studies/rebuild/assemble.py -- crossing.blend placement.json
blender -b --disable-autoexec crossing.blend --python-exit-code 1 -P studies/rebuild/check_bank.py -P studies/rebuild/check_layout.py -P studies/rebuild/probe.py -- after.json
python3 studies/rebuild/compare.py before.json after.json placement.json -17.4
```

Open `crossing.blend` and select **05** to inspect the street from above. Use **01** for the gate, **04** for the climb to the church and **07** for the second arch. The new working file is separate from the release.

We tested this route on a local rebuild of v84.2 from the original Community file using the [release scripts](../../docs/BUILD.md). We checked the geometry fingerprint again after reopening our local v84.2 build. Its compressed file checksum differs from the distributed binary. Reopening the output gave 4,562 verified rigid placements, with all 5,341 original objects accounted for. The surface tests passed on this build as well.

## Earlier trial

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

Game frames and full Blender files are excluded from the Git tree.
