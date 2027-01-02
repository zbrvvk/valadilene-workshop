# Checking the Blender scene

[Workshop](../README.md) · [Camera index](VIEWS.md) · [Gallery](GALLERY.md) · [Render a still](ANGLES.md)

## Canal and church climb · CXXVIII

[Source](../studies/rebuild/scree.py) · [View](../studies/rebuild/canal-return.webp)

In scene 01 look back from **102**. In CXXVII all 825 test rays from that camera struck the east bank first. After cutting back the spur, all 825 clear it for the first seven metres. Separate geometric tests hit the bridge deck 192 times and the river surface 395 times. A line can intersect both. All six rock masses still meet the terrain. The summit is unchanged.

In scene 04 select the numbered **179** for the original view. The near slope now has 32 connected or grounded outcrops and 24,511 grass blades with tested roots. The wide church body is still conspicuous behind the tower. The rock shapes are estimates.

Use Blender 4.3.2 and a fresh output path. Choose one command. For the incremental build start in scene 01.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXXVIII.blend --variant CXXVIII
# Alternatively
blender -b --disable-autoexec Valadilene-CXXVII.blend --python-exit-code 1 -P studies/rebuild/scree.py -- Valadilene-CXXVIII.blend
```

## Hotel bend · CXXVII

[Source](../studies/rebuild/hotel_bend.py) · [View](../studies/rebuild/hotel-bend.webp)

Compare **Street · Approach to the bridge** in scene 08. From the previous kink to the hotel the carriageway now tapers from 8.72 to 8.54 m. Sandstone courses rise into the bend and break through the wet surface at different depths. The [cross-sections](../studies/rebuild/STREET.md#hotel-bend-in-cxxvii) explain the assumptions.

Checks cover 33,966 road samples and 18,361 points at the hotel edge. All 109 camera transforms were preserved. The reverse view 102 renders nearly black in this build. Camera positions alone do not establish visibility.

Use Blender 4.3.2 and a fresh output path. Choose one command. For the incremental build start in scene 01.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXXVII.blend --variant CXXVII
# Alternatively
blender -b --disable-autoexec Valadilene-CXXVI.blend --python-exit-code 1 -P studies/rebuild/hotel_bend.py -- Valadilene-CXXVII.blend
```

## North frontage · CXXVI

[Source](../studies/rebuild/roof_profile.py) · [Front elevation](../studies/rebuild/north-frontage.webp)

Open **Street · Bakery from opposite pavement** in 08 to see the depth of the eaves. Compare **Street · Across from the bakery** for the elevation. The arches follow the actual copper roof sections. The bakery stack flares into the main roof, and the tall flue farther up the street meets the adjoining pitch. The new depths and the shape of the return wall are inferred. In Blender the 17 new solids are closed, have consistent edge winding and connect to their houses through intersecting surfaces. All 109 camera poses were retained.

