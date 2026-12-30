# Which camera sees through the station wall?

[Station and canal repairs](README.md) · [Workshop log](../../docs/PROGRESS.md) · [Camera index](../../docs/VIEWS.md)

Look at the first two rows below before reading the measurements. One camera faces the station from the approach. The other stands by the garden wall. Which view gives you a better chance of spotting a hole in the masonry?

[![The same station joint in views 072 and 180, followed by a horizontal joint near the canal in 076. XCIII on the left, XCIII-Walls on the right.](cameras.webp)](cameras.webp)

**View 180 shows the opening.** In 072 the stone on the far side of the joint fills most of the gap. In 180 you can see a sliver of paving almost five metres behind the face of the wall. A ray aimed just 33.44 mm farther across the joint changes what it hits.

### Try it on the street or in the factory

- **Played Syberia on PC?** [Compare three street views](../street/README.md). Pick one fixed feature and say where it appears or disappears in [issue #1](https://github.com/zbrvvk/valadilene-workshop/issues/1). A link, time and a sentence are enough. No Blender install needed.
- **Work in Blender?** [Check the workshop crane](../crane/README.md). In [issue #3](https://github.com/zbrvvk/valadilene-workshop/issues/3), tell us which frame actually shows the foot, or what blocks the view. For a measurement, include the model version, object and units.

Both questions are open to corrections. Please keep game screenshots and extracted assets out of comments.

## Locate the rays

[![Plan showing the station wall from 072 and 180 and the canal wall from 076. Dashed lines are viewing directions.](plan.webp)](plan.webp)

The plan uses the orthographic camera from scene 05 and selected surfaces. We measured first hits in the complete town in scene 01. The two station rays converge on the same spot in the model. The blue ray reaches the back of a canal joint. A camera position alone cannot tell us how a player gets there.

## Reproduce the test

Open a copy with the original 4:3 frame and scene 01 active. From the repository root, run the [read-only probe](check_views.py) with Blender 4.3.2.

```sh
blender -b --disable-autoexec copy.blend --python-exit-code 1 -P studies/walls/check_views.py
```

| Camera and target | First surface in XCIII | First surface in XCIII-Walls |
| --- | --- | --- |
| [072](../../docs/VIEWS.md#cam-072) · A | Side of the stone | Station backing |
| [180](../../docs/VIEWS.md#cam-180) · A | Side of the stone | Station backing |
| 180 · B, 33.44 mm along the wall from A | Terrace paving, 4.864 m beyond B | Station backing |
| [076](../../docs/VIEWS.md#cam-076) · C | Moss | Canal backing |

A and B probe the tenth vertical joint. C probes the opening between courses 036 and 037. The camera index links to the original PC recording. We used the model cameras for this test. The pictures are enlarged Blender crops, with temporary materials and only nearby geometry. They do not establish that the joints appear in the game.

We tested the script on the two working revisions above. Append `-- --require-contact` to require all four first hits on the added meshes. This strict mode targets XCIII-Walls. The [public download](../../docs/BUILD.md) remains v84.2.

Independent, AI-assisted study. [Rights and credits](../../RIGHTS.md).
