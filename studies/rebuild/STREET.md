# How wide is Grand-Rue?

[Home](../../README.md) · [Build CXXIV](../../docs/BUILD.md#grand-rue--cxxiv) · [Reproduce the measurements](street_sections.py) · [Street geometry](street_scale.py)

## Hotel bend in CXXVII

[![Street · Approach to the bridge before and after the apron change](hotel-bend.webp)](hotel-bend.webp)

*CXXVI on the left, CXXVII on the right. Look at the line where the pale pavement joins the hotel corner.*

The lower curb now follows one continuous bend. At x = −4 m, the available width rises from 7.61 to 8.72 m. At x = 0 m it measures 8.54 m. Both ends of the bend, the opposite curb and the bridge stay in place. This is a modelling choice. Neither 173 nor its neighbouring inspection view establishes the exact edge behind the camera.

The first marker on the narrower riverside walk moved 67 mm along the path. A 1.20 m strip on the hotel apron now passes the obstruction test up to the transition. The test samples heights, including curb stones. It does not establish level access along the entire canal.

[Inspect the mesh change](hotel_bend.py) · [Build CXXVII](../../docs/BUILD.md#hotel-bend--cxxvii)

## Across from the bakery

[![Bakery, house with three bays and the recessed row in the model](bakery.webp)](bakery.webp)

The roadway in front of the bakery looked narrow in 058. The stone edges in the model are approximately 9.64 m apart. Moving the camera about 2.8 m closer, raising it by 0.43 m and changing the focal length from 69.93 to 64.78 mm explained most of the apparent difference. We kept the physical width here. The new camera also adjusts the viewing angle. Thinner foreground fog makes it easier to compare the rooflines.

In scene 08 use **Street · Across from the bakery**. Like 058, it uses a near plane to look past the opposite frontage. The new view clips at 21.5 m. The numbered camera retains its original settings.

### Does 058 determine the width?

The difference between two pixel rows is a useful framing check. It can still hide a disagreement in metres. The two ends of a vertical line in the image land at **different street positions**. To compare like with like, cast the twelve marked points onto one plane, interpolate each curb separately, then measure across the street at a common x.

| Model x | Edges at road level | Edges 15 cm higher | Higher plane with ±3 px per edge |
|---:|---:|---:|---:|
| −35 m | 9.84 m | 9.49 m | 8.74–10.25 m |
| −32 m | 9.97 m | 9.64 m | 8.89–10.40 m |
| −30 m | 10.16 m | 9.83 m | 9.06–10.60 m |
| −28 m | 10.30 m | 9.96 m | 9.19–10.74 m |
| −26 m | 10.42 m | 10.09 m | 9.31–10.88 m |
| −25 m | 10.50 m | 10.17 m | 9.39–10.96 m |

The last column moves the two marked edges towards or away from each other by three pixels each. These are sensitivity tests with the new camera held fixed. The range is not a statistical confidence interval. The central estimates widen eastward, but the existing 9.64 m fits inside all six ranges. An independent reverse view would help distinguish a widening street from an error in perspective or curb selection.

## The approach to the canal

[![The same camera in CXXI and CXXIV. Follow the curb below the bench on the right and the curved pavement on the left.](approach24.webp)](approach24.webp)

*CXXI on the left, CXXIV on the right. Both use the pose of Street · Road to the canal. It was placed temporarily in the earlier model.*

The old approach squeezed into a narrow lane long before it reached the bridge. Two overlapping pavements also ran along the hotel side. The new road widens the foreground and meets the existing curved walk. The bridge deck, the lamps at its entrance and the hotel walls stay in place.

| Section in town coordinates | CXXI | CXXIV |
|---|---:|---:|
| Bakery, x = −30 m | 9.64 m | 9.64 m |
| Start of the bend, x = −7.73 m | 8.80 m | 8.80 m |
| Hotel, x = 0 m | 5.20 m | 8.40 m |
| Approaching the bridge, x = 2.5 m | 5.24 m | 7.93 m |
| Before the bridge lamps, x = 9.3 m | about 5 m | about 5 m |

These are horizontal sections of the proposed model. The original images alone do not determine absolute distances. The old double pavement makes the effective edge ambiguous. We measured the roadway at its lower curb.

### The second narrowing

[![Plan of the lower approach with six measured widths, the previous two sections and a dashed alternative](hotel-plan.svg)](hotel-plan.svg)

CXXIV still had a kink on the hotel side. From west to east the model narrows from 8.80 to 7.61 m at x = −4, opens back out to 8.42 m near x = 0.41, then narrows again towards the bridge. The straight part of the old apron meets the new curve at x = −4. Its slope changes abruptly. A smooth approach would be plausible here, but the existing sidewalk also needs room.

The dashed line tests a single smooth transition from (−7.73, −4.18) to (1.17832, −4.3995), leaving the bank opposite unchanged. At x = −4 it would widen the road to 8.72 m and take **1.11 m** out of the paved apron. CXXVII implements this alternative.

From **Street · Road to the canal** the existing edge at x = −4 and z = 0.16 projects to (1123, 1152), well outside the 800 × 600 frame. Even perfect agreement with the five curb marks farther east cannot settle the question. Look back from 102 or east from **Street · Approach to the bridge**. Can you identify the hotel-side edge just before the bend?

## What the pictures constrain

[058](../../docs/VIEWS.md#cam-058) and [173](../../docs/VIEWS.md#cam-173) are compared at 800 × 600. The [calculation](street_sections.py) uses approximate curb lines at six columns across 058 and five across 173. Run it with standard Python 3.

| Mean absolute vertical discrepancy | Before | After |
|---|---:|---:|
| Gap between the two curbs in 058, camera fit only | 18.0 px | 3.6 px |
| Right curb in 173, same comparison camera for both profiles | 16.5 px | 2.9 px |

These marks helped guide the fit. They measure agreement at the sampled columns. The largest remaining question is the distant mill. It appears too small and too far right from the hotel. Moving the whole building based on this one view would also affect [067](../../docs/VIEWS.md#cam-067), where the wheel, the round window and the entrance can be seen together.

## The distant mill

The copper boss is the rounded ornament at the top of the river wing. If both pictures show the same feature, its centre should lie on the two corresponding sight lines. In the current model it projects to (138, 91) in 067 and (733, 150) in 173, on an 800 × 600 grid. Our approximate marks are (132, 89) and (608, 105).

| Cameras | Shortest distance between the two rays | Shift to their midpoint over 81 trials |
| --- | ---: | ---: |
| 067 and 173 | 0.83 m | 7.43–8.56 m |
| 067 and Road to the canal | 2.43 m | 6.35–7.46 m |

The middle column uses the original marks. For the last column, each of the four pixel coordinates varies by −5, 0 or +5. These are diagnostic distances. They depend on the lens, viewpoint, identification of the boss and the assumption of a single rigid layout. Moving the wing by that amount would also require checking its connection to the hall, waterwheel, quay and covered crossing. The wing stays in place pending a second independent feature.

Run [mill_rays.py](mill_rays.py) in the rebuilt file to repeat the measurement.

## Is the mill too small, or too far across?

Stand by the hotel and look towards the bridge. The mill above the striped wall still looks too small in the model. One way to separate framing from the relative positions is to align the **two lamps at the near end of the bridge**. Use the centre of each cluster of lights, above the upright.

[![Positions of the front wall and roof ornament after lining up both near lamps](mill-and-lamps.svg)](mill-and-lamps.svg)

| View | Left lamp | Right lamp | Roof ornament | Wall edges | Ornament after alignment | Wall width after alignment |
|---|---:|---:|---:|---:|---:|---:|
| [PC 173](../../docs/VIEWS.md#cam-173) | 157 | 428 | 608 | 532–681 | 608 | 149 |
| Blender 173 | 152 | 389 | 732 | 682–775 | 820 | 106 |
| Street · Road to the canal | 156 | 412 | 709 | 661–748 | 742 | 92 |

All entries are horizontal pixels on an 800 × 600 grid. The PC marks are approximate. Model marks use the projected centres of the three lights on each post, the mean of the copper ornament vertices and the two top corners of the front brick wall. The model coordinates were rounded to whole pixels before alignment. This explains the one-pixel difference from the roof measurement above.

To repeat the calculation, let **L** and **R** be the two lamp columns and **x** the column of a point on the mill. The aligned column is `157 + 271 × (x − L) / (R − L)`. Positions beyond 800 are possible after this rescaling. An image crop or a change in focal length at the same camera position and orientation leaves these relative positions unchanged.

The second camera brings the centre 78 px closer to the target but makes the wall another 14 px narrower. Even allowing each PC lamp and the ornament to move by eight pixels in either direction, the gap from the right lamp to the ornament is between 0.57 and 0.77 times the lamp spacing. In the two model views it is 1.45 and 1.16. The discrepancy survives that uncertainty.

Before moving any walls, compare the **near corner of the mill**, the top of the upper window and the point where the wing hides the hall in [067](../../docs/VIEWS.md#cam-067). The interval above only tests the reading of three marks. Camera position, orientation and the geometry of both river banks are still open questions.

[Report a design error](https://github.com/zbrvvk/valadilene-workshop/issues/new?template=visual-error.md). A camera number and a sentence about a shape, proportion or overlap are enough. AI agents must start each report or reply with `[AI agent]`.
