# Over the bridge to the church

[Seven walks](WALKS.md) · [The street bridge](ARCH.md) · [Build CVI](../../docs/BUILD.md#church-climb--cvi)

[![The paired lamps, stone edges and bell tower on the way up from the bridge. Blender study in scene 04.](ascent.webp)](ascent.webp)

The road curves around the rock on the left. From the first pair of lights, the crest hides the church gate. The tower stays in view. This is the layout in our model. The cuts in [the PC recording](https://archive.org/details/PC_Longplay_382_Syberia?t=5205) leave the length of the approach and the drop beyond the hill uncertain.

## Follow the route in Blender

| Scene | Camera | Look for |
|---|---|---|
| 01 | [173](https://archive.org/details/PC_Longplay_382_Syberia?t=5205) | From the hotel towards the mill and the open bridge |
| 01 | [102](https://archive.org/details/PC_Longplay_382_Syberia?t=5209) | The return view across the same two pairs of bridge lamps |
| 08 | Street · Between the bridge and the climb | Where the road leaves the river |
| 08 | Street · Back to the street bridge | The cut through the rocks, looking downhill |
| 04 | [179](https://archive.org/details/PC_Longplay_382_Syberia?t=5227) | The original workshop camera for the climb |
| 08 | Street · Church gate from the crest | The bend below the high point |
| 01 | [060](https://archive.org/details/PC_Longplay_382_Syberia?t=5245) and [075](https://archive.org/details/PC_Longplay_382_Syberia?t=5249) | The church gate and the steps inside |

[![Looking back to the street bridge, then ahead to the church gate from the top. Blender views from scene 08.](hill-views.webp)](hill-views.webp)

Scene 04 opens on **179 study · Church climb**, a lower viewpoint with a 64.8 mm lens. The 51.13 mm camera used for the measurements is still in the same scene. In scene 08, try **Street · Hotel corner** for the [view around the projecting wing](#the-lamp-behind-the-hotel).

## Measuring the bend

[![The same camera and framing before and after the kerb work. CIV on the left and CVI on the right.](kerb-pair.webp)](kerb-pair.webp)

On the climb, the stones were too narrow and the ends of adjoining blocks missed one another by as much as 18.6 cm across the road. We aligned their ends, retained the narrow joints and widened the stones towards the banks. The extra width tapers to zero before both ends of the climb. The first lamp pair moved outwards with the stones. The road mesh kept its original position.

We estimated the horizontal span of each kerb on five rows of the 800 × 600 reference. The [check](climb_study.py) projects the two upper edges of each course through the original 179 camera. It does not use the lower camera or subtract grass and lamp occlusion.

| Kerb | Approximate spans at rows 350, 375, 400, 425 and 450, in pixels | CIV | CV and CVI |
|---|---|---|---|
| Left | 47, 49, 55, 60, 66 | 19, 21, 23, 26, 29 | 42, 45, 48, 52, 56 |
| Right | 61, 62, 68, 72, 73 | 21, 22, 23, 24, 26 | 42, 45, 49, 53, 57 |

Mean absolute error fell from 38.0 to 12.4 px on these ten fitting points. Grass makes the outer right edge particularly uncertain. The right side still looks narrow, the near right lamp sits too far inside the frame and the body of the church shows above the road. Changing the tower would also affect [the roof view](https://archive.org/details/PC_Longplay_382_Syberia?t=5559).

**Where is the middle of the road?** At row 400 the two inner edges appear near columns 470 and 710 in the recording. The fixed camera gives roughly 435 and 643. The centre of the road is still about 50 px too far left here, even with wider kerbs. The lower study camera gives 453 and 689. A single section cannot tell us how much of that difference comes from the road and how much comes from the camera.

## The lamp behind the hotel

[![Left, the fixed 173 camera. Right, a test from the pavement. Look for the second left lamp between the birch and the near standard.](hotel-corner.webp)](hotel-corner.webp)

The brick return on the hotel blocks the far left lamp in 173. The view from the corner uncovers part of the lamp behind the birch. Further out, the left edge of the hotel almost disappears. In both renders the tree, hotel, bridge and mill occupy exactly the same positions.

| Camera | Rays reaching the glass first | Mean vertical error on the mill-side rail | Projected mill roof boss (x, y) |
|---|---:|---:|---:|
| 173 | 0 / 126 | 31.48 px | 733, 150 |
| Street · Hotel corner | 20 / 131 | 19.39 px | 718, 170 |
| Pavement trial | 82 / 144 | 16.75 px | 682, 205 |

The [test](corner_view.py) isolates the four panes of the far lamp and finds the pixel centres that would hit glass with everything else removed. It then traces those rays through scene 01. The count includes mesh occlusion by iron and foliage, ignores mist boundaries and does not simulate transparency. All three tests use an 800 × 600 grid. The images above are Cycles renders with the same sample limit.

We used the [seven rail readings](ARCH.md#reading-the-rails) to help choose these viewpoints. The supposed [roof boss](README.md#cii--the-mill-wing) is near (608, 105) in the recording. The pavement trial reduces the horizontal miss, but more than doubles the vertical one. Moving the camera alone has yet to reconcile the mill, the hotel and both lamp pairs. The saved cameras remain unchanged.

To try the last view, run this from the repository root with CVI open on scene 01. Omit the arguments starting at `-o` to skip the still render. The script leaves the trial camera active in memory only.

```sh
blender -b --disable-autoexec Valadilene-CVI.blend --python-exit-code 1 -P studies/rebuild/corner_view.py -o //pavement- -F PNG -f 1
```

## What the geometry checks cover

* **At the kerbs.** We checked 344 transverse offsets, 870 bearings on the road and 592 on the adjoining banks. The four lamp feet passed 196 contact tests. We moved 810 individual grass blades out of the stonework and seated them on the slope.
* **Along the road.** The [clearance check](check_climb.py) follows a 48 cm strip from the far end of the bridge to the front steps. It casts 9,610 downward rays and 28,800 short rays along the route at three heights. The largest sampled changes in level are 8.5 cm on the approach and 18.0 cm on the stairs. These samples do not cover the full volume between rays.
* **From the other side.** Two new views in scene 08 exposed patches of flat colour on the cut and the small bank beside the bench. [CVI](flanks.py) carries the local stone and moss finishes over these surfaces and matches the glass of the adjoining lamp to the gate pair. The vertices and faces are checked against CV.

### Do the scenes agree?

The [scene comparison](cross_scene.py) casts a 16 × 12 grid of rays from each of 173, 102, 179, 060, 075 and the lower study camera, with a 55 m limit. It compares the nearest mesh and distance in scenes 01, 04 and 08. It also checks that all three scenes share the road, stones, lamp parts and castings.

In each build separately, all 2,304 comparisons against scene 01 agreed within 0.1 mm, including matching misses. Distant scenery and material transparency are outside the test. The builds do differ. In 179, 144 of the 192 rays hit a surface within range in the workshop copy, compared with 145 in the public rebuild.

```sh
blender -b --disable-autoexec Valadilene-CVI.blend --python-exit-code 1 -P studies/rebuild/cross_scene.py
```

We compared the 60 numbered camera objects in CIV and CVI after saving. Their local poses, lens settings, shifts, sensor dimensions and clipping distances matched exactly.

In 060 the tower fills more of the opening above the gate than in the recording. In 075 the stairs dominate the foreground and very little of the cemetery is visible at the left. These two views still need work.

The position of the church beyond the hill, the appearance of the hidden bend, the [iron details](hill_iron.py) and the weathering are interpretations. The forest crossing in [issue 5](https://github.com/zbrvvk/valadilene-workshop/issues/5) remains separate. The route here does not establish the location of 101.

All images on this page are renders of the workshop model. AI-assisted modelling, checks and documentation. [Rights and credits](../../RIGHTS.md).
