# Where does the canopy end?

[Question #2](https://github.com/zbrvvk/valadilene-workshop/issues/2) · [See the lit views](../../docs/GALLERY.md#the-town-in-cycles) · [Find another camera](../../docs/VIEWS.md)

Follow the **orange ironwork** from the door to the far bank. It is the same Blender mesh in all three pictures. The grey roof on the near side belongs to the bridge. The colours are for inspection.

[![066. Factory canopy highlighted around the doors](066.jpg)](066.jpg)

[066 · At the door](https://archive.org/details/PC_Longplay_382_Syberia?t=1941). Start at the foot of the right-hand post. Follow it up to the corner of the curved roof.

[![067. The canopy and the doorway beyond the dark bridge](067.jpg)](067.jpg)

[067 · Near the bridge](https://archive.org/details/PC_Longplay_382_Syberia?t=3487). The time is approximate. The right-hand post is clear. A bridge support hides part of the left-hand one.

[![065. The small patch of orange beside the lamp post in the courtyard](065.jpg)](065.jpg)

[065 · In the courtyard](https://archive.org/details/PC_Longplay_382_Syberia?t=1927). Look on either side of the centre lamp. The same left-hand support is visible again.

**Can you find the right-hand post in the 2002 PC recording?** Does its foot fall inside or outside the edge of the doorway in each view? [Leave a timestamp and an observation in #2](https://github.com/zbrvvk/valadilene-workshop/issues/2). No Blender installation needed.

<details>
<summary>How to check the four points in Blender 4.3.2</summary>

These are projections in the **v84.1 model**. They do not measure the game. Coordinates are in an 800 × 600 frame from the upper left, with X right and Y down. We picked four points on `Manufacture • auvent | fonteV` in 066 and projected each into the other two cameras, including the camera shifts.

| Sample | 066 | 067 | 065 |
|---|---:|---:|---:|
| Left base | 156.7, 485.6 | 482.1, 415.8 (hidden) | 383.3, 343.5 |
| Arch | 388.9, 83.3 | 535.7, 279.3 | 416.2, 266.3 |
| Right joint | 558.9, 162.2 | 606.2, 322.0 | 454.7, 290.9 |
| Right base | 552.2, 496.7 | 606.6, 415.8 | 453.3, 343.2 |

At the hidden sample in 067 the ray reaches `Passerelle • rive ouest | fonteV` about 12.21 m before the target. For the other eleven tests, the first hit was on the canopy within 2 mm of the target. These are geometric samples. Lighting, glass and mist affect what a person can distinguish.

Run the [test](project.py) with the [published model](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84.1) from the root of a trusted checkout. It reads the scene without saving.

```sh
blender -b --factory-startup --disable-autoexec Valadilene-v84.1.blend --python-exit-code 1 -P studies/canopy/project.py
```

</details>
