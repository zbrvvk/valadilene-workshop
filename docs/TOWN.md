# How does Valadilène fit together?

[Workshop](../README.md) · [Gallery](GALLERY.md) · [Camera index](VIEWS.md) · [CII cameras](#camera-positions-in-cii) · [Previous layout](town.jpg)

[Walks from the hotel](../studies/rebuild/WALKS.md) traces both station approaches, both bridges, the church steps and the way to the crypt.

## The town in CVIII

[![Looking from the station towards Grand-Rue, with the manor on the left and the church on the right](../studies/rebuild/tilt-cviii.webp)](../studies/rebuild/tilt-cviii.webp)

[![The same town from above, with fourteen named landmarks](../studies/rebuild/town-cviii.webp)](../studies/rebuild/town-cviii.webp)

Move straight down the page to compare the river, the two crossings and the church. The plan and the tilted view have the same horizontal scale. Both use the same 4,511 objects. The tilt is a separate render of scene 05. The original [scene 06](../studies/rebuild/roofs-cviii.webp) looks across the estate from the other side.

[![Routes through the courtyard to the station, manor, loading gallery and factory](../studies/rebuild/estate-plan.webp)](../studies/rebuild/estate-plan.webp)

From the gate, look past the fountain. The steps in **064** lead to the **063** loading gallery in the lower right of the courtyard. For the factory follow the blue line from **065** to the covered bridge at **067**. The two station routes meet below the steps in **074**. The plan shows distances along the model paths. The position of the hedge maze relative to the manor and the turn beyond the street bridge are provisional.

[Estate gallery](../studies/rebuild/ESTATE.md) · [82 camera positions](../studies/rebuild/estate-cameras.csv) · [Build CVIII](BUILD.md#estate-plan--cviii) · [Render matching maps](BUILD.md#render-the-maps)

## Grand-Rue, the estate and the church in CII

[![Plan of Grand-Rue, the estate, the two bridges, station and churchyard](../studies/rebuild/overview.webp)](../studies/rebuild/overview.webp)

The gate is now across the street from the hotel area. Heading towards the church, the wall is on the right. From the gate, follow the path to the fountain. The factory is across the water on the left. The station lies beyond the garden. At the street bridge, the road narrows. It now meets the climb to the church. The direction of the climb and the western extent of the wall are estimates. [Inspect the new Blender assembly](../studies/rebuild/README.md) · [Compare the earlier layouts](../studies/gate/README.md)

From the iron rail of the street bridge, [look towards the mill wheel and covered bridge](../studies/rebuild/README.md#one-waterway-two-crossings). Both bridges appear in the opening sequence. The [spacing of the two factory windows](../studies/rebuild/README.md#two-windows-disagree) still conflicts with our street view.

## Camera positions in CII

[![Street cameras and their viewing directions, with the near clip of 058 shown as a dashed line](../studies/rebuild/rays.webp)](../studies/rebuild/rays.webp)

Follow the street towards the church at **A**. Turn right at **061** for the gate and **062** for the fountain. Continue down the street instead to reach **B**, the view from the bridge towards the mill. A and B are inspection cameras in scene 08. The other numbers correspond to the [PC views](VIEWS.md).

**Why the bakery view can mislead us.** The dashed part of the centre ray lies in front of the near plane of 058. A wall could stand there and never appear in the render. Check the same stretch of pavement from **Bakery from opposite pavement** in scene 08 before extending the estate wall.

[Camera coordinates](../studies/rebuild/cameras.csv) cover the 57 numbered cameras in scene 01 and 16 street views in 08. The arrows show the horizontal direction through the centre of each frame, including lens shift. Their lengths are illustrative. The table gives world coordinates in metres, unit rays, near planes and pixel coordinates measured from the upper left. Use `full` for the uncropped 2600 × 2880 render and `plan` for the 2320 × 1710 image above. Blank pairs lie outside the crop. Views 101, 145 and 146 have separate origins.

To regenerate the table from the [saved poses](../studies/rebuild/README.md#run-the-checks-individually), run `python3 studies/rebuild/cameras.py after.json > cameras.csv`. We obtained identical tables from both CII builds.

## Earlier model layout

**The maps below document existing geometry. Do not use them to place the factory gate.** Two other connections remain open. How does the forest gate lead to the bridge? Where does the manor garden meet the maze? The 2002 PC game cuts away at both places. A fixed landmark on either side of a cut could change where we put an entire street.

[![Plan of v84 showing the forest path, gate and station](town.jpg)](town.jpg)

We drew the map from [the public v84 model](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84). The measurements from later trials appear separately below. The [v84.2 download](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84.2) still contains the original paths.

[![Across the roofs towards the rose window and the station](previews/town-south.webp)](plates/town-south.jpg)

*Looking across the street towards the factory and the railway in v84.1. This clay view helps locate buildings. Use the plan above for distances. [Higher view](GALLERY.md#from-above) · [Find a camera](VIEWS.md).*

[![The entire town seen from directly above in scene 05 of Blender](previews/viewport-plan.webp)](plates/viewport-plan.jpg)

*Select **05 · Town plan** in the [Blender file](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend) to inspect the buildings. Scene [06](plates/viewport-rooftop.jpg) looks across the same roofs.*

## Where the cameras stand

This section uses the earlier v84 layout. [See the new camera positions in CII](#camera-positions-in-cii).

In Blender choose **05 · Town plan** from the scene selector at the top right. **06 · Factory and station** looks across the roofs. Press **Numpad 0** if you have left the camera view. Both scenes share the town meshes with scene 01. Moving a building changes it in every linked scene. The two cameras use the same framing as our clay pictures. The working views use Workbench. They omit the fog volumes and some grass and ground detail.

[![Nineteen camera positions and viewing directions on the town model](previews/camera-map.webp)](plates/camera-map.jpg)

The dots mark the cameras. The gold arrows point towards the centre of each frame. A marker on a roof can represent a camera inside the building below. The station is at the top, the hotel at the lower left. **Choose a number** to see the matching time in the PC recording.

| Area | Camera index |
|---|---|
| Grand Hôtel, bakery and notary | [053](VIEWS.md#cam-053) · [058](VIEWS.md#cam-058) · [059](VIEWS.md#cam-059) |
| Fountain and factory approach | [062](VIEWS.md#cam-062) · [063](VIEWS.md#cam-063) · [065](VIEWS.md#cam-065) · [066](VIEWS.md#cam-066) · [067](VIEWS.md#cam-067) |
| Inside the workshop | [079](VIEWS.md#cam-079) · [103](VIEWS.md#cam-103) |
| Manor and canal | [068](VIEWS.md#cam-068) · [069](VIEWS.md#cam-069) · [101](VIEWS.md#cam-101) |
| Station and platform | [072](VIEWS.md#cam-072) · [074](VIEWS.md#cam-074) · [155](VIEWS.md#cam-155) |
| Dam and church hill | [109](VIEWS.md#cam-109) · [179](VIEWS.md#cam-179) · [075](VIEWS.md#cam-075) |

[Clean overhead view](plates/town-plan.jpg) · [Full size with arrows](plates/camera-map.jpg) · [All 60 cameras](VIEWS.md)

<details>
<summary>Measure a distance or locate another view</summary>

This 2496 × 2184 orthographic render covers 208 × 182 metres in v84.1. The top of the image is **+Y** in Blender. Every metre spans 12 pixels. The drawing shows the model layout, which still has gaps. A camera position gives no evidence that a path is walkable.

Get X and Y in metres from `location_m` in [cameras.json](cameras.json). Starting at the top left of the full-size image, count `12 × (X + 94)` pixels to the right and `12 × (127 − Y)` pixels down. For example, camera 067 is near (955, 1247). All 58 town cameras fit in this image. The separate studies 145 and 146 have no coordinates here.

[Rebuild the annotated plan](../tools/camera_map.mjs) with Node.js and rsvg-convert. The drawing uses the horizontal projection of `center_ray` for direction. Arrow length has no scale. The overhead view uses clay materials and omits haze, fine grass and overlapping patches of ground.

</details>

## One town, three questions

| Mark | What to follow | What we still need |
|---|---|---|
| **A** | Street → forest gate → bridge → forest steps | Can you match a landmark across the cut? The route behind the manor is a guess. [Compare the transitions](https://github.com/zbrvvk/valadilene-workshop/issues/5). |
| **B** | Street → factory gate → fountain | [The street side conflicts with the PC views](../studies/gate/README.md). The internal path remains under study. |
| **C** | Fountain → raised station forecourt → platform | Where does each flight of steps start and end? A continuous line on the map can hide a change in height. |

### Five ways out of the courtyard

Start at [00:30:31 in Ravenlord’s PC Longplay 382](https://archive.org/details/PC_Longplay_382_Syberia?t=1831). We checked the order of the scenes against the walkthroughs by [MaGtRo](https://www.justadventure.com/walkthrough/syberia-1/) and [Jennifer Miller](https://www.justadventure.com/walkthrough/syberia-walkthrough-2/). Directions below are relative to the courtyard view. The camera changes when Kate leaves it.

| Destination | Nearby views | What we can follow in the game |
|---|---|---|
| Main street | 061, 185, 186, 062 | The gate connects the courtyard and the street. The forest gate is a separate question. |
| Factory | 065, 067, 066, 079 | The path leads to a covered bridge and the entrance on the far bank. |
| Loading area | 064, 063 | The cylinder loading platform has its own approach, separate from the factory entrance. |
| Station | 072, 074, 098 | Take the upper right branch to the steps and forecourt, then through the hall to the platform. |
| Manor | 068, 069, 183, 184, 157 | The lower right branch leads to the manor. Kate goes around the building before entering the hedge maze. |

The game’s camera cuts leave the distances between these scenes uncertain. Compare [the five measured paths](../studies/fountain/README.md) with the sequence above. Views **145** and **146** still occupy separate Blender scenes. We have left them off the map. [Help place these street corners](https://github.com/zbrvvk/valadilene-workshop/issues/1).

## Two places to check without Blender

### The forest gate and the bridge

**Line A misses both bridges and the stairs.** [The question from vespry](https://github.com/zbrvvk/valadilene-workshop/issues/5#issuecomment-8190515594) led us to measure the three objects against the test route. In v84 the 1.2 m corridor misses the stair outline by 4.44 m and the near deck outline by 11.62 m. [Read the measurements and run the test](../studies/forest/CROSSING.md).

[![The route in red clears the three hatched bounds in the model](../studies/forest/crossing.svg)](../studies/forest/CROSSING.md)

| PC recording | What to look for |
|---|---|
| [01:14:31.5](https://archive.org/details/PC_Longplay_382_Syberia?t=4471) | Find the gate up the steps beside the brick building with the curved roof. |
| [01:14:49–01:14:51](https://archive.org/details/PC_Longplay_382_Syberia?t=4489) | The camera changes. Kate is already on the bridge. Look beyond its railing for a second bridge. |
| [01:14:58–01:15:01](https://archive.org/details/PC_Longplay_382_Syberia?t=4498) | Kate crosses from right to left, reaches the steps and appears at the lookout after another cut. |

The recording skips the link between gate and bridge. Can you match the roofline, railings or direction of the stairs across the cut? Share two timestamps and what agrees or conflicts. If the view gives no way to tell, that helps too.

### The manor garden and the maze

Compare the garden at [00:58:37–00:58:47](https://archive.org/details/PC_Longplay_382_Syberia?t=3517) with the maze entrance at [00:58:59](https://archive.org/details/PC_Longplay_382_Syberia?t=3539). Can you find the same wall corner, lamp or end of a hedge in both views? We have yet to find a shared landmark. [Send an observation](https://github.com/zbrvvk/valadilene-workshop/issues/new/choose) with the edition, source and timestamps.

### How to tell a pan from a second angle

In the same 800 × 600 recording, the bakery, lamp, bench and roof all shift about 186 pixels to the right between [00:17:55](https://archive.org/details/PC_Longplay_382_Syberia?t=1075) and [01:14:01](https://archive.org/details/PC_Longplay_382_Syberia?t=4441). Together these frames extend the panorama. They give us no independent depth measurement. Players [reported a different street sequence on Switch](https://www.reddit.com/r/syberia/comments/107p2fs/), so please identify the edition.

## Measurements from later trials

We checked the geometry of the **v85 working copy** and a separate copy with measurement guides in Blender 4.3.2. These figures describe the model. The game gives us no scale for the missing connections.

| Place | What we measured | What remains open |
|---|---|---|
| Forest path near the cemetery | The bounding boxes of two path meshes overlap by **0.365 m** along the X axis. | The actual space to walk through, and whether the gate belongs here at all. |
| Manor garden to maze | About **34 m** separate these areas in the working scene. | The game establishes their order. We still need a shared landmark before moving either area. This is separate from the [13.95 m gap between paving ends on the way to the manor](../studies/fountain/README.md#the-missing-link). |
| Station approach | Where `Allée.021` meets the station steps, the two bounding boxes overlap by **2.115 × 0.548 m** in plan. A stair mesh spans the local rise of roughly **0.77 m**. | To check the turn at the top, compare [072](VIEWS.md#cam-072) with [074](VIEWS.md#cam-074). Overlapping boxes alone cannot show whether someone could walk this route. |

<details>
<summary>Check the 0.365 m calculation</summary>

In world coordinates, the X limits of `Allée.005` were 51.740–54.260 m. Those of `Cimetière • allées | Gres` were 53.895–87.006 m. The common interval runs from 53.895 to 54.260 m. Subtracting gives **0.365 m**.

To compare your own copy, record the version and the minimum and maximum world X coordinates of the vertices of each mesh. Subtract the larger minimum from the smaller maximum. The result describes only the projected bounding boxes. To check the surface itself, inspect the path edges and heights where they meet. No path was widened in this trial.

</details>

## How the map was made

The base geometry was projected along −Z onto a 10 cm grid in model coordinates. The upper surface, slope and material groups inform the colours. Labels are approximate. Trees and roofs can hide the ground. Fog volumes and a distant ridge used as a backdrop were omitted. Up is +Y. The scale bar uses model metres. No game background was used to draw this map.

### Reproduce the forest clearance check

[The test line](../routes/forest.json) starts on the street on the forest side of the bridge and ends at the foot of the steps. It measures about 90.2 m. It tests one possible route in the model. It cannot locate the gate in the original game.

Run this from the trusted workshop checkout with the release asset in the same directory.

```sh
blender -b --factory-startup --disable-autoexec Valadilene-v84.2.blend --python-exit-code 1 -P tools/route.py
```

For each straight segment the script checks a 1.2 m wide box from Z = 0.20 to 2.10 m against camera-visible base mesh triangles in render-enabled collections, excluding atmospheric volumes. On v84, segment 6 runs through two conifers and five mesh objects forming a hedge. A hit calls for inspection. The test does not check ground support, slopes, joints swept during turns, modifiers or gameplay. A clear line is only one part of a walking route.

[See how the trial detour clears the hedge](../studies/forest/README.md). The trial detour is separate from the download.
