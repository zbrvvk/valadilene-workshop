# From Grand-Rue to the churchyard

[Workshop](../../README.md) · [Why the street changed sides](../gate/README.md) · [Full town plan](town-cviii.webp) · [Earlier map](../../docs/TOWN.md#earlier-model-layout)

[![Blender plan of the road, gateway, courtyard, the two crossings and the climb to the church](avenue.webp)](overview.webp)

## Two proposals awaiting a Blender check

[Compare the ladder and crossing in Blender](WORKSHOP.md#two-proposals-awaiting-a-blender-check). This branch contains two unverified studies. The checked workshop stair is on [main](https://github.com/zbrvvk/valadilene-workshop/blob/main/studies/rebuild/WORKSHOP.md).

## Inside the mill

[Follow the handrail up to the gallery](WORKSHOP.md). The numbered views give the wider context. The close views in scene 08 let you inspect the joints.

## From the manor to the station

Compare [the wall behind the manor in CIX](ESTATE.md#the-wall-behind-the-manor) and [the station entrance in CX](ESTATE.md#framing-the-clock). The next build brings [the two fence panels back to the posts in CXI](ESTATE.md#two-panels-beside-the-gate). [Build CXI](../../docs/BUILD.md#hedge-gate--cxi) or [continue from CIX](../../docs/BUILD.md#continue-from-cix).

[CXIII](../../docs/BUILD.md#mill-approach--cxiii) adds a street view between the fountain and the factory. [Check the two lamps](mill_perspective.py) on six rays in the original town. The mesh in front of each ray must belong to the lamp assembly.

The [upper cup of the fountain](ESTATE.md#the-upper-bowl) is a separate CXII trial. The [saved CXII town](../../docs/BUILD.md#fountain-trial--cxii) passed the full set of layout checks after the step from CXI.

## CVIII · The estate paths

[![The manor, station, factory and church in the same order as on the town plan](tilt-cviii.webp)](town-cviii.webp)

Compare [the town from above](town-cviii.webp) and [the view across the roofs](roofs-cviii.webp). The [estate plan](estate-plan.webp) shows how to reach the loading gallery from the fountain and where the two station walks rejoin. Use the [camera table](estate-cameras.csv) to find the scene for each viewpoint.

[Walk through the estate](ESTATE.md) · [Build CVIII](../../docs/BUILD.md#estate-plan--cviii) · [Render the maps](../../docs/BUILD.md#render-the-maps)

## CVI · From the street bridge to the church

Start at the hotel in scene 08. Select **Street · Hotel corner** to look across the open bridge. At the foot of the hill, **Street · Back to the street bridge** looks the other way. In scene 04, **179 study · Church climb** looks uphill. Return to scene 08 for **Street · Church gate from the crest**. Numbered views 060 and 075 in scene 01 show the gate and steps.

[See the climb and check the stone edges](CLIMB.md) · [Build CVI](../../docs/BUILD.md#church-climb--cvi)

## CIV · Along the water

[Build CIV directly from v84.2](../../docs/BUILD.md#current-town--civ) · [See the street bridge from both banks](ARCH.md#civ--upstream-bank)

[Trace seven walks from the hotel](WALKS.md) or inspect [the small stones and grass returned to the upstream bank](ARCH.md#civ--upstream-bank).

## CIII · The street bridge

[Compare the bridge from both banks](ARCH.md). In the new trial the rise between the lamp pairs drops from 1.36 to 0.88 m. The road beyond the crest comes into view. The two numbered shots agree more closely, while the view along the river loses some precision.

## CII · The mill wing

[View 067 in the rebuilt town](067.webp) · [Original framing at 32:15](https://archive.org/details/PC_Longplay_382_Syberia?t=1935)

[![Before and after shortening the mill wing. From above, from the covered bridge and from Grand-Rue.](wing.webp)](wing.webp)

The brown roof belongs to the mill wing, the blue panes to the wing and main hall. The two rows use the same workshop geometry at the river end, the same cameras and the same crops. For clarity the [Blender study](window_study.py) isolates these two structures. The wheel, bridges, trees and other buildings are omitted.

**What changed.** In [the view at 32:15](https://archive.org/details/PC_Longplay_382_Syberia?t=1935), part of a second upper hall window appears behind the lettering on the bridge. Our long wing passed through the window. At the exposed end of the hall, the last 1.12 m of each of two panes projected beyond the brickwork. We pulled back [the rear wall of the wing](mill_depth.py) by two bays and [extended the hall masonry](hall_end.py). The gable facing the water, wheel, axle and river stayed in place. All [190 parts of the last pair of windows](hall_contacts.py) connect to the masonry. The [trim on the wing](wing_contacts.py) stays attached.

**What this fixes.** In camera 067 the wing now blocks 59 out of 861 sample points on the second upper window, down from 827. The new length of 5.53 m and the gap behind the wing are a trial. In [the street view at 1:26:45](https://archive.org/details/PC_Longplay_382_Syberia?t=5205), the arched wing window and the hall window next to the rose should be distinguishable. In 173 the wing still hides both hall windows. The window emerging on the far left in the lower right image is a different bay.

**Could we just move the wing?** Try [the two-ray check](mill_rays.py) on CII or CIII. The small round ornament at the top of the gable is near (132, 89) in the workshop’s 067 reference and (608, 105) in 173, on an 800 × 600 frame. The model puts it at (138, 91) and (732, 150). We used the saved camera shifts. The two viewing rays miss by 0.83 m. Their closest midpoint is 7.35 m east, 1.51 m north and 2.73 m higher than our ornament. Moving the entire mill that way would lift the paddles clear of the water. Even perturbing each reading by ±5 px at all 16 corners gives 2.40 to 3.07 m of lift. This assumes the ornament is the same in both shots and that the two Blender cameras are accurate. Either assumption could fail.

```sh
blender -b --disable-autoexec CII.blend --python-exit-code 1 -P studies/rebuild/mill_rays.py
```

To inspect the two buildings alone, use a new output folder. The command writes three PNGs at twice the size of the PC frame.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P studies/rebuild/window_study.py -- crossing.blend mill-views
```

## Inside the gate

[![The Voralberg gate opens onto the path to the fountain](open-gate.webp)](open-gate.webp)

This detail trial on the CI street shows the open leaf from 186 and the new key stem. Both the key and the mortar repair are part of the CII build. Compare [the approach at 30:21](https://archive.org/details/PC_Longplay_382_Syberia?t=1821) with [the return at 1:47:56](https://archive.org/details/PC_Longplay_382_Syberia?t=6476). Both shots look into the garden. They cannot identify which shop would be visible from inside the gate.

The view through the gate revealed a loose key and rivet heads. In all three poses, [a short stem and crosspin](key_stem.py) connect the key to the housing. The working dimensions are estimates. Each pose retains the original outline and 22 rivet heads. On either side of the entrance, light leaked through nine joints in the garden wall. We tested [recessed mortar](mortar.py) using the material already present in the gate piers.

## CI · At the water’s edge

In [the bridge view at 32:15](https://archive.org/details/PC_Longplay_382_Syberia?t=1935), the tips of the mill wheel barely rise above its rim. The model put the tips about 60 pixels too high in a frame 600 pixels tall. We shortened the [32 paddles](wheel.py), lowered the shaft by 52 cm and kept the bearing in the wall. All [197 original fittings](bearing.py) follow the assembly. The lowest paddle enters the water by 8.8 cm.

| Top of the wheel, measured down from the top of the frame | PC estimate | Before | CI |
|---|---:|---:|---:|
| Covered bridge, 067 | 295 px | 235 px | 285 px |
| [Street bridge at 1:49](https://archive.org/details/PC_Longplay_382_Syberia?t=109) | 264 px | 156 px | 199 px |

The wheel still appears too broad and too high from the street. The hub in 067 is about 13 pixels too low. The [quay rail](quayside.py) opposite the wheel now continues to the right edge of the street bridge view. We kept the spacing of the existing posts.

At the gate, [the hinge straps meet the pins](gate_foot.py) and both rollers sit on the paving in all three poses. We removed [six pieces of the earlier path](street_apron.py) that cut across the road surface. On the far side of the bridge we closed gaps along [both edges of the climb](climb_edge.py).

## C · Through the gate

Start in **08 · Grand-Rue**. The left leaf of the factory gate is open, as in [the return at 1:47:56](https://archive.org/details/PC_Longplay_382_Syberia?t=6476). Look through it towards the fountain, then switch to **From the threshold**. The clearance is offset to one side of the mechanism. In scene **01** the gate remains closed.

The [walk across Grand-Rue](crossing.py) starts on the notary’s steps, passes the bakery and joins the way down from the hotel. We sampled a strip 64 cm wide up to the fountain in the saved scene. The tests check 32,928 surface points and 2,373 clearance rays. On the hotel side, the [projecting gable](hotel_roof.py) now meets the roof over the arch. We repaired the faces of [320 paving blocks](paving.py).

Turn east at the hotel for the [street bridge](through.py). All 46 edge stones now sit on masonry. We checked the floor and overhead clearance at 54,036 points as far as the bend. In **Two crossings** the curved railing is in the foreground, the mill wheel on the left and the covered bridge beyond. We [trimmed a triangular extension of the bank](spillway.py) that cut across the view and removed a second water surface. The [camera check](crossings.py) compares five points on the railing and the two lamp rims with [the opening at 1:49](https://archive.org/details/PC_Longplay_382_Syberia?t=109).

Beyond the fountain, [the manor walk](garden_walk.py) runs from the garden fork past the ivy. We bedded 456 pieces of the forecourt and sampled 50,547 points on this approach. The earlier diagonal guide lines no longer appear on the plan. We still lack a reliable connection to the maze.

## XCIX · The sacristy and the churchyard

[![Outside and inside the same door. The exterior is from XCIX and the relit interior from C.](sacristy.webp)](sacristy.webp)

*Look for the spokes above the door on the right outside and the left inside. In C we placed [light sources](vestry_light.py) at the existing fixtures.*

Follow the path [past the lift at 1:28:17](https://archive.org/details/PC_Longplay_382_Syberia?t=5297) and [look back along the buttresses at 1:28:31](https://archive.org/details/PC_Longplay_382_Syberia?t=5311). A bare tree faces a door with a radiating fanlight. [Inside at 1:28:43](https://archive.org/details/PC_Longplay_382_Syberia?t=5323), the corresponding fanlight is on the left. The right door has coloured glass. We have no evidence for where that second door leads.

Our room was at the wrong end of the wall. We [moved the interior](sacristy.py), opened a recess through the wall and fitted steps, two rails and the existing closed door. The new scene 08 cameras **Sacristy steps** and **Sacristy doors** look at the same wall from opposite sides. The distance of 9.14 m from the lift is a model choice. The [tree](ash.py) appears at the edge of the forward view in the model. We cannot make it out there in the recording.

The churchyard test checks 9,660 samples of the walk, 300 railing contacts and 247 rays at the door. Those rays strike the wood and clear the masonry when the door layers are omitted. The [churchyard perimeter](perimeter.py) now has footings over the descending gallery. The gate brackets meet the piers.

On the way back, [three cut tree trunks](bend.py) have their missing sections and [the alders](canopy.py) now branch out from their original limbs. We kept the early crowns in reserve. The [church skyline](ridge.py) uses the dedicated horizon in scene 04. Behind the manor the [ridge](rear_grade.py) previously rose through camera 183. Its summit and the camera stayed fixed while the lower slope moved clear of the garden.

### One waterway, two crossings

The strongest link is in [the opening at 1:49](https://archive.org/details/PC_Longplay_382_Syberia?t=109). The sloping rail with repeating iron arches crosses the foreground. Beyond it, the water extends past the mill wheel on the left to the covered bridge. The embankment on the right leads towards the other end of that bridge. Both crossings appear at once.

[At 1:55](https://archive.org/details/PC_Longplay_382_Syberia?t=115) the projecting gable and the road come into view. [At 1:57](https://archive.org/details/PC_Longplay_382_Syberia?t=117) the railing, bench, lamp, wheel, rose and wall share a frame. These views support one waterway. They do not locate the separate second arch in 101, or fix either bank in metres.

### Two windows disagree

Compare the upper window in the curved wing with the upper hall window beside the rose. These are horizontal separations in 800 × 600 frames. The PC figures are estimates. The model values project the centres of the glass even where another surface hides them.

| View | PC recording | XCIX projection |
|---|---:|---:|
| [Covered bridge · 32:15](https://archive.org/details/PC_Longplay_382_Syberia?t=1935) | about 287 px | 263.9 px |
| [Street · 1:26:45](https://archive.org/details/PC_Longplay_382_Syberia?t=5205) | about 120 px | 2.9 px |

In 173 the wing almost hides the next window. Passing the route tests does not settle the factory position. [Repeat the measurement](windows.py) on a rebuilt file.

```sh
blender -b --disable-autoexec crossing.blend --python-exit-code 1 -P studies/rebuild/windows.py
```

On the longer wing in CI, a [second test](occlusion.py) aims at a 21 × 41 grid on each pane. Counting from the rose towards the mill, the tower blocks 0 of 861 samples on the first upper window and 827 on the next one in 067. In 173 it blocks all 861 on both. Other structures are excluded from this test. We found 80 cm of the second pane inside the solid brickwork, across its full width. Reframing alone cannot expose that part.

```sh
blender -b --disable-autoexec crossing.blend --python-exit-code 1 -P studies/rebuild/occlusion.py
```

### Would moving the tower fix it?

We [intersected sightlines](fit_wing.py) from 067 and 173 through the same upper window of the tower. The closest points on those lines are 9 cm apart. Moving the tower and its wheel together to their midpoint would put the lowest paddle at X = 29.09 m. The water ends at X = 26.01 m.

We repeated the test for all 81 combinations of −8, 0 and +8 pixels on the four image coordinates. The centre of that paddle still landed 2.20 to 3.97 m past the pond. This rules out a simple translation with the cameras, banks and axle length held fixed. It does not establish which of them is wrong.

```sh
blender -b --disable-autoexec crossing.blend --python-exit-code 1 -P studies/rebuild/fit_wing.py
```

## XCVIII · Four blocked or missing connections

[![Station forecourt and the open door in XCVIII, camera 074](074.webp)](074.webp)

- **The station.** The [forecourt at 1:42:43](https://archive.org/details/PC_Longplay_382_Syberia?t=6163) leads to an [open doorway at 1:42:57](https://archive.org/details/PC_Longplay_382_Syberia?t=6177). A piece of kerb projected 36 cm above our path, and the doors were shut. We [refitted the junction](station.py) and [opened the leaves](entrance.py), keeping the original meshes in reserve. The opening is visible in the reference. The 90° swing is our estimate. [The path check](check_station.py) follows two approaches, eight steps and a 1.20 m opening onto the platform.
- **The manor.** Follow [the right side of the house at 58:43](https://archive.org/details/PC_Longplay_382_Syberia?t=3523). Our boundary wall ran straight across the route. We [shortened one return](turn.py), laid 375 stones and [rejoined the rear walk](rear_turn.py). The maze still needs another common landmark. The manor doors stay closed.
- **The crypt.** A slab of earth blocked the passage after the stairs. We removed the material below the existing lintel. The [underground check](gallery.py) found at least 2.07 m of headroom along the sampled lines.
- **The hotel wing.** [At 1:55](https://archive.org/details/PC_Longplay_382_Syberia?t=115) and [17:21](https://archive.org/details/PC_Longplay_382_Syberia?t=1041) the end wall curves out above a narrow arch. Two high windows and a pitched roof give this corner a distinctive outline. We replaced the missing [gable](gable.py) on the existing footprint. Its roof pitch and hidden faces remain provisional.

## XCVII · The climb beyond the bridge

Our earlier road took a shortcut to the church while the foot of the climb ended in a field. Follow [the far end of the bridge](https://archive.org/details/PC_Longplay_382_Syberia?t=5209), [the climb](https://archive.org/details/PC_Longplay_382_Syberia?t=5227), [the church gate](https://archive.org/details/PC_Longplay_382_Syberia?t=5237) and [the steps inside](https://archive.org/details/PC_Longplay_382_Syberia?t=5249). The views establish an order. We cannot measure the turns between them.

In [this layout](approach.py), the church, crypt, cemetery and twelve cameras turn together through a quarter turn. The bridge stays put. The road now meets the curved ascent in 179. The model rises about 3 m before dropping to the gate. The compass bearing and this change in height are working assumptions.

After reopening both builds we sampled five tracks from the bridge to the gate, up the front steps and through the cemetery to the crypt entrance. The check covers 12,555 surface points. It ends at the entrance. The gallery beyond has its own test in XCVIII.

On the town side, the [north kerb and street](junction.py) and [south pavement](apron.py) now narrow together. A lamp opposite the bakery had only a crown. We [recovered its post](lampside.py) and [removed two unused uprights](shop_clean.py) from the hotel forecourt. The original fragments remain in the model studies.

## XCVI · From the gate to the works

One lamp base stood in the middle of the factory path. In the PC views at [30:31](https://archive.org/details/PC_Longplay_382_Syberia?t=1831) and [30:45](https://archive.org/details/PC_Longplay_382_Syberia?t=1845), the lamps frame the exits. We moved all the parts of four lamps onto the ends of the low garden walls. The two side paths now have 1.24 m between the bases in this model.

[![Courtyard 062 from the gate](062.webp)](062.webp)

[![View 064 along the factory path to the covered bridge](064.webp)](064.webp)

[Check the route](check_walk.py) in a reopened build with the command below. It follows the bend from just inside the gate, around the fountain and over the covered bridge to the factory sill. In XCVI the nine tracks span 64 cm. The first surface under each of 12,258 vertical probes stood between −8.5 and +10.5 cm relative to street datum. A further 1,530 probes check the west fork. Vertical probes can miss thin upright obstacles.

The [riverbank](kerb.py) now has paving ends, a bollard on its slab and stonework over the exposed bank. The [hillside](slope.py) has continuous shading across the rock faces and grounded tree trunks. We also restored the [lake bed](lake.py). The earlier district split had moved part of it to the estate. The new check compares 11,873 vertices to the original shore.

![Approach 173 in XCVI, looking past the end of the wall towards the bridge](173.webp)

## XCV · Walking to the gate

The entrance faces the hotel side of Grand-Rue. The gate is 8 m west of the hotel door along the model’s X axis. The fountain is 24 m inside the estate. These are working dimensions. The [street sequence](../gate/README.md) supports the order of the buildings and the side of the road.

![Gate 061 seen from the road in XCV](061.webp)

The camera looking back from across the bridge shows the two arched windows again. The first assembly had trees in front of the lens and a house cutting through the hotel wing.

![View 102 looking back across the rebuilt bridge](102.webp)

[Compare the PC view at 1:26:49](https://archive.org/details/PC_Longplay_382_Syberia?t=5209). The render above is from XCVI. In XCV we set the hotel back 2.75 m, fitted the end pier to the right bank and checked [the approach at 1:26:45](https://archive.org/details/PC_Longplay_382_Syberia?t=5205) again. Both lamps now fit in 173. We kept its lens and shift, and changed the camera position and aim.

The long bakery shot 058 has a 24.15 m near clip. It cannot tell us what lies between the camera and the shop. For an unobstructed check, use **08 · Grand-Rue**. Its [additional cameras](observations.py) stand in the actual street with near clips of 25 mm. They have no PC view numbers.

### How the model changed

- [Layout](layout.py) and [assembly](assemble.py) turn the estate and notary through 180° and move the hotel. The streets in 145 and 146 stay in their original study scenes. View 101 and the second arch move to scene 07.
- [The channel and pavement](bank.py) use 19 ground sections. The sidewalk opening now meets the gate. The two water levels differ by about 42 cm. A short spill joins them. Their connection is a model test.
- [The bend at the bridge](bridge.py) keeps the glass and ironwork together as the two windows move. [The wall](frontage.py) extends towards the bridge. The linked overview no longer draws retired parts and multiple gate poses at once.

- [The bench](seat.py) sits on the pavement. We tested 60 points on its four feet. [The garden](garden.py) uses 184 refitted stones at the fork. The [church lamps](lamps.py), [lamp feet](feet.py) and [trees](roots.py) now follow the local ground.

After reopening XCV, [the surface check](check_bank.py) sampled 7,563 points on the road, 1,640 on the sidewalks, 4,134 across the channel and 666 on the spill. The three longitudinal road traces had continuous support. The visible water stayed above its bed along six transects. The [first covered bridge render](https://github.com/zbrvvk/valadilene-workshop/blob/038e3337fb62eed0ccb2f3695efb24f2b0cbef68/studies/rebuild/067.webp) and first street plan came from XCIV, built from XCIII-Walls. The public build follows the same layout with the earlier model’s details.

## Build from v84.2

For the **current estate** follow [Build CXI](../../docs/BUILD.md#hedge-gate--cxi). The command below reproduces the earlier **CII** file used for the window and street tests on this page.

Download [Valadilene-v84.2.blend](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend) to a trusted checkout. From the repository root, use Python 3.11 or newer and Blender 4.3.2.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend crossing.blend
```

[The builder](build.py) checks the input checksum, builds a temporary model, opens it again and runs the placement and surface checks. It writes the result to a new file. Keep space for two additional Blender files, temporary reports and Blender’s own cache. If Blender is outside your PATH, append `--blender "/path/to/blender"`.

### Label the plan

In scene **05 · Town plan**, render the active camera at 100% and save the full 2600 × 2880 image as `plan.png`. Keep the original camera and frame. Run the following from the repository root.

```sh
python3 studies/rebuild/plan.py plan.png Valadilene.svg
```

The [14 landmarks](plan.py) are specified in model metres. The script places their labels over the rendered town and embeds the unchanged PNG in the SVG. The view crops the outer margin at the same scale as the [published plan](overview.webp). The numbers describe this Blender layout. Actual street lengths are estimates.

To verify the positions, run the [marker check](check_plan.py) on the saved model. It casts vertical rays through the 14 locations and compares them with camera 05. At the covered bridge it checks both roof and deck, at the sacristy both roof and rug, and at the crypt both cover and floor. The [camera table](../../docs/TOWN.md#camera-positions-in-cii) uses the same coordinates.

```sh
blender -b --disable-autoexec crossing.blend --python-exit-code 1 -P studies/rebuild/check_plan.py
```

### Which side of the street?

Use **Hotel and gate** in scene 08. From [point A](../../docs/TOWN.md#camera-positions-in-cii), the [camera](street.webp) faces the bridge on the way to the church. The hotel wing should be on the left, the striped wall and gate on the right. [The street sequence](../gate/README.md) supports that arrangement. The camera height of 1.81 m and 17 mm lens are choices for this inspection.

```sh
blender -b --disable-autoexec crossing.blend --python-exit-code 1 -P studies/rebuild/check_street.py
```

The [test](check_street.py) casts 520 rays through a horizontal band in the frame. It skips the boundaries of the fog volumes and counts the first solid surfaces. In each CII build 63 rays reached the hotel walls on the left. On the right 34 reached the piers and four reached the open gate leaf. None of those surfaces appeared on the opposite side in the sample. Swapping the two halves of the result makes the test fail. This checks the saved model. It cannot establish the gate’s distance from the bakery.

### Run the checks individually

Use fresh output names when running the stages separately.

```sh
sha256sum -c v84.2.sha256
blender -b --disable-autoexec Valadilene-v84.2.blend --python-exit-code 1 -P studies/rebuild/probe.py -- before.json
blender -b --disable-autoexec Valadilene-v84.2.blend --python-exit-code 1 -P studies/rebuild/assemble.py -- crossing.blend placement.json
blender -b --disable-autoexec crossing.blend --python-exit-code 1 -P studies/rebuild/check_bank.py -P studies/rebuild/check_layout.py -P studies/rebuild/probe.py -- after.json
python3 studies/rebuild/compare.py before.json after.json placement.json -17.4
blender -b --disable-autoexec crossing.blend --python-exit-code 1 -P studies/rebuild/check_walk.py
```

Open `crossing.blend` and select **05** to inspect the street from above. Use **01** for the closed gate, **04** for the climb to the church, **07** for the second arch, and **08** for the open gate and street-level views. The new working file is separate from the release.

We tested this route on a local rebuild of v84.2 from the original Community file using the [release scripts](../../docs/BUILD.md). We checked the geometry fingerprint again after reopening our local v84.2 build. Its compressed file checksum differs from the distributed binary. We used the builder’s `--rebuilt` option for that local copy, which the assembly script checks against the geometry fingerprint. Reopening the output gave 4,236 verified rigid placements, with all 5,341 original objects accounted for. The surface tests passed on this build as well.

## Historical placement trial

The first full assembly puts the notary, bakery and hotel on the same side of the street. Across the road the gates open into the courtyard. The station, gardens, covered bridge and factory move with the fountain. View 101 with the second arch has its own study scene until a fixed landmark places it.

### What failed in the trial

The [approach at 1:26:45](https://archive.org/details/PC_Longplay_382_Syberia?t=5205) shows the arched bridge and the factory in one frame. Moving the bridge beyond the workshops would put the rose window behind the camera. We instead tested a channel running from the factory under the street bridge. The trial still has problems. The hotel return blocks the left bank in 173 and the old pavement does not reach the new abutment. The opening sequence above later supplied a much stronger link between the crossings.

### First full assembly check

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

[probe.py](probe.py) records static local mesh fingerprints, world poses, light settings and camera frame rays. [compare.py](compare.py) reads a JSON object mapping source object names to the letters above. In the current build H includes 2.75 m in Y, and C maps (x, y) to (87.24 + y, 58.72 − x). F means fixed, T is a custom edit, X is set aside. An empty JSON object checks an unchanged copy. Use fresh paths for all outputs.

```sh
cd studies/rebuild
blender -b --disable-autoexec before.blend --python-exit-code 1 -P probe.py -- before.json
blender -b --disable-autoexec after.blend --python-exit-code 1 -P probe.py -- after.json
python3 compare.py before.json after.json membership.json -17.4
```

Game frames and full Blender files are excluded from the Git tree.
