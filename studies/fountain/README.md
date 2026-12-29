# Five ways out of the courtyard

[План по-русски](fountain-ru.jpg) · [Survey coordinates](lines.json) · [Whole town](../../docs/TOWN.md) · [Film](../../docs/film/README.md)

**The hardest connection to explain is the manor path.** On the east side of the fountain, the paving ends before the maze. Joining the next visible path with a straight line would take us through the hedge.

[![Five test lines from the fountain, the rejected manor shortcut and five camera locations](fountain-en.jpg)](fountain-en.jpg)

## What we tested

These lengths run from separate points around the basin to specific outdoor stops. They describe trial lines in the **LXXXV** working model. The public download stays at [v84](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84). For the game sequence, start at [00:30:31 in the PC recording](https://archive.org/details/PC_Longplay_382_Syberia?t=1831). Camera 062 sits 7.90 m along negative Y from of the basin centre in plan. Tracing a line between cameras would send us in the wrong direction.

| Line | End of test | Finding at 0.80 m width |
|---|---|---|
| 1 · Street | Outside the gate | The right leaf stays fixed. In state 186 the left linkage and right panel leave a straight strip of 0.607 m along the Y axis. A 0.58 m probe clears the selected line. |
| 2 · Factory | Before the door on the far bank | The first two metres clip the flower bed and lamp. From the fourth segment onward the strip clears the path and deck. |
| 3 · Loading bay | Beside the mechanism | No intersections on this line. The test ends on the landing, before the moving load. A wider 1.20 m strip touches lamps and a rail. |
| 4 · Station | Forecourt before the entrance | The approach rises from 0.03 to 1.78 m. Foliage clips the strip. The stair section rises about 1.20 m over 2.64 m in plan. The platform is outside this test. |
| 5 · Manor | Top of the front steps | The direct line clips the hedge. Farther on, a border about 0.37 m above model zero crosses the approach near X = 59.6 m. |

## The missing link

The centre of the end of `Allée.013` is at (10.94, 24.00). The start of `Allée.015` is at (23.14, 30.77). Their **13.95 m separation** is a distance between paving ends. Ground exists beneath the line. An independent horizontal ray one metre above model zero hit leaves near (21.62, 29.92). The wider strip catches the hedge itself as well. The disabled `Allée.014` remains in collection 99.

The next useful evidence would be a view of the hedge **before the cut to the manor**. Look for a wall corner or lamp that survives the cut. [Share the edition, time and landmark](https://github.com/zbrvvk/valadilene-workshop/issues/new/choose). Links and descriptions are enough.

## Test limits

We reopened the working file in Blender 4.3.2, selected one gate state at a time and measured base mesh triangles in world coordinates. We tested straight prisms along the polylines, estimating the floor on a 5 cm grid and following the stairs in separate height bands. The vertical test ran from 0.20 to 2.10 m above the estimated floor. The gate projection uses a fixed Z range of 0.20 to 2.10 m through Y = −1.40 to +1.40 m. It measures the leaf and linkage geometry alone.

The 0.80 m check sampled 17 points across each strip every 5 cm or less. All 73,168 samples had a candidate support surface within 20 cm of the estimated level, including repeated endpoints. This can count ground beneath an obstruction. The counts in the data file include leaves and trim. They do not measure how much of a path is blocked. Atmospheric boxes, a distant ridge and evaluated modifiers were omitted. No swept turns, dynamic doors, collision physics or player dimensions were tested.

## По-русски

Камеры и проходы отмечены отдельно. Самый спорный участок ведёт к усадьбе. Между концами мощения 13,95 м. Под ними есть земля, но прямая задевает живую изгородь. На ветке погрузки полоса 80 см дошла до площадки у механизма. К дверям фабрики ведёт другой мост.

[Открыть план](fountain-ru.jpg) · [Вернуться в мастерскую](../../docs/RU.md)
