# Can we leave the trees where they are?

[Показать до и после по-русски](Passage-RU.jpg) · [Town plan](../../docs/TOWN.md) · [Help locate the gate](https://github.com/zbrvvk/valadilene-workshop/issues/5)

![Measured sections through the garden and two test paths](Passage-EN.jpg)

The straight footpath behind the manor ran through a hedge. In the first trial we moved the plants, which put a tree across the sightline from the garden. In the second we kept both ends of the path fixed, bent the path and its kerbs around the hedge and shortened the low branches on one side of a fir. The trunk and upper crown stayed in place.

| Test between the street and the first forest step | v84 | v85 study |
|---|---:|---:|
| Test line | 90.20 m | 91.08 m |
| Meshes intersecting the clearance boxes | 7 | 0 |
| Objects modified from v84 | — | 4 |

**The experiment tests a possible connection.** It does not establish the original position of the forest gate. The official project download remains v84. See [how the test works](../../docs/TOWN.md#reproduce-the-forest-clearance-check). Ground was sampled separately on a 10 cm grid. We found a surface throughout the sampled strip. The test stops before the stairs and does not simulate walking or check every turn. Low-sample test renders from 087, 183 and 184 were inspected for changes in composition.

## Reproduce the trial

Use Blender 4.3.2 with the [v84 community asset](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84). Review the scripts in the trusted checkout before running them. Start at the repository root. The script checks the input digest and refuses to overwrite an existing output.

```sh
blender -b --factory-startup --disable-autoexec Valadilene-LXXXIV-Community.blend --python-exit-code 1 -P tools/route.py
blender -b --factory-startup --disable-autoexec Valadilene-LXXXIV-Community.blend --python-exit-code 1 -P studies/forest/rebuild.py -- trial.blend
blender -b --factory-startup --disable-autoexec trial.blend --python-exit-code 1 -P tools/route.py -- detour
```

On v84 the first test reports seven hits on segment 6. On the trial, the last test reports zero hits over ten segments. The [baseline](../../routes/forest.json) and [detour](detour.json) are separate lines matched to their respective models.

## Как устроен обход

В исходной модели дорожка пересекала посадки. Когда мы передвинули деревья, вид на сад изменился. Во втором варианте мы оставили их на месте, провели дорожку за кустами и укоротили нижние ветки одной ели со стороны тропы. Проход проверен до нижней ступени. По какому берегу идёт Кейт в игре и где находится калитка, пока выясняем.

## À vérifier

Le détour derrière le manoir laisse un passage libre jusqu’au pied des marches dans la maquette. Reste à vérifier si la grille mène bien à cet endroit dans le jeu de 2002. Un repère de chaque côté du pont nous aiderait à situer le sentier.
