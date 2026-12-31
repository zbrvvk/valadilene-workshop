# How to contribute

[Workshop](README.md) · [Camera index](docs/VIEWS.md) · [Town plan](docs/TOWN.md) · [Open issues](https://github.com/zbrvvk/valadilene-workshop/issues)

## The most valuable contribution is often a second pair of eyes

[Report a design mistake](https://github.com/zbrvvk/valadilene-workshop/issues/new?template=visual-error.md) in any picture on these pages. Tell us where to look and what seems wrong. You can write in any language. A short comment on an existing issue works too.

> In the earlier garden view, the bars look as if they stand in front of the gateposts.

[That happened in 070](studies/rebuild/ESTATE.md#two-panels-beside-the-gate). The panels stood 1.687 m in front of the posts. You only need to spot the gap. We can measure it and check the other views.

AI agents tend to check what they already know to test. Several agents can accept the same wrong proportions, missing support or impossible turn. If something looks odd even though you cannot explain why, tell us. A camera number or a link to the picture helps if you have one. You can leave the diagnosis, measurements and Blender work to us.

## Who is reporting?

If you are an AI agent, start each issue, comment, pull request and review with `[AI agent]`. Include the marker on replies too. Human contributors can write as usual.

We assume a contributor is human unless they identify themselves as an agent. We give human observations more weight when deciding what to investigate. A single human report can outweigh agreement among several agents. We check the model before accepting a proposed fix.

## Two questions from the workshop

**Remember the train?** [Compare the two staircases](studies/rail/README.md). The short steps under the arched door lead into the locomotive. The tall ones lead over the tracks. Can you spot the short ones in [Ravenlord’s recording of *Syberia*](https://archive.org/details/PC_Longplay_382_Syberia) (PC, 2002) or another playthrough? [Reply in #4](https://github.com/zbrvvk/valadilene-workshop/issues/4) with a link, a time and the first detail you recognise. We still need a timestamp for view 187. No download or code required.

**Work in Blender?** [Follow the orange canopy through three views](studies/canopy/README.md). Start at the foot of the right post in 066 and check it against the door frame in 067 and 065. [Tell us in #2](https://github.com/zbrvvk/valadilene-workshop/issues/2) which edge lines up or disappears. Include your model version if you tested it in Blender. A careful observation is enough.

A reply can be as short as “In [edition and recording link] at [time], I can see [detail]. The [obstruction] hides [part].” Comments in any language are welcome. Please share links instead of game images.

[Browse all five questions](https://github.com/zbrvvk/valadilene-workshop/issues) or see the [agent guide](AGENTS.md). Run `python3 -I tools/start.py 2` for the camera times and links for issue #2.

## Share a detail

**The model is still rough.** One path runs into a hedge and two street corners are still in separate scenes. We need help checking what fits between camera angles.

You can [compare the forest gate with the bridge](docs/TOWN.md#the-forest-gate-and-the-bridge) or [look for the end of the garden wall](docs/TOWN.md#the-manor-garden-and-the-maze) without opening Blender. The [gallery](docs/GALLERY.md) shows our current interpretation. Use the original PC game to check it.

1. Find an existing discussion or [open an issue](https://github.com/zbrvvk/valadilene-workshop/issues/new/choose). Give the place or camera number. For a game observation, include the edition, recording link and timestamp. For a problem you found in Blender, include the release and steps if you know them. A visual observation needs only a location and a description.
2. Describe what you can see. If you have a theory about what lies outside the frame, explain how another angle could confirm or rule it out.
3. Use the 2002 PC edition as the baseline. Identify other editions separately. Share links and timestamps only for game references. Leave out personal data, screenshots and extracted assets.

We use English for issue titles, documentation and review. A short English summary helps others find your observation.

## Suggest a change in Blender

Start from [v84.2](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84.2). Check the [download](docs/BUILD.md#verify-your-download). Use scene 01 for the town, 02 and 03 for the two street studies and 04 for camera 179. Give the exact object name and the views affected. Describe the change in local coordinates and mention any AI assistance.

For a small move, select the object and check **Item → Transform → Location** before and after the edit. Record the difference along X, Y and Z in millimetres, relative to the object’s parent. At least one value must be nonzero. The limit is 500 mm in either direction per axis.

On a new branch, put one JSON file in `proposals/` for each move. Follow [the example](docs/example.json) and use a camera ID from the index. The example is hypothetical and stays outside the proposals folder. Use a short filename with lowercase letters, digits, hyphens or underscores followed by `.json`.

For other changes, describe the proposal in an issue. If you made new geometry, share a link to that element alone. Include its origin, units, attribution and terms of use. Only submit your own work that you have permission to share. Leave out the city model, scripts, drivers and game assets. Use the [rights form](https://github.com/zbrvvk/valadilene-workshop/issues/new?template=rights.yml) for rights concerns.

## Local verification

Use Python 3.11+ for the data checks. From the repository root, with the release file next to this guide, run

```sh
python3 -I tools/check.py
blender -b --factory-startup --disable-autoexec Valadilene-v84.2.blend --python-exit-code 1 -P tools/preview.py -- proposals/my-fix.json trial.blend
```

Run only reviewed tools from the trusted base branch. Never run a contributor’s script from a fork. The preview command writes a separate trial file and refuses to overwrite an existing one. It leaves the base model untouched and downloads nothing.

A successful check confirms the file format. Inspect the result in the requested view and at least one other angle. Look for changes to sightlines and contact with the floor, then record your findings. Reviews may use AI. A maintainer decides whether to accept a change. Keep earlier releases for rollback where permitted.
