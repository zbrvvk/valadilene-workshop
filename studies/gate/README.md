# Why we moved the Voralberg gate across Grand-Rue

[Revised map](../../docs/TOWN.md) · [Street corners](../street/README.md) · [Courtyard](../fountain/README.md) · [Camera index](../../docs/VIEWS.md)

**Use the bridge towards the church as the direction of travel.** In the 2002 PC views the factory wall is on the right. In v84.2 we placed the gate on the same side as the hotel and directly opposite the notary. Mirroring the entire town would keep those two mistakes. The [new assembly](../rebuild/README.md) turns the estate and moves the hotel and notary separately. The A/B study below records the first test.

![A compares the model with B, a proposed crossing opposite the hotel area.](street.svg)

The strongest conclusion concerns **which pavement**. The gate belongs across the road from the hotel area, on the way back from the bakery. The exact offset from the hotel door, the bends and the width of the road are still unknown. Gate 061 leads to the fountain. The smaller gate by the steps on the forest route is a different entrance.

## Check the pictures in order

These timestamps refer to stills from Ravenlord’s PC Longplay 382. The links open the recording. We inspected the individual frames, without assuming continuous movement between them.

| PC time | What to look for | Limit |
|---|---|---|
| [17:09](https://archive.org/details/PC_Longplay_382_Syberia?t=1029) → [17:21](https://archive.org/details/PC_Longplay_382_Syberia?t=1041) | The recessed hotel entrance, high arched canopy and low glazed openings. At right, a projecting gable has two small shuttered windows. | The canopy alone cannot identify a building. |
| [17:33](https://archive.org/details/PC_Longplay_382_Syberia?t=1053) and [1:13:43](https://archive.org/details/PC_Longplay_382_Syberia?t=4423) | The projecting gable and rising road are ahead. A banded wall, paired lamps and the round factory window are on the right. [Compare the same view in SuperSoluce](https://www.supersoluce.com/sites/default/files/node/36774/Image_01-6.jpg). | The stepped doorway on the left differs from the recessed hotel entrance. These two frames repeat a viewpoint. |
| [17:55](https://archive.org/details/PC_Longplay_382_Syberia?t=1075) → [18:47](https://archive.org/details/PC_Longplay_382_Syberia?t=1127) → [27:35](https://archive.org/details/PC_Longplay_382_Syberia?t=1655) | Follow the bakery flower basket and three shop windows. The low curved roof with a metal crest appears to their left. The tall frontage beyond it has red arches and a canopy. [Compare the notary at 18:57](https://archive.org/details/PC_Longplay_382_Syberia?t=1137). | These overlapping views support a shared frontage. A pan gives no distance. |
| [29:33](https://archive.org/details/PC_Longplay_382_Syberia?t=1773) → [30:17](https://archive.org/details/PC_Longplay_382_Syberia?t=1817) → [30:21](https://archive.org/details/PC_Longplay_382_Syberia?t=1821) → [30:31](https://archive.org/details/PC_Longplay_382_Syberia?t=1831) | The two lamps frame the metal gate in the striped wall. The open leaves reveal the garden path towards the fountain. | This sequence identifies the entrance, without fixing the length of the path. |
| [1:13:39.5](https://archive.org/details/PC_Longplay_382_Syberia?t=4419.5) → [1:13:43](https://archive.org/details/PC_Longplay_382_Syberia?t=4423) → [1:14:01](https://archive.org/details/PC_Longplay_382_Syberia?t=4441) | The return trip goes from the open gate to the long street view and then the bakery. | The cuts rule out measuring the gate position from Kate’s screen coordinates. |

[MaGtRo’s walkthrough](https://gameboomers.com/wtcheats/pcSs/Syberia.htm) places the gate in the wall across from the hotel. [Almar’s guide](https://almarsguides.com/Computer/Games/Syberia/Walkthrough/Chapter1/) gives the direction from the notary and the pair of lamp posts. [SuperSoluce](https://www.supersoluce.com/soluce/syberia/la-verite-sur-hans) identifies the way to the church after leaving the estate.

## A reversible test in Blender

[![A, original placement of selected meshes](A.webp)](A.webp)
[![B, the estate rotated across the street](B.webp)](B.webp)

The same 303 meshes appear in both scenes. Brown marks street landmarks, teal marks estate landmarks. Blank areas are omitted geometry. The tan strip is an assumed street axis. The bridge is the one on the church approach. No inference about the [forest crossing](../forest/CROSSING.md) follows from this test.

| Anchor in metres | A · XCIII | B · trial |
|---|---:|---:|
| Notary steps | 0, −17.10 | −56, 1.10 |
| Bakery glass | −34.71, −0.54 | −34.71, −0.54 |
| Hotel doors | −61.98, 3.79 | −5.98, 3.79 |
| Gate leaves | 0, 0 | −14, −16 |
| Fountain bowl | 0, 24 | −14, −40 |
| Factory rose window | −42.97, 30.93 | 28.97, −46.93 |

B holds the bakery and bridge fixed. It turns the selected estate meshes together through 180° around Z, then translates them by (−14, −16) m. This keeps the courtyard branches in their original order when viewed from inside the gate. A reflection across the street would swap the branches and leave the rose window behind us along X. The hotel moves 56 m along X. The notary turns 180° and moves by (−56, −16) m. These are trial offsets only.

## Where B still fails

- **Rose window.** We tried four eye positions along the assumed road at Y = −8 m, Z = 2.1 m. At X = −23 m the gate pier intercepted six of nine rays aimed near the rose window. At X = −18 m all nine reached factory meshes. These are visibility probes, not recovered camera positions.
- **Bakery.** Camera 058 starts at Y = −40 m with a near clip of 24.15 m. In a 120 × 90 sample, 2,821 rays reached bakery meshes. Continuing a 3.19 m opaque wall west of the gate at Y = −16 m would obstruct 710 of them. The near clip would hide all 710 screen intersections. Moving the hypothetical screen half a metre towards the bakery puts all 710 beyond the clip. The wall is an analytical test, absent from the saved scene. A plausible render can conceal an impossible sightline.
- **Next test.** Find the end of the striped wall relative to the bakery in a second PC angle. A view that shows both the gate lamps and an identifiable doorway across the street would constrain the offset. The wall could end, turn or be omitted by the original camera. Do not stretch it across the block yet.

## Reproduce

From the repository root in Blender 4.3.2, choose a fresh output path. The first command reads selected raw meshes, without modifiers, and writes a separate two-scene study. A and B share mesh data. Use object transforms to compare placements. The second command checks the saved transforms and runs the sightline tests.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P studies/gate/trial.py -- /path/to/source.blend /tmp/gate-study.blend
blender -b --disable-autoexec /tmp/gate-study.blend --python-exit-code 1 -P studies/gate/check.py
```

Tested on XCIII with [the repository camera data](../../docs/cameras.json). Other revisions can differ in mesh names or counts. The v84.2 download is unchanged. [Build script](trial.py) · [Probe script](check.py) · [Rights and AI assistance](../../RIGHTS.md)
