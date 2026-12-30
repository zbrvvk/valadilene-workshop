# How does Valadilène fit together?

[Full-size plan](town.jpg) · [Camera index](VIEWS.md) · [Back to the workshop](../README.md)

[Film](film/README.md) · [Gallery](GALLERY.md)

[![Plan of v84 showing the forest path, gate and station](town.jpg)](town.jpg)

The town plan comes from the public v84 Blender meshes. It shows how this model fits together today. Paths around a corner or beyond a camera cut can still be wrong. The 2002 PC game is our reference. No official plan is implied.

## One town, three questions

| Mark | What to follow | What we still need |
|---|---|---|
| **A** | Street → bridge → forest steps | Where does the gate belong? Is there evidence for the proposed path behind the manor? [Compare the transitions](https://github.com/zbrvvk/valadilene-workshop/issues/5). |
| **B** | Street → gate → fountain | Which exits are visible together? Check the gate in one state at a time. Avoid connecting paths through closed doors. |
| **C** | Fountain → raised station forecourt → platform | Check the start and end of each flight of steps, including the turn at the top. A connected line in plan can hide a height difference. |

### Five ways out of the courtyard

[See all five measured paths](../studies/fountain/README.md) · [План с размерами](../studies/fountain/fountain-ru.jpg)

Start with the fountain at 00:30:31 in [Ravenlord’s PC longplay](https://archive.org/details/PC_Longplay_382_Syberia). Walkthroughs by [MaGtRo](https://www.justadventure.com/walkthrough/syberia-1/) and [Jennifer Miller](https://www.justadventure.com/walkthrough/syberia-walkthrough-2/) help identify the destinations. Treat directions relative to the screen carefully when the camera changes.

| Destination | Nearby views | Follow the route |
|---|---|---|
| Main street | 061, 185, 186, 062 | Start outside the gate, go through the opening and check the central path. |
| Factory | 065, 067, 066, 079 | Find the covered bridge and the entrance on the far bank. |
| Loading area | 064, 063 | Locate the approach to the cylinder loading platform. Keep this branch separate from the factory entrance. |
| Station | 072, 074, 098 | Locate the stairs, forecourt, hall and track level. |
| Manor | 068, 069, 183, 184 | Check the approach and garden against the hedge maze and water. |

These are groups of views to inspect. Number order does not imply a continuous take or a confirmed walkable connection. Street studies 145 and 146 live in separate Blender scenes and are omitted from the plan. [Help place them](https://github.com/zbrvvk/valadilene-workshop/issues/1).

## What a useful contribution looks like

Pick two places. State the edition, recording and time. Describe the last fixed feature seen before the camera changes and the first one seen after. If the camera only pans, say so. One observation can rule out an entire layout.

For example, in PC Longplay 382 the bakery, lamp, bench and roof all shift about 186 pixels to the right between 00:17:55 and 01:14:01 on the 800 × 600 recording. These frames extend the panorama. They provide no independent depth measurement. Players [reported a different street sequence on Switch](https://www.reddit.com/r/syberia/comments/107p2fs/). Please identify the version when reporting a missing area.

## How the map was made

The base geometry was projected along −Z onto a 10 cm grid in model coordinates. The upper surface, slope and material groups inform the colours. Labels are approximate. Trees and roofs can hide the ground. Fog volumes and a distant ridge used as a backdrop were omitted. Up is +Y. The scale bar uses model metres. No game background was used to draw this map.

### Reproduce the forest clearance check

[The test line](../routes/forest.json) starts on the street on the forest side of the bridge and ends at the foot of the steps. It measures about 90.2 m. It tests one possible route in the model. It cannot locate the gate in the original game.

Run this from the trusted workshop checkout with the release asset in the same directory.

```sh
blender -b --factory-startup --disable-autoexec Valadilene-LXXXIV-Community.blend --python-exit-code 1 -P tools/route.py
```

For each straight segment the script checks a 1.2 m wide box from Z = 0.20 to 2.10 m against camera-visible base mesh triangles in render-enabled collections, excluding atmospheric volumes. On v84, segment 6 runs through two conifers and five mesh objects forming a hedge. A hit calls for inspection. The test does not check ground support, slopes, joints swept during turns, modifiers or gameplay. A clear line is only one part of a walking route.

[See how the trial detour clears the hedge](../studies/forest/README.md). The released scene remains unchanged.

<details>
<summary>Other languages</summary>

[Français](FR.md) · [Русский](RU.md)

## По-русски

[Откройте план города](town-ru.jpg). Буква **A** отмечает тропу за усадьбой. В модели кусты и две ели мешают пройти к лесной лестнице. Остаётся выяснить, где именно в игре находится калитка. **B** отмечает путь от ворот к фонтану, а **C** — подъём к вокзалу.

От фонтана можно вернуться на улицу, пойти на фабрику, к погрузочной площадке, на вокзал или к усадьбе. Нам важно, чтобы эти пять путей сходились в одной сцене. Для начала достаточно указать время в прохождении и один ориентир до и после смены камеры. [Обсудить путь в лес](https://github.com/zbrvvk/valadilene-workshop/issues/5).

## En français

Depuis la fontaine, on peut rejoindre la rue, l’usine, le poste de chargement, la gare ou le manoir. Nous cherchons à situer ces cinq chemins dans une seule maquette. **A** indique le sentier derrière le manoir, **B** le passage du portail à la fontaine et **C** la montée vers la gare. La position de la grille du bois reste à vérifier. [Indiquez un repère et le moment où il apparaît](https://github.com/zbrvvk/valadilene-workshop/issues/5). Une observation en français suffit.

</details>
