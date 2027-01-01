# A turn at the top of the stairs

[Workshop home](../../README.md) · [Build CXXI](../../docs/BUILD.md#workshop-stair--cxxi) · [The crane from 079](../crane/README.md) · [Geometry and tests](landing_rail.py)

[![Left, the rail runs out in mid-air. Right, two short posts and a curved return connect it to the gallery.](turn.webp)](turn.webp)

*Over the handrail. CXX on the left and CXXI on the right. The temporary camera in CXX uses the placement now saved in CXXI.*

Follow the outer rail up the second flight. It ended beside a gap before the gallery. A narrow lip now carries the posts around the turn. The lower landing has a smaller return between the two flights.

[![Looking down the second flight past the new corner posts](heads.webp)](heads.webp)

*Head of the stairs. Look where the floor meets the last tread.*

The last tread is 228 mm deep. Only 102 mm was visible because the gallery extended too far over it. Moving the leading edge of the landing back by 119 mm exposes 220 mm. No tread moved. The guard profile and the position of the joint are interpretations of the existing model. The wide view from 079 cannot establish those dimensions.

[![Top view of the same 228 mm tread under the old and new landing edges](last-tread.svg)](last-tread.svg)

**Does the turn still look awkward?** [Tell us where](https://github.com/zbrvvk/valadilene-workshop/issues/new?template=visual-error.md). A detail as small as the way the rail meets a post can be easier to spot in a picture than in a list of measurements.

## Inspect the model

In scene 08 look for the cameras starting with `Street ·`. In addition to the two views above, use **Above the landing** to see the turn in plan and **From the first landing** to look up the flight. For these stills we raised exposure by 1.5 stops during rendering only.

The check follows triangle contacts from the stair to all 32 new pieces. It also samples nine points across the central 500 mm of each of the 26 treads. At all 234 locations the stair supports the point and the stair and return meshes leave 1.9 m clear above it. This test covers those two meshes only.