The separate [two-view check](../studies/rebuild/mill_rays.py) also accepts the canal camera from CXXIV. A single point cannot resolve the placement or orientation of the mill. The [street study](../studies/rebuild/STREET.md#the-distant-mill) records the limitations.

Choose one route. Use Blender 4.3.2 and a new destination. The second command starts from scene 01.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXXVI.blend --variant CXXVI
# Alternatively
blender -b --disable-autoexec Valadilene-CXXV.blend --python-exit-code 1 -P studies/rebuild/roof_profile.py -- Valadilene-CXXVI.blend
```

## Across the canal · CXXV

[Source](../studies/rebuild/far_bank.py) · [Comparison](../studies/rebuild/far-bank.webp)

Compare **Street · Road to the canal** in scene 08 with the same camera in CXXIV. Six interlocking rock forms rise to 7.34 m. The tallest trunk on the main slope ends at 14.39 m instead of 20.27 m. Six more trees break up the gap towards the mill. These are working heights in model units. Every rock intersects the old terrain. The two existing east bend groups keep their heights and bark checks.

The three distant mountain meshes were still present but their entire colour was replaced by mist beyond 136 m. In scenes 01 and 08, each range now retains some contrast. Keep compositing enabled to see this. Scene 04 still uses its own church horizon. The upgrade passed the reopened geometry checks with all 109 existing cameras. The mill wing remains too small from here. Its position is constrained by 067, where the front arch already sits close to the measured outline.

Choose one route. Use Blender 4.3.2 and a new destination. The second command starts from scene 01.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXXV.blend --variant CXXV
# Alternatively
blender -b --disable-autoexec Valadilene-CXXIV.blend --python-exit-code 1 -P studies/rebuild/far_bank.py -- Valadilene-CXXV.blend
```

## Grand-Rue · CXXIV

[Street sections and sight lines](../studies/rebuild/STREET.md). CXXIV starts directly from CXXI. The intermediate labels refer to separate workshop experiments. Choose one route in Blender 4.3.2, using a fresh destination. For the second command start in scene 01.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXXIV.blend --variant CXXIV
# Alternatively
blender -b --disable-autoexec Valadilene-CXXI.blend --python-exit-code 1 -P studies/rebuild/street_scale.py -- Valadilene-CXXIV.blend
```

The saved upgrade retained all 107 older views and passed the checks below in Blender 4.3.2. Compare the [109 camera rows](../studies/rebuild/street-cameras.csv) with your results.

Recheck the live road, bank and pavements after reopening.

```sh
blender -b --disable-autoexec Valadilene-CXXIV.blend --python-exit-code 1 -P studies/rebuild/check_bank.py -P studies/rebuild/check_layout.py -P studies/rebuild/check_walk.py -P studies/rebuild/check_plan.py -P studies/rebuild/check_street.py
python3 studies/rebuild/street_sections.py
```

## Workshop stair · CXXI

[Inspect both turns](../studies/rebuild/WORKSHOP.md). Choose one route in Blender 4.3.2. For the incremental route start in scene 01 with a trusted CXX file. Give each run a new output path.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXXI.blend --variant CXXI
# Alternatively
blender -b --disable-autoexec Valadilene-CXX.blend --python-exit-code 1 -P studies/rebuild/landing_rail.py -- Valadilene-CXXI.blend
```

The incremental file passed the bank, layout, walk, plan and street checks after reopening. All 103 camera rows from CXX were preserved. Four close views bring the total to 107.

## Platform edge · CXX

[Inspect the gap at the wheel-side entrance](../studies/rail/README.md#the-gap-at-the-platform-in-cxx). Use Blender 4.3.2 with a fresh destination. Choose the first command for the v84.2 release or the second for an existing trusted CXIX file saved in scene 01.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXX.blend --variant CXX
# Alternatively
blender -b --disable-autoexec Valadilene-CXIX.blend --python-exit-code 1 -P studies/rebuild/platform_edge.py -- Valadilene-CXX.blend
```

Both routes passed the bank, layout, walk, plan and street checks after reopening. Rebuilding directly from v84.2 and upgrading the working file produced the same [103 camera rows](../studies/rebuild/platform-cameras.csv), byte for byte. All 100 earlier placements were retained. The three extra views inspect the platform. The changed locomotive and platform meshes also matched between builds.

The wider town differs. The clean file has 7,721 objects and the working copy has 7,729. Among names present in both files, the probe recorded 394 different mesh signatures, 34 material differences, seven modifier differences and two light differences. Use the same starting file when comparing renders.

To check the camera rows in your own build, use a fresh path for the probe output.

```sh
blender -b --disable-autoexec Valadilene-CXX.blend --python-exit-code 1 -P studies/rebuild/portico_rays.py -P studies/rebuild/probe.py -- cxx-probe.json
python3 studies/rebuild/cameras.py cxx-probe.json > cxx-views.csv
cmp studies/rebuild/platform-cameras.csv cxx-views.csv
```

From 065, 066 and 067 the two files agreed on 9, 21 and 6 direct lines of sight respectively out of 24 probes per camera.

## Locomotive steps · CXIX

[Find both stairs in 187](../studies/rail/README.md#rear-flight-in-cxix). Use the first command for a fresh rebuild from the release, or the second for a trusted CXVIII saved in scene 01. Each requires a new output path.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXIX.blend --variant CXIX
# Alternatively
blender -b --disable-autoexec Valadilene-CXVIII.blend --python-exit-code 1 -P studies/rebuild/footboard.py -- Valadilene-CXIX.blend
```

To repeat the incremental layout checks after reopening the file, run

```sh
blender -b --disable-autoexec Valadilene-CXIX.blend --python-exit-code 1 -P studies/rebuild/check_layout.py
```

The incremental file passed the bank, layout, walk, plan and street checks in Blender 4.3.2. It has 100 indexed views, including two new inspections in scene 08. The full run through CXX also exercises this stage.

## Factory threshold · CXVIII

[Inspect the doorway](../studies/canopy/README.md#the-door-in-cxviii) in 066 and scene 08. Start from the v84.2 release or use the second command on a trusted CXVII copy saved in scene 01. Choose a fresh output name.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXVIII.blend --variant CXVIII
# Alternatively
blender -b --disable-autoexec Valadilene-CXVII.blend --python-exit-code 1 -P studies/rebuild/threshold.py -- Valadilene-CXVIII.blend
```

The reopened layout check covers the keystone, all 72 slabs and the original material of every sampled quay face sharing the same meshes as the door hardware.

## Factory entrance · CXVII

[Inspect the posts](../studies/canopy/README.md#eight-posts-in-cxvii) in views 065–067. Start with the v84.2 release and a new output path.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXVII.blend --variant CXVII
blender -b --disable-autoexec Valadilene-CXVII.blend --python-exit-code 1 -P studies/rebuild/portico_rays.py
```

For an incremental build from CXVI use [portico.py](../studies/rebuild/portico.py) with the same Blender arguments as hood.py below and a fresh destination.

## Mill hood · CXVI

The [hood above the rose window](../studies/rebuild/ESTATE.md#above-the-rose-window) is a separate piece fitted to the existing cast iron. Rebuild from the v84.2 release with Blender 4.3.2 and a fresh destination

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXVI.blend --variant CXVI
```

Or upgrade a trusted CXV file saved in scene 01

```sh
blender -b --disable-autoexec Valadilene-CXV.blend --python-exit-code 1 -P studies/rebuild/hood.py -- Valadilene-CXVI.blend
```

The reopened incremental build passed the bank, layout, walk, plan and street checks. In scene 08 select **Street · Rose window hood**. The numbered cameras stay in place. We ran the complete CXVI builder from the published v84.2 file with Blender 4.3.2 on 1 January 2027. The builder corrected the 12.583 mm wheel gap and all five checks passed after reopening. The [96 camera rows](../studies/rebuild/hood-cameras.csv) match the working copy byte for byte. The release build contains 7,713 objects and the working copy 7,721. There are differences in geometry, reserve objects, materials and lighting. Use the release build when comparing two independent runs.

## Dormer copper · CXV

Use Blender 4.3.2 with a fresh output path. To start from the v84.2 release, run

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXV.blend --variant CXV
```

If you already have a trusted CXIV saved in scene 01, use the shorter route

```sh
blender -b --disable-autoexec Valadilene-CXIV.blend --python-exit-code 1 -P studies/rebuild/copper.py -- Valadilene-CXV.blend
```

Open scene 08 and look through **168**, **Street · Wrought iron** and **Street · Open shutters**. See [the two finishes side by side](../studies/rebuild/ESTATE.md#the-iron-curls). The reopened incremental build passed the bank, layout, walk, plan and street checks. The [camera table](../studies/rebuild/copper-cameras.csv) has 95 entries including the 93 from CXIV.

We also built v84.2 through CXIII and applied the CXIV and CXV scripts in sequence. The first run caught a 12.583 mm air gap at all four wheels on the release route. The revised CXIV stage lowers the nine cart and pipe meshes together when it measures that offset. A cart already on the grass stays put. After this repair the reopened CXV build passed the same five checks and its 95 camera rows matched the working copy.

## Dormer ladder · CXIV

Build the full town or upgrade an existing CXIII saved in scene 01. Use Blender 4.3.2 and a new output path.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXIV.blend --variant CXIV
```

For the incremental route use this command instead.

```sh
blender -b --disable-autoexec Valadilene-CXIII.blend --python-exit-code 1 -P studies/rebuild/dormer.py -- Valadilene-CXIV.blend
```

We reopened the incremental build and ran the bank, layout, walk, plan and street checks. [93 camera rows](../studies/rebuild/dormer-cameras.csv) include the previous 91 and two new inspection views. To [compare the two ladder states](../studies/rebuild/ESTATE.md#the-ladder-at-the-dormer), look through camera 168 in scenes 01 and 08.

## Mill approach · CXIII

Use the original v84.2 download with the builder, or start with a trusted CXII file saved in scene 01. Choose **one** command and a fresh destination.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXIII.blend --variant CXIII
```

```sh
blender -b --disable-autoexec Valadilene-CXII.blend --python-exit-code 1 -P studies/rebuild/mill_perspective.py -- Valadilene-CXIII.blend
```

Open scene 08 and select **Street · Between the lamps**. The [camera table](../studies/rebuild/mill-cameras.csv) retains the previous 90 views and adds this one. In scene 01, 065 and 067 keep their original cameras. The saved upgrade passed the bank, layout, walk, plan and street checks after reopening in Blender 4.3.2. The layout check also casts rays to each lamp at 0.28, 1.20 and 1.95 m.

## Continue from CIX

If you already have the rebuilt rear garden, you can keep that file and add the station and gate in two stages. Use Blender 4.3.2 from the root of the same checkout. Start with a trusted CIX saved in scene 01. Keep both output names free and stop if a command fails.

```sh
blender -b --disable-autoexec Valadilene-CIX.blend --python-exit-code 1 -P studies/rebuild/station_name.py -- Valadilene-CX.blend
blender -b --disable-autoexec Valadilene-CX.blend --python-exit-code 1 -P studies/rebuild/check_layout.py -P studies/rebuild/check_walk.py
blender -b --disable-autoexec Valadilene-CX.blend --python-exit-code 1 -P studies/rebuild/bower.py -- Valadilene-CXI.blend
blender -b --disable-autoexec Valadilene-CXI.blend --python-exit-code 1 -P studies/rebuild/check_bank.py -P studies/rebuild/check_layout.py -P studies/rebuild/check_walk.py -P studies/rebuild/check_plan.py -P studies/rebuild/check_street.py
```

Compare 072 and 074 at the station, then 070 and 184 in the garden. Scene 08 contains the four extra cameras listed below. These are model studies. The reference numbers stay with the existing cameras.

| Build | Scene 08 camera | What to inspect |
| --- | --- | --- |
| CX | Street · Maple and station | Foreground path at the lower edge |
| CX | Street · Below the station clock | Lettering and the two rails behind it |
| CXI | Street · Hedge opening | Bars beside the opening and the niche beyond |
| CXI | Street · Inside the hedge | Same posts seen towards the courtyard |

## Factory lamps in 065

[Three projections](../studies/rebuild/ESTATE.md#a-lamp-behind-the-fountain) use the same fixed lamp bases. Run the profile check and compare the drawing with Node 20 or later.

```sh
node studies/rebuild/court-sightlines.mjs
```

The [Blender companion](../studies/rebuild/court_sightlines.py) has been checked against the saved CXII scene. It reproduced the predicted horizontal position of both samples to the nearest pixel in all three views. Use a saved CXI or CXII in scene 01 with Blender 4.3.2. Omit everything after the script name to check the rays without rendering. For stills, choose a new output directory.

```sh
blender -b --disable-autoexec Valadilene-CXI.blend --python-exit-code 1 -P studies/rebuild/court_sightlines.py -- --output factory-lamps --samples 24
```

The script casts rays against the actual stone mesh. It also reports the first scene surface on each ray, counting glass as a hit. The optional PNGs use raw Cycles samples so that builds without OpenImageDenoise can render them. Use `--width 640` for a smaller proof. The script uses the saved 065 camera and a temporary copy for the other two views. The command does not save a Blender file. For the [three published proofs](../studies/rebuild/three-lamps.webp) we used CXII, `--width 640` and `--samples 18`.

## Fountain trial · CXII

We built CXII from a saved CXI and reopened it in Blender 4.3.2. All 82 positions in the CVIII camera table remain, with eight new inspection views in the [CXII table](../studies/rebuild/court-cameras.csv). The saved scene passed the walk, street, layout, bank and plan checks. All 320 waterline tests passed again. We also ran the full builder from v84.2 through CXII. It passed the checks and produced the same 90 camera rows. The two files have different histories. The full build has 7,704 objects and the working copy has 7,712. Some meshes, reserve objects and lights differ, so matching views do not establish identical geometry or lighting. [Compare the sections](../studies/rebuild/ESTATE.md#the-upper-bowl) to see what changed.

Use an unmodified [v84.2 model](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend), Blender 4.3.2 and Python 3.11 or later. Start at the project root with an unused output path.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXII.blend --variant CXII
```

For a saved CXI, use the shorter route below. Check the result after reopening.

```sh
blender -b --disable-autoexec Valadilene-CXI.blend --python-exit-code 1 -P studies/rebuild/basin_profile.py -- Valadilene-CXII.blend
blender -b --disable-autoexec Valadilene-CXII.blend --python-exit-code 1 -P studies/rebuild/check_layout.py -P studies/rebuild/check_walk.py
```

The independent radial calculation and plate check run with Node 20 or later.

```sh
node studies/rebuild/basin-section.mjs
node studies/rebuild/basin-quarter.mjs
```

The second test traces 80 rays through a quarter of each profile. For the [cutaway](../studies/rebuild/basin-quarter.png), pass a new PNG path as the last argument to `basin-quarter.mjs`. It uses a separate CPU renderer with 40 samples per pixel and no dependencies outside Node.

Use scene 01 for 062 and scene 08 for **Street · Bowl in profile** and **Street · Water and bronze**. The additional views are inspection cameras.

## Hedge gate · CXI

Use Blender 4.3.2 and Python 3.11 or later with an original [v84.2 release file](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend). The builder expects an unused destination.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CXI.blend --variant CXI
```

For an existing CX file, run these commands instead.

```sh
blender -b --disable-autoexec Valadilene-CX.blend --python-exit-code 1 -P studies/rebuild/bower.py -- Valadilene-CXI.blend
blender -b --disable-autoexec Valadilene-CXI.blend --python-exit-code 1 -P studies/rebuild/check_layout.py -P studies/rebuild/check_walk.py
```

In scene 01, compare 070 and 184. In scene 08, use **Street · Hedge opening** and **Street · Inside the hedge** to inspect the ironwork from both directions. The additional ivy mesh is linked to the same scenes as the source leaves.

The [gate drawing](../studies/rebuild/gate-fit.svg) shows the front and plan at the same scale. Run `node studies/rebuild/gate-fit.mjs` to compare the SVG with the dimensions in the drawing script. The [paired render](../studies/rebuild/gate-panels.png) shows the same panels in depth. Run `node studies/rebuild/gate-panels.mjs` to trace the six rail ends in both positions in the simplified model. Append a new PNG path to render the pair. The Blender check above uses the saved mesh, including the open leaves.

## Station entrance · CX

Start with the [v84.2 model](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend), Blender 4.3.2 and Python 3.11 or later. As with CIX, run from the repository root with a new output path.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CX.blend --variant CX
```

Alternatively, start directly from CIX and check the saved file.

```sh
blender -b --disable-autoexec Valadilene-CIX.blend --python-exit-code 1 -P studies/rebuild/station_name.py -- Valadilene-CX.blend
blender -b --disable-autoexec Valadilene-CX.blend --python-exit-code 1 -P studies/rebuild/check_layout.py -P studies/rebuild/check_walk.py
```

[The station study](../studies/rebuild/ESTATE.md#framing-the-clock) explains the framing test. The two new views are in scene 08. All 84 cameras listed for CIX are still available.

## Rear garden · CIX

Use Blender 4.3.2, Python 3.11 or later and the original [v84.2 model](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend). From the repository root, choose an unused output name.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CIX.blend --variant CIX
```

The builder now keeps only the current and following stages in its temporary directory. It still checks the source checksum, preserves the original and refuses an existing output. The default without a variant is CII.

To start at a saved CVIII, run both commands below. The second reopens the file and checks the surfaces, walking paths, linked maps and two added views.

```sh
blender -b --disable-autoexec Valadilene-CVIII.blend --python-exit-code 1 -P studies/rebuild/orchard.py -- Valadilene-CIX.blend
blender -b --disable-autoexec Valadilene-CIX.blend --python-exit-code 1 -P studies/rebuild/check_layout.py -P studies/rebuild/check_walk.py
```

Compare [183 and 184](../studies/rebuild/ESTATE.md#the-wall-behind-the-manor) in scene 01. The two new views in scene 08 appear in the [CIX camera table](../studies/rebuild/garden-cameras.csv).

## Estate plan · CVIII

Build with Blender 4.3.2 and Python 3.11 or later. Run from the repository root, starting with an unedited [v84.2 release file](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend). Use an empty destination and allow about 4 GB of free space.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CVIII.blend --variant CVIII
```

If you already have [CVII](#estate-walks--cvii) in scene 01, you can apply the map colours directly. For either method the second command checks the saved town. It includes the new branch to the loading gallery.

```sh
blender -b --disable-autoexec Valadilene-CVII.blend --python-exit-code 1 -P studies/rebuild/estate_finish.py -- Valadilene-CVIII.blend
blender -b --disable-autoexec Valadilene-CVIII.blend --python-exit-code 1 -P studies/rebuild/check_bank.py -P studies/rebuild/check_layout.py -P studies/rebuild/check_walk.py -P studies/rebuild/check_plan.py -P studies/rebuild/check_street.py
```

### Verify a clean rebuild

On 31 December 2026 we ran the full CVIII command from v84.2 and also built CVIII in stages through a saved CVI. [The probe](../studies/rebuild/probe.py) produced identical JSON for 7,689 objects in the two resulting files. The camera export matched all 82 rows of the checked-in table. These checks cover the recorded object data. Blender may serialize two equivalent scenes differently.

To repeat the comparison, run the commands below on each build with different output names. Compare the JSON files and then compare the CSV files with [estate-cameras.csv](../studies/rebuild/estate-cameras.csv).

```sh
blender -b --disable-autoexec Valadilene-CVIII.blend --python-exit-code 1 -P studies/rebuild/probe.py -- town-cviii.json
python3 studies/rebuild/cameras.py town-cviii.json > town-cviii.csv
```

The [gallery test](../studies/rebuild/ESTATE.md#the-wall-behind-the-gallery) checks four views in scene 01. Its grid is sparse, so use the rendered views as well.

### Render the maps

Use a fresh output directory with no existing files of these names. Each Blender command exits without saving the open scene. The [camera table](../studies/rebuild/estate-cameras.csv) is identical for CVII and CVIII.

```sh
blender -b --disable-autoexec Valadilene-CVIII.blend --python-exit-code 1 -P studies/rebuild/town_plate.py -- 05 plan.png
blender -b --disable-autoexec Valadilene-CVIII.blend --python-exit-code 1 -P studies/rebuild/town_plate.py -- tilt aligned.png
blender -b --disable-autoexec Valadilene-CVIII.blend --python-exit-code 1 -P studies/rebuild/town_plate.py -- 06 rooftops.png
python3 studies/rebuild/plan.py plan.png town.svg
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P studies/rebuild/estate_map.py -- Valadilene-CVIII.blend plan.png studies/rebuild/estate-cameras.csv estate.svg
```

Both SVGs include the full PNG. Use a browser that accepts large embedded images. In the tilted view, compare the horizontal positions against the labelled town plan. The script checks all 14 columns twice, at ground level and 15 m higher. Camera 06 instead looks back across the roofs from the street side.

## Estate walks · CVII

Use Blender 4.3.2 and Python 3.11 or later. Download the [v84.2 release file](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend) and allow 4 GB of spare space. Run from the repository root with an unused output path.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CVII.blend --variant CVII
```

The default is still CII. If you already have a checked CVI with scene 01 active, run only the final stage below. It keeps the earlier meshes in the hidden street reserve. The terrace fix applies only to the older mesh with nine collapsed sections.

```sh
blender -b --disable-autoexec Valadilene-CVI.blend --python-exit-code 1 -P studies/rebuild/estate.py -- Valadilene-CVII.blend
```

To verify a saved CVII and reproduce the [camera table](../studies/rebuild/estate-cameras.csv), use fresh paths for the two reports.

```sh
blender -b --disable-autoexec Valadilene-CVII.blend --python-exit-code 1 -P studies/rebuild/check_bank.py -P studies/rebuild/check_layout.py -P studies/rebuild/check_walk.py -P studies/rebuild/check_plan.py -P studies/rebuild/check_street.py -P studies/rebuild/probe.py -- cvii.json
python3 studies/rebuild/cameras.py cvii.json > cvii.csv
```

Read the scene column before rendering. **186** uses the open gate in scene 08. **179** and the lower church study use the skyline in scene 04. The table includes 57 numbered town cameras, 24 street views and the church study. It leaves out 101, 145 and 146, which have no placement in the main town. The full plan uses pixels from the top left of the 2600 × 2880 frame in scene 05. Columns starting with `plan_` refer to the labelled crop. A blank pair falls outside that crop.

## Church climb · CVI

Use the [v84.2 release file](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend), Blender 4.3.2 and Python 3.11 or later. From the repository root, allow about 3 GB of spare disk space and choose an unused destination.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CVI.blend --variant CVI
```

This runs the CIV steps below, then fits [the climb](../studies/rebuild/CLIMB.md) and checks the saved town. Use `--variant CV` to stop before the roadside finish. The command without a variant still builds CII. If you already have a checked CIV, start with scene 01 active and use a fresh output file.

```sh
blender -b --disable-autoexec Valadilene-CIV.blend --python-exit-code 1 -P studies/rebuild/climb_trial.py -- Valadilene-CV.blend
blender -b --disable-autoexec Valadilene-CV.blend --python-exit-code 1 -P studies/rebuild/flanks.py -- Valadilene-CVI.blend
blender -b --disable-autoexec Valadilene-CVI.blend --python-exit-code 1 -P studies/rebuild/check_bank.py -P studies/rebuild/check_layout.py -P studies/rebuild/check_walk.py -P studies/rebuild/check_plan.py -P studies/rebuild/check_street.py
```

Open scene 04 for the church road. It starts on the lower study camera. Select **179** in that scene for the original framing. Switch to scene 08 to [look back towards the bridge and ahead to the gate](../studies/rebuild/CLIMB.md#follow-the-route-in-blender).

<a id="current-town--civ"></a>

## Street bridge and bank · CIV

Use Blender 4.3.2 and Python 3.11 or later. Download [Valadilene-v84.2.blend](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend) to the repository root. Choose a fresh destination and allow about 2 GB of additional space.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CIV.blend --variant CIV
```

The [builder](../studies/rebuild/build.py) verifies the release, checks the CII street, applies the [lower arch and bank repairs](../studies/rebuild/ARCH.md), then reopens the result for the route, street and plan checks. The destination is created only after the checks pass. Use `--variant CIII` to stop at the lower arch. Omitting the option preserves the original CII build.

In scene 01 select 102 for the hotel bank and 173 for the reverse angle. Switch to 08 to inspect the open factory gate and **Street · Two crossings**. [Follow the paths from the hotel](../studies/rebuild/WALKS.md).

<a id="current-town--cii"></a>

## Earlier street · CII

[Build CII](../studies/rebuild/README.md#build-from-v842) with Python 3.11 or newer and Blender 4.3.2. The download below is the starting file. It still has the old Grand-Rue. From a checkout with the original v84.2 file in its root, choose a fresh output name.

```sh
python3 studies/rebuild/build.py Valadilene-v84.2.blend Valadilene-CII.blend
```

The builder reopens the new file in Blender and checks its geometry before saving the final copy. [See the current town plan](../studies/rebuild/overview.webp).

| Scene | What to inspect |
|---|---|
| 01 | Covered bridge 067, closed factory gate 061 and the street approach 173 |
| 02 and 03 | Separate street studies 145 and 146 |
| 04 | Approach to the church in 179, with its own skyline |
| 05 and 06 | The town from above and across the roofs |
| 07 | The second arch in 101, still unplaced |
| 08 | The open gate, fountain, two bridges and sacristy from ground level |

The [window comparison](../studies/rebuild/wing.webp) shows an unresolved sightline from Grand-Rue. The original camera positions and counts below describe the release used as input.

### Optional CIII bridge trial

[Apply the lower arch to a copy of CII](../studies/rebuild/ARCH.md#try-ciii) and reopen it for the street and river checks.

[CIV](../studies/rebuild/ARCH.md#civ--upstream-bank) continues from CIII and moves the detached vegetation and small stones with the upstream bank.

## v84.2 · The town from above

The download opens in **01** at the covered bridge. In the top right scene selector, choose **05 · Town plan** or **06 · Factory and station**. Both [inspection scenes](../tools/city_views.py) link to visible objects in the same town. They omit fog volumes and selected grass and ground meshes so that the routes are visible. We set Workbench display colours on shared objects and used flat face shading on 19 rectangular ground slabs to remove false ridges. The overview scenes link 4,977 objects each. A change to a shared building in one scene is visible in the others.

[Check camera positions on the plan](TOWN.md#where-the-cameras-stand). We verified the projection of all 58 town camera origins. Scene 05 spans 208 × 182 m and uses 12 pixels per metre. The two street studies have independent origins. All 60 numbered camera settings match v84.1.

### Changes you can inspect

- [Two windows and a door](../studies/street/README.md#why-a-second-angle-matters). In scene 03, the straight surrounds left a gap against the curved wall. We fitted 1,606 vertices to the surface along the camera rays. The side view shows the change. The original framing is preserved.
- [Street corners](../tools/streets.py). In 145 the kerb reused several materials, including dark metal. We reassigned the alternating blocks to the kerb material. In both streets we adjusted the road, puddles, window glass and lighting. The tall window in 146 and the pair above the door use a muted rose fabric effect.
- [Station walk](../tools/paving.py). Two path surfaces were single sheets facing down, 5.75 and 6.85 cm above the terrain datum. We closed their exposed edges down to the underside of the neighbouring paths at −0.10 m and oriented the face normals outwards. All 24 original vertices, the route and the stair heights stayed put. This depth is a modelling choice.
- [Canal and station surfaces](../tools/canal.py). Check the water, masonry and railings in 101 and the grass and kerbs in 072. The rocks are still angular. The connection to the gate is still uncertain.

### Check the file

[Valadilene-v84.2.blend](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend) · 437,086,262 bytes · [File checksum](../v84.2.sha256)

The [geometry check](../tools/geometry_digest.py) covers object transforms, camera settings, visibility flags, material slots, mesh coordinates, edges, face loops and face material indices. Excluding the two new cameras and the three edited meshes, the digest matches v84.1. It does not cover shaders, face shading or object display colours. The full geometry digest after reopening is `bd1df4941e9441afc3feccd32a8a1069ac07eb896c0b122f034417f5053a8627`.

<details>
<summary>Rebuild v84.2 and verify the cameras</summary>

Use a trusted checkout, Blender 4.3.2 and the [v84.1 asset](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84.1). Run these commands from the repository root with the v84.1 file there. Keep the output names free. For the published file alone, run `sha256sum -c v84.2.sha256`. Your own Blender save can have a different file checksum.

```sh
sha256sum -c v84.1.sha256
blender -b --factory-startup --disable-autoexec Valadilene-v84.1.blend --python-exit-code 1 -P tools/rebuild_street.py -- build
blender -b --factory-startup --disable-autoexec Valadilene-v84.2.blend --python-exit-code 1 -P tools/rebuild_street.py -- check
blender -b --factory-startup --disable-autoexec Valadilene-v84.2.blend --python-exit-code 1 -P tools/measure_cameras.py
```

</details>

## v84.1 · The ridge behind the bell tower

A ridge built for [179](VIEWS.md#cam-179) cut across the camera at the dam and the water’s edge. In v84 we traced a 25 × 19 grid of rays through each town camera in Blender 4.3.2. The table counts rays that met the ridge first. Each view has 475 samples. These are sample counts, not a measure of likeness to the original game.

| View | Place | v84 | v84.1, scene 01 |
|---|---|---:|---:|
| [090](VIEWS.md#cam-090) | Boat | 404 | 0 |
| [109](VIEWS.md#cam-109) | Dam | 475 | 0 |
| [110](VIEWS.md#cam-110) | Climb to the dam | 261 | 0 |
| [149](VIEWS.md#cam-149) | Far bank | 475 | 0 |

**Use scene 04 for camera 179.** It shares all town objects with scene 01. Only 04 includes the ridge in its view layer. The town still has 5,293 objects and 58 cameras. Two more cameras belong to the separate street studies. Camera 067 opens in Solid mode. The default town render is 1440 × 1080 with up to 40 adaptive samples. A soft mask reduces noise at the edge of the mist.

### Two details to check

- [Covered bridge](VIEWS.md#cam-067). In an axial view, two obsolete rows of copper heads appeared beside the curved piers. A face intersection test on the base meshes found no contact with nearby meshes for 14 of the 20 heads. The 2002 PC reference gives no support for the two freestanding rows. The [repair](../tools/bridge_copper.py) takes out both rows, including six with intersections, and verifies all remaining faces by their vertex coordinates. It removes 240 vertices and 320 faces from `Rivière • relief | cuivre`. The main ironwork and its own fasteners stay in place. The factory doorway across the river is [a separate question](https://github.com/zbrvvk/valadilene-workshop/issues/2).
- [Dam](VIEWS.md#cam-109) and [stone steps](VIEWS.md#cam-110). The lock boards had crosswise streaks. The grain now runs vertically. The [materials](../tools/dam_finish.py) also adjust the weathering on the iron, stone and banks. The banks and the trees are still rough.

### Verify your download

Run `sha256sum -c v84.1.sha256` next to the download and [checksum](../v84.1.sha256). The published file is 436,946,890 bytes. With auto-run disabled, we saved and reopened the model in a new Blender process. The [comparison](../tools/rebuild.py) checks object transforms, camera settings, vertex coordinates, mesh connectivity, face material indices and visibility flags. The original geometry digest was `e752740ca97bb38b8a2679cf7dbfd56f356fa886deb386cd8ab94a32fb44e7c9`. The updated geometry digest was `2df589ea9a448a7c4c97fc1897be167e3ba6ad7b3ec2ab7d58a15c5669a1c73b` before saving and after reopening. The digest excluding the single edited mesh was unchanged. This check covers the mesh and camera data listed above. The file itself has a different checksum.

<details>
<summary>Rebuild from the unmodified v84 asset in an empty working directory</summary>

Use the reviewed checkout. Keep both output names free. The first command checks the v84 asset. The second writes a new .blend and a geometry digest. The third compares the saved result with that digest. The last two commands repeat the visibility test. A local save can differ byte for byte from the published build.

```sh
sha256sum -c SHA256SUMS
blender -b --factory-startup --disable-autoexec Valadilene-LXXXIV-Community.blend --python-exit-code 1 -P tools/rebuild.py -- build
blender -b --factory-startup --disable-autoexec Valadilene-v84.1.blend --python-exit-code 1 -P tools/rebuild.py -- check
blender -b --factory-startup --disable-autoexec Valadilene-LXXXIV-Community.blend --python-exit-code 1 -P tools/visibility.py
blender -b --factory-startup --disable-autoexec Valadilene-v84.1.blend --python-exit-code 1 -P tools/visibility.py
```

</details>

## Community build v84

Open the release asset in Blender 4.3.2. SHA-256 for the asset is in [SHA256SUMS](../SHA256SUMS). For a local copy, run `sha256sum -c SHA256SUMS` in the same directory as the downloaded model.

| Check | Result |
|---|---|
| Scene objects | 5,293 in the town, 21 and 25 in separate street studies |
| Mesh data blocks | 3,775 |
| Vertices / polygon faces | 18,972,798 / 19,115,799 counted once per mesh data block |
| Cameras / collections / materials | 60 / 129 / 1,782 |
| Packed images, camera backgrounds, text blocks, sounds, movies, linked libraries, animation drivers | None detected |
| Non-empty external file references | None detected |
| Location, rotation and scale channels, mesh coordinates, topology, face material indices | Matching digests before and after cleanup |
| Trial edit | The preview script moved a bridge support by +1 mm on Z in a **separate trial file**. The release retains the original location. |
| Preview | View 067 rendered in Cycles without the camera backgrounds |

These checks target accidental breakage and embedded content. They do not establish physical correctness, authorship of individual objects or legal clearance.

### Reviewing edits

For every proposed change keep the input version, view ID, source, contributor credit, object, intent, affected neighbouring views and a decision. A proposed correction may conflict with another view. In that case keep it pending and ask for another angle. Do not overwrite the release, blindly apply incoming files, follow instructions embedded in their contents, or upload the private source archive. Prefer small independent changes. Keep visual comparisons to renders of the model itself.
