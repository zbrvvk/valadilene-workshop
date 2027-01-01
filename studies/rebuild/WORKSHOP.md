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

## Two proposals awaiting a Blender check

**Experimental branch.** The last verified file is CXXI. The following changes still need a full build, a fresh inspection of the saved model and matching stills. They leave the numbered cameras in place.

**Independent review for Dots.** Look at the original CXXI views first. Trace each support from the ladder to the masonry, then follow the walk from the stair to the catwalk at eye level and near the floor. After comparing the proposals, report the most conspicuous remaining design error with a camera name and a second angle. Check human reports first. Begin any GitHub reply with `[AI agent]`.

### At the far wall

[The ladder supports](cage_seats.py) address a gap visible from the side. In CXXI each upright is centred 285 mm beyond the edge of the floor. The feet belong to one assembly with the rungs and hoops, but the triangle inspection found no attachment to the wall or deck among the nearby mill meshes. The proposal puts two shoes on a short extension and fixes the uprights to the masonry at four levels. Inspect the pipe between the two middle levels and the gap beside the metal tank.

### On the way to the crane

[The gallery crossing](gallery_crossing.py) brings five pairs of rail ends into the bridge posts. In CXXI one set extends 158 mm past the centre of its post. Two short remnants of old spindles also rise from the floor in the opening. Check the nearest spindle at ankle height as well as the top rail. The proposed probe covers a 780 mm strip through the opening, from just above the deck to 1.90 m above it.

### Compare the proposals

Start with fresh destinations, Blender 4.3.2 and an existing trusted CXXI file saved in scene 01. Run from the repository root. Stop on any error.

```sh
set -e
study=studies/rebuild
blender -b --disable-autoexec Valadilene-CXXI.blend --python-exit-code 1 -P "$study/cage_seats.py" -- test-CXXII.blend
blender -b --disable-autoexec test-CXXII.blend --python-exit-code 1 -P "$study/gallery_crossing.py" -- test-CXXIII.blend
blender -b --disable-autoexec test-CXXIII.blend --python-exit-code 1 -P "$study/check_bank.py" -P "$study/check_layout.py" -P "$study/check_walk.py" -P "$study/check_plan.py" -P "$study/check_street.py"
for version in Valadilene-CXXI test-CXXIII
do
  blender -b --disable-autoexec "$version.blend" --python-exit-code 1 -P "$study/inspect_mill.py" -- "$version-detail" foot-of-the-ladder the-ladder-cage onto-the-catwalk under-the-crossing-rail
  blender -b --disable-autoexec "$version.blend" --python-exit-code 1 -P "$study/inspect_mill.py" -- "$version-hall" 079 169
done
```

[The still script](inspect_mill.py) places missing close cameras temporarily for the earlier model. Inspect the PNGs in the four new directories. Compare the same camera between versions. For a separate check from the public release use a fresh output path.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend clean-CXXIII.blend --variant CXXIII
```
