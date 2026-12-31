# The five paths at the fountain

[Workshop](../../README.md) · [Town plan](town-cviii.webp) · [Build CXVI](../../docs/BUILD.md#mill-hood--cxvi) · [CVIII camera positions](estate-cameras.csv)

[![Looking back at the fountain from the garden with the rose window of the factory behind the iron lamps](estate-fountain.webp)](estate-fountain.webp)

The fountain sits between the Voralberg gate and four paths. Stand on the garden path and look back. The mill wheel appears to the left of the statue. The factory rose window is on its right. Turn around and the path runs straight towards a gap in the hedge.

## From the hotel

[![Five walks from the hotel and thirteen camera positions in the estate, marked on the Blender plan](estate-plan.webp)](estate-plan.webp)

The circles locate the cameras. Each arrow follows the centre of a shifted Blender frame, projected onto the ground. Numbers refer to the [camera index](../../docs/VIEWS.md). On shared stretches one line covers several routes. All five start at the hotel and pass through the same gate.

| Destination | Distance on the plan | Look for |
| --- | ---: | --- |
| Loading gallery | 72.2 m | The turn onto the raised platform |
| Factory | 92.9 m | The arched sign at the covered bridge |
| Station | 104.5 m | The short diagonal past the trees |
| Station via park | 125.1 m | The turn off the manor walk |
| Manor court | 129.4 m | The long path between the low kerbs |

These are horizontal lengths in the Blender model. The gate location, the relation between the hedge maze and the manor grounds, and the distance across the park are still estimates.

## The upper bowl

[![Courtyard in 062. CVII on the left and the reopened CXII town on the right. The water meets the lighter inner shoulder.](cup-light.webp)](cup-light.webp)

In the saved **062** view, CVII is on the left and CXII is on the right. Compare the pale stone below the rim and the reflection under the feet. The two builds also differ in shading and sample count. The light band looks wider and less mottled than in the PC image. The figure and far edge of the bowl sit lower in our frame.

[![Two cutaways of the upper cup. On the left the high water layer approaches a steep wall. On the right the shoulder reaches farther in.](basin-quarter.png)](basin-quarter.png)

**Left · CXI. Right · CXII trial.** Each quarter shows the same 90° sector under the same light. The [section renderer](basin-quarter.mjs) traces the model profiles directly. It uses opaque turquoise for the water layer and hatching on the cuts. The layer marks the rendered surface. It leaves the space below empty. The view omits the pedestal, statue, ripples and rim mouldings. [See dimensions in section](basin-section.svg).

Look below the feet of the bronze figure in **062**. The top of the water mesh used to stop about 16 mm short of the stone. The model also had six separate strips around the cup. The [CXII trial](basin_profile.py) joins the strips, closes the underside and raises the inner shoulder. The outer edge of the bowl and the bronze figure stay in place.

The [section calculation](basin-section.mjs) uses an 80-sided bowl and a 96-sided water surface at the measured heights. At 320 evenly spaced angles, 0.1 mm below the surface, the water now extends 5.5 to 6.1 mm into the stone. A second test casts rays into the actual meshes in Blender. Both checks address the joint. The same checks passed on reopening the CXII town built from CXI.

[![The rim in profile and the ripples beneath the bronze figure in the two new scene 08 views.](cup-detail.webp)](cup-detail.webp)

The inspection cameras show the curved underside and the junction with the pedestal. The ripples still form very regular circles. All 9,506 ripple vertices lie within 2 mm of the water level and at least 48 mm inside the edge of its top face. The water mesh is a thin surface layer, so the cutaway shows an empty space beneath it.

[Build the trial](../../docs/BUILD.md#fountain-trial--cxii) · [Look up 062](../../docs/VIEWS.md#cam-062)

## Two pairs of lamps

**064 → 063.** The path past the bench ends at a short flight of steps. From the side, the platform has slender posts, hanging lamps and a loading mechanism under the curved roof.

[![The steps seen from the fountain in 064 and the side of the loading platform in 063](estate-gallery.webp)](estate-gallery.webp)

**065 → 067.** The factory approach leads over water. Look for the wheel, the iron lettering and the round window high on the brick wall. They distinguish this crossing from the loading platform.

[![The mill seen through the lamps in 065 and from the entrance to the covered bridge in 067](estate-bridge.webp)](estate-bridge.webp)

The new [walk check](check_walk.py) follows nine lines across a 64 cm strip. All nine cross five risers. The 3,996 vertical samples reach the gallery floor about 72 cm above the model datum. Vertical sampling can miss a thin upright surface between samples.

### A lamp behind the fountain

[![The saved view, two trial projections and a plan showing where the fountain blocks the right lamp.](court-sightlines.svg)](court-sightlines.svg)

In [065 at 32:07](https://archive.org/details/PC_Longplay_382_Syberia?t=1927), the pair of lamps lies roughly halfway and four fifths of the way across the frame. In the rebuilt town the second lamp almost leaves the picture. Moving it back onto the path would undo the [clearance between the marble bases](court.py).

Keep the lamps where they stand. What happens if only the camera changes? The dashed lines mark rough readings of the PC frame, about X = 398 and 630 in an 800 × 600 image. We sampled the axes 1.20 m above the model datum.

| View | Lens | Left X | Right X | Closest approach to cup axis in plan |
| --- | ---: | ---: | ---: | ---: |
| Saved 065 | 35.68 mm | 517 | 793 | 1.130 m |
| Far trial | 51.50 mm | 403 | 632 | 0.509 m |
| Near trial | 30.00 mm | 421 | 641 | 1.069 m |

The far trial comes closest to both guide lines. But the ray to the right lamp crosses the side of the cup. The whole segment lies between Z = 1.20 and 1.24 m, where even the inscribed radius of the stone’s outer profile exceeds 0.88 m. The near trial misses the outside of the cup by at least 10 cm in plan. These distances describe the ray to the **right** lamp.

The [calculation](court-sightlines.mjs) checks all five rays of the saved camera. The [two trial poses](court-views.json) retain its shift and 4:3 frame. The calculation covers the upper cup alone. We also checked six rays against all the geometry in the saved CXII town. The saved and near views hit lamp iron on both sides. In the far view the first hit is on an iron rib of the bowl. Its object name also covers the figure. The hit is at Z = 1.219 m and radius 0.931 m, just outside the marble at radius 0.925 m.

[![Three 065 proofs in order. The right post nearly leaves the saved view. The bowl hides it in the far view. Both posts are visible in the near view.](three-lamps.webp)](three-lamps.webp)

From left to right, the **saved camera**, the **far trial** and the **near trial**, each rendered at 640 × 480 with 18 Cycles samples. The near view keeps both posts but the edge of the cup still enters on the right. The PC view leaves that edge clear. Keep 065 unchanged until the rose window and bridge entrance also line up.
 [Try both cameras in a temporary Blender session](../../docs/BUILD.md#factory-lamps-in-065). The saved model is unchanged.

### The wall behind the gallery

Through the right-hand openings of **063**, the PC view shows railings with the far wall behind them. In this model a much nearer wall fills the gaps. A [visibility test](gallery_rays.py) identifies it as the boiler wing and its lower court. It samples the middle of each frame on a 32 × 24 grid. For 063 we keep the rightmost 12 columns, where the difference is visible.

| Camera | Rays | Boiler wing and court | Gallery roof and supports | Bridge group |
| --- | ---: | ---: | ---: | ---: |
| 063 | 156 | 105 | 45 | 0 |
| 064 | 416 | 95 | 41 | 0 |
| 065 | 416 | 16 | 0 | 26 |
| 067 | 416 | 0 | 0 | 97 |

The table counts first intersections in three groups. It agrees in CVII, a clean rebuild of CVIII from v84.2 and the saved CXII town. Glass counts as a surface. Other hits and misses are omitted.

The bridge column counts names beginning with `Passerelle`. Three more rays in 065 and seventeen in 067 hit brackets, joints or fittings whose names begin with a build number. Including those pieces would give 29 and 114. The script reports the narrower group.

The boiler wing also appears in the view down the path. We left it in place pending a second constraint on its depth.

Run the test on the saved model with scene 01 active.

```sh
blender -b --disable-autoexec Valadilene-CVIII.blend --python-exit-code 1 -P studies/rebuild/gallery_rays.py
```

## Through the garden

[![The gap in the hedge in 070 and the side garden in 183](estate-hedge.webp)](estate-hedge.webp)

The niche at the end of **070** makes it easy to find the axis of the little hedge walk. **183** shows the side wall of the manor. In CVII a separate pair of fence panels projects in front of the gate. [Inspect the later fit](#two-panels-beside-the-gate). The camera cut leaves a gap between the two locations. The connecting lane on the map is a proposal. The [later study of the wall](#the-wall-behind-the-manor) revisits the bright lawn in 183.

[![The central window of the manor in 068 and the curved parapet in 069](estate-manor.webp)](estate-manor.webp)

Approach the house in **068**, then look at the same door in **069**. We reduced the local mist to see the edges of the porch. The density is a lighting choice. The door, lamps and steps stayed in place.

### Two panels beside the gate

[![070 in Blender. Earlier bars at left, the two panels against the posts at right, with the niche visible through the hedge.](gate-light.webp)](gate-light.webp)

In **070**, compare CVII on the left with CXI on the right. The camera is unchanged. The earlier render used 48 samples and the later one used 168. The recess and the wet path now have separate lights.

[![Two panels in front of the posts on the left. The rails reach both posts on the right.](gate-panels.png)](gate-panels.png)

**Left · CX. Right · CXI.** The [oblique study](gate-panels.mjs) shows just the two panels and post shafts. The green strip marks the 1.70 m test width. Gold picks out the finials. The swinging leaves, feet, ornaments and hedge are omitted. [Front elevation and plan](gate-fit.svg).

Two fixed panels used to stand 1.687 m in front of the line through the posts. Their vertical bars looked like part of the open gate in **070**. In CXI the six horizontal rails meet the two gateposts. All 24 finials follow their bars. The open leaves retain their previous positions.

In the [plan](gate-fit.svg), follow the arrow towards the niche. The earlier line of bars sits closer to the viewer, just ahead of the open gate. The gate itself stays put.

The [Blender gate test](bower.py) checks the ironwork inside a 1.70 m wide strip up to 2.15 m above ground. It includes the feet above 25 mm, the posts, both swinging leaves and their fasteners. The measurement applies to the ironwork. The foliage around it varies in depth.

The two new scene 08 cameras look towards the niche and back towards the courtyard fountain. They do not establish a path from the niche to the manor. [Build CXI](../../docs/BUILD.md#hedge-gate--cxi)

## The wall behind the manor

[![View 183 above and 184 below. CVIII on the left and CIX on the right.](garden-wall.webp)](garden-wall.webp)

Read across each row. In **183**, follow the dark return of the path to the ladder. In **184**, the same ladder casts a shadow across the lower courses of stone. The doorway still appears too close to the cart in the tighter view. The straight strip of road beyond the fir is visible in 183 and needs further work.

Both columns use the same numbered cameras and Cycles settings at 1024 × 768 and 80 samples before resizing. In CIX the [brick, grass and damp stone](orchard.py) use local copies of their materials. A narrower light picks out the ladder. The hedge has [38,463 additional folded leaves](hedgerow.py) on the existing crowns. The sampled 90 cm walking strip around the bend remains clear.

For another angle in scene **08**, choose **Street · Garden wall** or **Street · Ladder and threshold**. These are model inspections. Neither replaces a numbered shot. [Camera table](garden-cameras.csv) · [Build CIX](../../docs/BUILD.md#rear-garden--cix)

## The station

[![The clock above the station roof in 072 and the entrance between two lights in 074](estate-station.webp)](estate-station.webp)

The clock sits to the right of the tree in **072**. The extra path crossing the bottom of our frame is still unexplained. It is part of the model’s approach through the park. In **074** the station sign appears too bright and the ironwork casts less of a shadow across the platform.

[![The new view towards the station and the return view from the edge of the platform approach](estate-return.webp)](estate-return.webp)

For the return walk, open scene **08**. **Street · From the park** faces the station. **Street · Station to the fountain** looks the other way. These are extra workshop cameras. Both paths use the same steps and the same 1.20 m opening into the station.

### Framing the clock

[![The same CX station in 072 on the left and from Maple and station on the right](station-maple.webp)](station-maple.webp)

Follow the diagonal footpath at the bottom of **072** on the left. The path leads to the manor. The right image uses **Street · Maple and station** in scene **08**, about 5.7 metres from the original camera with a 40.25 mm lens. The road and kerbs fall below the picture. We kept the original view so that both interpretations can be inspected. Neither establishes the original camera position.

The [framing check](station_name.py) clips the faces of two path sections and four kerbs against each camera’s field of view, including the vertical shift in 072. All six enter the original frame. None enter the alternate frame. This test concerns geometry, so it does not account for grass obscuring the stone.

[![On the left the earlier name board in CVII. On the right the lower, narrower board in CX. The same stairs and doorway remain in view.](station-brass.webp)](station-brass.webp)

In **074**, the new lettering is 21% narrower. It sits 88.5 cm lower, on the axis of the door. The dimensions are a visual fit. The ends of ten pins previously extended past the glazing. Each now enters one of two rails that meet the vertical frames on either side. The door still opens inwards, with a clear width of 1.20 m.

The second new camera, **Street · Below the station clock**, looks up at the lettering from the terrace. The light on the far wall is a trial. In the PC view the ironwork casts longer diagonal shadows. The two renders of 074 have different sample counts and lighting, so compare outlines first.

[Build CX](../../docs/BUILD.md#station-entrance--cx) · [Check station access](check_station.py)

## What changed in the mist

[![CVI on the left and CVIII on the right. Upper row, the path in 064. Lower row, the manor in 068.](estate-light.webp)](estate-light.webp)

Read each row from **CVI** on the left to **CVIII** on the right. In 064 the far steps emerge beyond the lamp. In 068 the doorway and individual paving slabs are easier to distinguish. Both pairs use the saved cameras, 800 × 600 pixels, 24 Cycles samples and no denoising. The montage is scaled down as a unit.

The change combines two edits. Path stones have separate side shading, and the two local mist volumes retain 27% and 34% of their previous densities. The darker lawn in the original side garden remains a reason to revisit the light around 183.

## Check a camera

Open the [CXII camera table](court-cameras.csv) for positions and directions. Use scene 08 for 186 and scene 01 for the other numbered pictures here. The links below lead to the PC recording index. A matching timestamp identifies a shot. It cannot establish the distance across a cut.

| Section | Numbered views |
| --- | --- |
| Gate and fountain | [186](../../docs/VIEWS.md#cam-186) · [062](../../docs/VIEWS.md#cam-062) |
| Loading gallery | [064](../../docs/VIEWS.md#cam-064) · [063](../../docs/VIEWS.md#cam-063) |
| Factory bridge | [065](../../docs/VIEWS.md#cam-065) · [067](../../docs/VIEWS.md#cam-067) |
| Garden and manor | [070](../../docs/VIEWS.md#cam-070) · [068](../../docs/VIEWS.md#cam-068) · [069](../../docs/VIEWS.md#cam-069) · [183](../../docs/VIEWS.md#cam-183) · [184](../../docs/VIEWS.md#cam-184) |
| Station | [072](../../docs/VIEWS.md#cam-072) · [074](../../docs/VIEWS.md#cam-074) |

For 067 the older index gives a nearby passage. The [mill study](README.md#cii--the-mill-wing) also checks the sign against the earlier view at 32:15.

The town views are Blender renders. The two isolated 3D details, sections and sight lines use model dimensions and illustrative colours. The numbered views retain their original shifts, clipping and 4:3 frame. The main pairs use CVII with Cycles. The lighting comparison uses CVI and CVIII. The [map](estate_map.py) uses the CVIII Workbench colours. Both files have the same camera table.

[The street bridge and the church](CLIMB.md) · [Full plan and aligned view](../../docs/TOWN.md#the-town-in-cviii) · [Build and verify](../../docs/BUILD.md#estate-plan--cviii)

## Between the lamps

[![065 with the right lamp at the edge, then the wider walk in CXIII with both plinths visible](approach.webp)](approach.webp)

**Left · CXII, camera 065. Right · CXIII, scene 08.** Follow the two stone plinths at the entrance to the factory walk. We kept the lamps, fountain and path in place. A 26 mm lens just off the basin gives a clear view of both posts. The new view also uses darker planting and less light in the river mist. The renders use different sample counts.

On an 800 × 600 frame the two posts at 1.20 m project to columns 415 and 661, compared with 517 and 793 in 065. The [Blender check](mill_perspective.py) hits the base, stem and upper ironwork of each lamp before reaching any other solid object on those six rays. The rose window is still too far left relative to the lamps. The new view is a proposal for inspection, and 065 is still available in scene 01.

## The ladder at the dormer

[![Camera 168 with a bare landing in scene 01, then the top rungs and two shoes against the outer board in scene 08](dormer.webp)](dormer.webp)

Select **168** in both scenes. The cart in scene 01 stops below the first floor. In scene 08 the rails rise past the ivy and meet the wooden landing on the right. Both renders use the same lens. The two sample counts differ.

The stored tall ladder includes its own base. Showing the entire object would double up the bottom section at the cart. We [fitted the upper two flights](dormer.py) to the existing rails and added the clamps and two steel shoes. The original collection stays in reserve.

The saved [CXIV model](../../docs/BUILD.md#dormer-ladder--cxiv) passed a triangle intersection check on all 84 parts of the extension. Every one of the 20 rungs meets two rails. Four clamps meet the cart. Each shoe rests on the last plank at four sampled points and all four wheels touch the lawn. These tests check static contact. We have not modelled the deployment mechanism.

In scene 08 try **Street · Dormer landing** to inspect the shoes, then **Street · Cart and garden door** to look back from the path. The doorway now appears at the right edge. The cart still faces the camera too directly compared with 184.

## The iron curls

[![Same camera, 168. On the left the ornaments disappear behind the shutter. On the right the scrolls follow the tapered panels beside the opening.](cheeks.webp)](cheeks.webp)

Look at the narrow panel beside each shutter. In CXIV the back of the iron stopped **11 mm** short of the sheet. The top curls also crossed its curved edge. We fitted the width of each curl to the copper at its own height. The back of the iron now enters the sheet by 0.75 mm and the narrowest horizontal margin to the outer edge is 7 mm.

In the [CXV check](copper.py), triangles from all 370 short pieces of iron meet the two sheets. Each of the 24 louvres meets its frame at both ends. The leaves have turned 22° on the same hinge axes. Two local materials follow the direction of runoff on the copper roof. Reflected light inside the opening makes the timber visible.

The pictures use scene 08 and the same camera with different sample counts. [Build CXV](../../docs/BUILD.md#dormer-copper--cxv) to inspect the joins from either side. The panel joints are a modelling proposal. Their dimensions come from this mesh.

## Above the rose window

Open the [earlier frame 067](mill-067.webp) at full size. The fine white slit just below the curved iron hood is sky. At the equivalent of column 556, row 24 in an 800 × 600 image, the camera ray passed straight through the building.

[CXVI](../../docs/BUILD.md#mill-hood--cxvi) fits a narrow iron panel between the top of the cornice and seven facets of the hood. The [profile and visibility test](hood.py) measures both edges of the panel at 139 sections. All 1,095 rays in the small test rectangle now meet a surface. The panel itself is the first hit on 333 rays in the saved upgrade.

This repair concerns the mill façade. [The open question about the bridge canopy supports](https://github.com/zbrvvk/valadilene-workshop/issues/2) remains a separate investigation.
