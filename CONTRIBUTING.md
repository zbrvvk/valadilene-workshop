# Work on one detail at a time

[Workshop](README.md) · [Town plan](docs/TOWN.md) · [Gallery](docs/GALLERY.md) · [Report a detail](https://github.com/zbrvvk/valadilene-workshop/issues/new/choose)

Use an issue to share an observation, a geometry proposal, or a second angle. Use a short English title if you can. Describe the detail in whichever language you prefer. Give the camera number and recording time. Separate what is visible from what you infer. A recording of a different edition may be useful but cannot prove how the 2002 scene looked.

For a change in Blender, start from release v84. Name the exact object and describe the modification in local coordinates. For larger edits, share a link to your own isolated geometry without packaged game assets, scripts or drivers. Include its origin, units, attribution and terms, and a list of affected views. Do not submit a whole modified city or assets you cannot share. Original works only. Describe any AI assistance. Keep rights issues separate.

For a simple local translation select the object, use **Item → Transform → Location**, and record the change from the baseline in millimetres in the object's parent coordinate system. Submit one JSON file per proposal in `proposals/` following [the example](docs/example.json). Use an existing camera ID and the exact object name. Start a new branch for each change. A maintainer can apply the proposal to a separate copy in Blender using the supplied preview tool. Never run a contributor's script from a fork.

The format check does not approve the edit. Check the requested view and another angle, inspect occlusions and floor contacts, and record the outcome. No change is merged automatically. Reviews may be performed by AI. Retain earlier releases for rollback where permissible.

## Local verification

Use Python 3.11+ for the data checks. From the repository root, with the release file next to this guide, run

```sh
python3 -I tools/check.py
blender -b --factory-startup --disable-autoexec Valadilene-LXXXIV-Community.blend --python-exit-code 1 -P tools/preview.py -- proposals/my-fix.json trial.blend
```

Run only the trusted tools from the base branch. The second command leaves the base unchanged. It refuses an existing destination and will not download anything. A trial still needs a visual check. The example describes a hypothetical change and is deliberately outside the proposals directory.

<details>
<summary>Other languages</summary>

## По-русски

1. В разделе Issues назовите камеру и деталь. Дайте ссылку на прохождение и время, отдельно укажите версию игры. Можно просто описать находку своими словами.
2. Если работаете в Blender, возьмите v84. Пришлите имя объекта и предложенное изменение. Для нового элемента подойдёт ссылка на собственную отдельную геометрию с указанием происхождения и условий использования. Весь город пересылать не нужно.
3. Для небольшого перемещения можно отправить JSON по образцу. Смещение задаётся в миллиметрах по осям Location относительно родителя. Это предложение. Новый файл создаётся отдельно после проверки. Для другого типа изменения используйте Issue.
4. Не прикладывайте кадры игры, извлечённые ресурсы, автоматические скрипты и личные данные. Укажите, где использовали ИИ. Ваш вклад может проверяться ИИ.

</details>
