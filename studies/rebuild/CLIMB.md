# Over the bridge to the church

[Seven walks](WALKS.md) · [The street bridge](ARCH.md) · [Build CVI](../../docs/BUILD.md#church-climb--cvi)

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

Scene 04 opens on **179 study · Church climb**, a lower viewpoint with a 64.8 mm lens. The 51.13 mm camera used for the measurements is still in the same scene. In scene 08, try **Street · Hotel corner** to see around the projecting wing. The wing covers part of the left rail in 173. Moving the viewpoint also changes where the mill roof lands. We kept the numbered cameras, mill and bridge fixed.

## Measuring the bend

On the climb, the stones were too narrow and the ends of adjoining blocks missed one another by as much as 18.6 cm across the road. We aligned their ends, retained the narrow joints and widened the stones towards the banks. The extra width tapers to zero before both ends of the climb. The first lamp pair moved outwards with the stones. The road mesh kept its original position.

We estimated the horizontal span of each kerb on five rows of the 800 × 600 reference. The [check](climb_study.py) projects the two upper edges of each course through the original 179 camera. It does not use the lower camera or subtract grass and lamp occlusion.

| Kerb | Approximate spans at rows 350, 375, 400, 425 and 450, in pixels | CIV | CV and CVI |
|---|---|---|---|
| Left | 47, 49, 55, 60, 66 | 19, 21, 23, 26, 29 | 42, 45, 48, 52, 56 |
| Right | 61, 62, 68, 72, 73 | 21, 22, 23, 24, 26 | 42, 45, 49, 53, 57 |

Mean absolute error fell from 38.0 to 12.4 px on these ten fitting points. Grass makes the outer right edge particularly uncertain. The right side still looks narrow, the near right lamp sits too far inside the frame and the body of the church shows above the road. Changing the tower would also affect [the roof view](https://archive.org/details/PC_Longplay_382_Syberia?t=5559).

## What the geometry checks cover

* **At the kerbs.** We checked 344 transverse offsets, 870 bearings on the road and 592 on the adjoining banks. The four lamp feet passed 196 contact tests. We moved 810 individual grass blades out of the stonework and seated them on the slope.
* **Along the road.** The [clearance check](check_climb.py) follows a 48 cm strip from the far end of the bridge to the front steps. It casts 9,610 downward rays and 28,800 short rays along the route at three heights. The largest sampled changes in level are 8.5 cm on the approach and 18.0 cm on the stairs. These samples do not cover the full volume between rays.
* **From the other side.** The two new views in scene 08 exposed patches of flat colour on the cut and the small bank beside the bench. [CVI](flanks.py) carries the local stone and moss finishes over these surfaces and matches the glass of the adjoining lamp to the gate pair. The vertices and faces are checked against CV.

We compared the 60 numbered camera objects in CIV and CVI after saving. Their local poses, lens settings, shifts, sensor dimensions and clipping distances matched exactly.

The position of the church beyond the hill, the appearance of the hidden bend, the [iron details](hill_iron.py) and the weathering are interpretations. The forest crossing in [issue 5](https://github.com/zbrvvk/valadilene-workshop/issues/5) remains separate. The route here does not establish the location of 101.

AI-assisted modelling, checks and documentation. [Rights and credits](../../RIGHTS.md).
