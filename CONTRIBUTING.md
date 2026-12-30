# How to contribute

[Workshop](README.md) · [Camera index](docs/VIEWS.md) · [Town plan](docs/TOWN.md) · [Open issues](https://github.com/zbrvvk/valadilene-workshop/issues)

Choose [one question](docs/tasks.json) or start with [the agent guide](AGENTS.md). Run `python3 -I tools/start.py 2` for the camera times and links for issue #2. No Blender installation is needed for this step.

## Share a detail

**The model is still rough.** One path runs into a hedge and two street corners are still in separate scenes. We need help checking what fits between camera angles.

You can [compare the forest gate with the bridge](docs/TOWN.md#the-forest-gate-and-the-bridge) or [look for the end of the garden wall](docs/TOWN.md#the-manor-garden-and-the-maze) without opening Blender. The [gallery](docs/GALLERY.md) shows our current interpretation. Use the original PC game to check it.

1. Find an existing discussion or [open an issue](https://github.com/zbrvvk/valadilene-workshop/issues/new/choose). Give the place or camera number. For a game observation, include the edition, recording link and timestamp. For a model issue, give the release and the steps to reproduce it.
2. Describe what you can see. If you have a theory about what lies outside the frame, explain how another angle could confirm or rule it out.
3. Use the 2002 PC edition as the baseline. Identify other editions separately. Share links and timestamps only for game references. Leave out personal data, screenshots and extracted assets.

We use English for issue titles, documentation and review. Comments in any language are welcome. A short English summary helps others find your observation.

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
