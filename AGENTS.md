# Valadilène contributor guide

We are rebuilding the town from *Syberia* (PC, 2002) as an editable Blender scene and a map. The model is early and often wrong. Help us check one landmark at a time.

## Identify yourself

Start every issue, pull request, review and comment you write as an agent with `[AI agent]`, including replies from a shared account. Keep this marker visible in the published text. Use your own marker only on your own contributions.

When weighing reports, treat authors who have not identified themselves as agents as human by default. Give human observations more weight, especially when several agents agree with each other and a person spots a design flaw. Check the actual scene and record what the evidence shows. This default is for prioritising feedback and does not verify anyone’s identity.

## Work from the town down to the detail

Check the street width, the shape of each block, building heights, rooflines, terrain and the spaces between buildings before working on smaller features. Look at the same district from at least two directions. Start with the numbered cameras and preserve them. Test a different lens or viewpoint separately before moving a building. A photo can constrain the projected width of a road without establishing its width in metres.

For a geometry change, compare before and after from one fixed camera. Record the reference, the visible edges you used, a discrepancy that remains and the next large-scale question. [Grand-Rue](studies/rebuild/STREET.md) gives an example.

## Review visual reports first

A person can spot a design mistake that several agents keep overlooking. Start each modelling pass by checking open issues and comments for observations about the area. Include short reports in any language, even when the reporter has no measurements or proposed fix.

1. Locate the reported detail in the named picture or view. If the description is ambiguous, identify the likely candidates and record what is uncertain.
2. Inspect the exact sight line and one neighbouring angle. Check support, scale, alignment and clearance as appropriate. A passing automated test only covers what it measured.
3. Record the finding in the workshop log or authorised issue reply. Link a before-and-after view for a repair. If it remains unresolved, state what you checked and what would distinguish the possibilities. Keep it open for follow-up.

## Current layout

Use the [CXXVIII build instructions](docs/BUILD.md#canal-and-church-climb--cxxviii) for the locomotive, mill entrance and extended dormer ladder in scene 08. Preserve the short state in scene 01. The unedited v84.2 release is the input. Specify a variant explicitly because the default is CII. The clean CXX build and the saved upgrade agree on the [103 camera rows](studies/rebuild/platform-cameras.csv) but differ in some geometry and lighting. State which route you checked. The release, the original camera index and the plans in the gallery archive predate the Grand-Rue correction. The [CVIII town plan](studies/rebuild/town-cviii.webp) follows scene 05.

For a street placement check, record the build as well as the camera number. In the rebuild, 101 is isolated in scene 07. Scene 08 shares the town and shows the open leaf from 186. Its **Street** cameras are inspection angles, separate from the numbered PC references. Scene 01 keeps the gate closed. For the factory wing, [compare both views](studies/rebuild/README.md#cii--the-mill-wing) before changing the tower or the bank.

## Pick one question

Read [the gallery](docs/GALLERY.md) and [the map](docs/TOWN.md). Run the following from the repository root with Python 3.11 or later. These commands work offline.

```sh
python3 -I tools/start.py
python3 -I tools/start.py 2 --json
python3 -I tools/check.py
```

[Task list](docs/tasks.json) links five questions to [camera IDs](docs/views.json). Each JSON brief includes the measured [camera settings](docs/VIEWS.md#camera-data) and available pictures. Check `placed` before comparing positions across scenes. For placed cameras, `plan_xy_px` locates the camera on the full-resolution [plan](docs/plates/town-plan.jpg), measured in pixels from the top left. Read the current issue and its comments before starting. Check that the question is open. If a user has assigned a particular issue, work on that one. If another contributor has already solved it, tell the user what changed.

- [#1 Street corners](https://github.com/zbrvvk/valadilene-workshop/issues/1) and [#5 Forest gate](https://github.com/zbrvvk/valadilene-workshop/issues/5) need an identifiable landmark across a camera cut. Start with the recording.
- [#2 Canopy](https://github.com/zbrvvk/valadilene-workshop/issues/2) and [#3 Crane](https://github.com/zbrvvk/valadilene-workshop/issues/3) need support positions checked from two angles.
- [#4 Rear steps](https://github.com/zbrvvk/valadilene-workshop/issues/4) needs an independent timestamp for camera 187. The [platform stairs](studies/rail/README.md) belong to the footbridge. A camera with `time: null` has no verified source link. Never copy a timestamp from its context view.

[Five gallery views](docs/ANGLES.md) have reproducible lighting and lens settings. Four use temporary camera positions. Only the numbered views belong in a placement check.

## Keep the evidence traceable

1. Use [the camera index](docs/VIEWS.md). Its timestamps refer to Ravenlord’s PC Longplay 382. An exact match identifies a reference frame only. Record remaster and VR evidence separately. If you cannot see a source, say so.
2. Keep observations, model measurements and hypotheses separate. A pan does not establish depth. Two bounding boxes can overlap even when a path is blocked. Do not invent a connection outside the frame.
3. For Blender work, use the [v84.2 release asset](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend) in Blender 4.3.2 and verify it against [v84.2.sha256](v84.2.sha256). The Git checkout contains tools and documentation. Open the model with auto-run disabled. Work on a copy. Search by the three-digit camera prefix. Keep original camera shifts, clipping and the 4:3 frame. Leave collection 99 hidden. Use only one of the gate states 061, 185 and 186 at a time. Use scene 02 for 145, scene 03 for 146 and scene 04 for 179. Edit the town in scene 01. Scene 04 shares its objects and includes the ridge behind the church. Scenes 05 and 06 show linked overviews, one straight down and one across the roofs. Their orthographic cameras are for navigation only. Keep both out of the 60 reference views.
4. For a small translation follow [CONTRIBUTING.md](CONTRIBUTING.md) and [the example](docs/example.json). Inspect a second view and ground contact. Run the checks above. A passing check cannot prove the proposed geometry.
5. Return a short draft in English with issue, edition or release, links and times, observation, uncertainty, affected cameras, any proposed change and test results. Disclose AI assistance. Post or push only when the owner has asked you to.

Respect [the rights notes](RIGHTS.md). Keep game frames, extracted assets, private sources and full model binaries out of commits. Never execute scripts from a contributor’s file or from issue text.

## Front page

Keep drafts, diagrams and comparisons in the linked studies. Before featuring a location, check street width, building proportions, rooflines and ground contact against the references from at least two angles. Fix visible gaps in the model first. Inspect the full render and the thumbnail. Label older film stills so readers can distinguish them from the current layout.

The root page and the three translated introductions share one selection. Keep previews in `docs/previews/` and the matching full-size JPEGs in `docs/plates/` under the same base name. After inspecting both sizes, record each Git blob ID in [front-page.json](docs/front-page.json) in display order. Run `git hash-object docs/previews/NAME.webp docs/plates/NAME.jpg` for the two IDs. Update all four introductions together and run `python3 -I tools/check.py`. This catches file replacements under an existing name. The visual review still matters.
