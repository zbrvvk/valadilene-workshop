# Seven walks from the hotel

[Open the full map](walks.webp) · [Street and garden](../../docs/TOWN.md) · [Bridge study](ARCH.md) · [Church climb](CLIMB.md)

[![Routes starting at the hotel. The road passes the bakery and notary to the west, and crosses a bridge to the church in the east. Beyond the gate, the fountain divides the paths to the factory, manor and station.](walks.webp)](walks.webp)

Stand at the hotel and face the street. Turn left for the bridge that leads to the church. Cross the street and go through the Voralberg gate for the covered bridge to the factory. In Blender the gate is open in scene 08. Scene 01 shows it closed.

## Where the paths meet

* **At the pavement.** One line follows the shopfronts to the notary. Another runs down the middle of the road across the open bridge. A third passes through the gap beside the open gate leaf.
* **At the fountain.** Both routes to the station go around the west rim. The factory path passes on the east, between the two lamps.
* **At the garden fork.** The outer station walk follows the manor path for a short distance. Take the turn by the trees for the station or continue west to the manor court.
* **Below the station steps.** Both walks reach the same landing. Following the park adds approximately 21 m before the shared approach to the platform.

| From the hotel | Plan length | End of trace |
|---|---:|---|
| Notary | 62.9 m | Front steps |
| Factory | 92.9 m | Far end of the covered crossing |
| Station | 104.5 m | Inside the platform entrance |
| Church steps | 118.4 m | End of the front stair trace |
| Station via park | 125.1 m | Same platform entrance |
| Manor court | 129.4 m | Start of the side walk |
| Crypt approach | 138.0 m | Cemetery path near the crypt |

## What the map measures

The [exporter](walk_plan.py) sums the horizontal distances along the sampled paths of the CIV workshop model, starting at (−6, 6.24). It uses the labelled CII plan underneath. The later arch and bank changes preserve the routes in plan. Each line follows one choice of route. Heights, step risers and detours around other people are outside this measurement. The numbers describe the Blender layout. The original PC images leave distances and the orientation of the church climb uncertain.

The paths come from [the open gate](crossing.py), [road deck](through.py), [church approach](approach.py), [factory walk](check_walk.py), [garden](garden_walk.py) and [station](check_station.py). At the church the exporter reads the centres of 88 existing paving courses. It rejects a gap greater than 4.1 cm at a join, allowing the last sample interval before the church steps. The two road tests overlap, so the common stretch is included once. A connected trace alone cannot rule out an obstruction. Use the [reopened scene checks](ARCH.md#try-ciii) for surface and clearance results.

We ran the exporter again on the workshop CVI and the CVI rebuild from v84.2, with the same CII background. Both SVG files were byte-for-byte identical to the CIV overlay. The [new kerbs and lights](CLIMB.md#measuring-the-bend) leave the road centreline in place. Only the climb uses paving geometry read directly from the model. The other lines come from the route definitions.

To reproduce the overlay, use a fresh Blender background session, a [labelled plan PNG](README.md#label-the-plan) and a new output filename.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P studies/rebuild/walk_plan.py -- CIV.blend labelled-plan.png walks.svg
```

The second arch in scene 07, camera 101, has no confirmed position and is omitted. AI-assisted model study.
