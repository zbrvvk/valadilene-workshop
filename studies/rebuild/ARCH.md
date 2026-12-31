# How high is the street bridge?

[Street map](../../docs/TOWN.md) · [Rebuild CII](README.md#build-from-v842) · [Try CIII](#try-ciii)

From the church side, the street behind the bridge should be visible between the lamps. From the hotel side, the road should continue into the trees. In CII the bridge reaches so high that the crest hides much of the road on both sides.

[![CII and CIII side by side. The first row looks back to the hotel. The second looks towards the church.](arch-study.webp)](arch-study.webp)

The upper pair shows [102 at 1:26:49](https://archive.org/details/PC_Longplay_382_Syberia?t=5209). The lower pair shows [173 at 1:26:45](https://archive.org/details/PC_Longplay_382_Syberia?t=5205). All four images are Blender crops from the workshop model, rendered at the same sample count. The timestamps link to the PC recording.

## What changed

The two pairs of lamps stand where the bridge meets the banks. Keep those ends fixed and take 48 cm off the rise in the middle. The change follows a parabola over the 13.56 m span. The centre of the road now stands 88 cm above the ends. The paving, railings, stonework and plants on the span follow the road. The mill wheel, water, gate, hotel and all numbered cameras stayed put.

The [stone check](bridge_stone.py) found two inward triangles on each of 2,901 closed blocks. We turned those faces out and gave the stones flat faces. This removes the waves of light and shade along the coping. The loose triangles of leaves and the curved ironwork keep their shading.

## Reading the rails

On each 800 × 600 PC image, mark where the top edge of a rail crosses a set of vertical lines. At those same columns, [project the edges](bridge_grade.py) of the corresponding iron rail in each model. The table gives the mean absolute vertical difference in pixels. The samples were picked by eye. The projection measures the mesh even if another object hides it.

| PC view | Trace | Columns | CII | CIII |
|---|---|---:|---:|---:|
| 102 | Near rail | 9 | 86.1 | 57.2 |
| 102 | Far rail | 8 | 62.2 | 34.6 |
| 173 | Mill side | 7 | 44.7 | 31.5 |

These are fitting points. The residual is still large, particularly near the foreground lamp in 102. The bases of the two near lamps in 173 also appear closer together than in the PC view. The deck width and the camera pose both affect that apparent separation.

**A third view limits the change.** From the bridge itself, [the opening at 1:49](https://archive.org/details/PC_Longplay_382_Syberia?t=109) shows the foreground rail, wheel and covered bridge together. We lowered and re-aimed the inspection camera **Street · Two crossings** to follow the deck, including a small change in focal length. The [largest discrepancy](crossings.py) across five rail samples and two lamp rims grew from 8.4 to 14.8 px. The wheel still touches water and 149 of 270 sampled sightlines reach the canal. This is why CIII remains a trial.

## Try CIII

Start with an unmodified [CII build](README.md#build-from-v842) open on scene 01. Use Blender 4.3.2 in a fresh process and a new destination. From the repository root run

```sh
blender -b --disable-autoexec CII.blend --python-exit-code 1 -P studies/rebuild/bridge_trial.py -- CIII.blend
blender -b --disable-autoexec CIII.blend --python-exit-code 1 -P studies/rebuild/check_bank.py -P studies/rebuild/check_layout.py -P studies/rebuild/check_walk.py -P studies/rebuild/check_plan.py -P studies/rebuild/check_street.py
```

The workshop copy passed the checks after reopening, including 54,036 floor and headroom samples between the hotel and the bend, and 17 checks of 14 map markers. The v84.2 release is unchanged. The public rebuild has small differences from the workshop copy. The CIII measurements here come from the workshop copy.

AI-assisted modelling, comparison and documentation. See [rights and credits](../../RIGHTS.md).

## CIV · Upstream bank

[![Hotel bank and water under the street bridge in CIV, view 102](river-102.webp)](river-102.webp)

[![The approach to the bridge from the hotel, with the mill on the right in CIV, view 173](river-173.webp)](river-173.webp)

Both views use the saved 4:3 cameras. Compare the crest, the spacing of the lamps and the extent of the striped wall. The public gallery shows only Blender renders.

In 102 a few dark tufts appeared to float over the canal. Rays from the camera hit grass at about 0.7 m above the model datum, while the water below the bridge lies around −3.4 m. The upstream rock had moved by (+7.8, −5) m during the earlier street assembly. The smallest pieces of ground cover shared their material meshes with details from other parts of town and stayed behind.

The [bank repair](bank_cover.py) follows that same displacement. In the workshop copy, 604 of 1,246 small stone and grass groups then touched the upstream rock. Moving each remaining group rigidly to the surface brought all 1,246 into contact. Half the additional adjustments were 1 cm or less. Five percent exceeded about 6 cm. The test checks contact with the rock mesh and protects all vertices outside the selected ranges. It does not establish the original planting pattern.

The release keeps part of the rock surface in the original stone mesh. The workshop copy has a separate cap object. The [contact test](bank_cover.py) handles both layouts.

| Bank check | Workshop | Public rebuild |
|---|---:|---:|
| In contact before moving | 0 | 0 |
| After the common shift | 604 | 506 |
| After fitting individual groups | 1,246 | 1,246 |
| Median additional movement | 1.0 cm | 1.8 cm |
| Largest additional movement | 33.4 cm | 16.5 cm |

[Build CIV directly](../../docs/BUILD.md#current-town--civ) or start with CIII from the preceding section and choose a new output file.

```sh
blender -b --disable-autoexec CIII.blend --python-exit-code 1 -P studies/rebuild/cover_trial.py -- CIV.blend
blender -b --disable-autoexec CIV.blend --python-exit-code 1 -P studies/rebuild/check_bank.py -P studies/rebuild/check_layout.py -P studies/rebuild/check_walk.py -P studies/rebuild/check_plan.py -P studies/rebuild/check_street.py
```

[Seven routes through the town](WALKS.md) use the same street, garden and station coordinates.
