# Valadilène · Blender workshop

A community reconstruction of Valadilène, the first town in Benoît Sokal’s **Syberia (2002)**. Our aim is to make the original camera views agree in one editable 3D space. This is an unofficial, non-commercial, AI-assisted fan project. No endorsement or permission from Microids is claimed.

![Bridge and factory, rendered from the community file in Blender](docs/bridge.jpg)

*View 067 · Blender Cycles · 12 samples, no denoising · community build 84. The render is from the model. The original backgrounds are not included.*

[Get the Blender file](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84) · [60 camera views](docs/VIEWS.md) · [Propose a fix](https://github.com/zbrvvk/valadilene-workshop/issues/new/choose) · [Contribution guide](CONTRIBUTING.md) · [Checks](docs/BUILD.md)

[Скачать .blend · 377 МиБ](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84/Valadilene-LXXXIV-Community.blend) · [Выбрать задачу](https://github.com/zbrvvk/valadilene-workshop/issues)

## Explore

Open **Valadilene-LXXXIV-Community.blend** in Blender 4.3.2 with automatic script execution disabled. In the main scene, select a camera by its number in the Outliner. Hover over the 3D view and press Ctrl + Numpad 0. Press F12 to render. For a first look set Cycles to 8 samples at 50% resolution. The scene is large. If you cannot run Blender, a timestamp and a precise observation are useful too.

The main scene has 5,293 objects. Views 145 and 146 remain in two study scenes. Their positions relative to the town are unresolved. Some unseen surfaces are conjectural. View 187 currently shares a reference with 155. Keep collection 99 hidden. It stores superseded geometry. Only one alternative gate state should be visible at a time.

## Where help matters

| Views | Open question | Useful contribution |
|---|---|---|
| [145, 146, 058](https://github.com/zbrvvk/valadilene-workshop/issues/1) | Which street corner connects the two studies? | Identify two matching features across views, with times. |
| [065, 066, 067](https://github.com/zbrvvk/valadilene-workshop/issues/2) | Does the canopy depth agree from the bridge and the entrance? | Adjust one support or edge and check all three views. |
| [079, 169](https://github.com/zbrvvk/valadilene-workshop/issues/3) | Where does the crane support meet the floor? | Check contact and alignment from the upper gallery. |
| [155, 187](https://github.com/zbrvvk/valadilene-workshop/issues/4) | Is there a separate angle on the rear steps? | Find a different view in the 2002 game. Label remaster evidence separately. |

## Участие на русском

Мы восстанавливаем Валадилену по первой «Сибири» 2002 года. Общая сцена открывается у моста фабрики. Два вида улицы пока вынесены в отдельные сцены. В файле нет фоновых кадров игры. В [указателе](docs/VIEWS.md) для каждой камеры есть время в прохождении.

В Blender 4.3.2 найдите камеру по номеру в Outliner, выделите её, наведите мышь на окно 3D и нажмите Ctrl + Num 0. Для рендера нажмите F12. Оставьте отключённым автозапуск скриптов.

Выберите вопрос из таблицы или откройте новую задачу. Укажите номер камеры, что видно и откуда это известно. Можно прислать собственную правку отдельного объекта. Для небольшого сдвига достаточно указать имя объекта и смещение в миллиметрах. Не нужно загружать всю сцену. Порядок работы описан в [памятке](CONTRIBUTING.md).

## Review and rights

AI assists with modelling and review. Automated checks only test file structure and proposal format. Visual accuracy and provenance need a separate assessment. There is no guarantee of human review and no automatic merge. Please do not send ripped models, game screenshots, game audio, logos, executables or personal information.

Syberia and the underlying artwork belong to their respective rights holders. This repository does not grant an open licence to the game, its designs or this reconstruction. [Credits and rights concerns](RIGHTS.md).
