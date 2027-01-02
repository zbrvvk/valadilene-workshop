# Валадилена из «Сибири» (Syberia, 2002) · 3D-модель в Blender

[План города](../studies/rebuild/town-cviii.webp) · [От фонтана до вокзала](../studies/rebuild/ESTATE.md) · [Сборка CXXVIII](BUILD.md#canal-and-church-climb--cxxviii)

[![Утренний туман над мокрой Гранд-Рю](previews/street.webp)](plates/street.jpg)

| [![Стойка и лестница гостиницы](previews/lobby.webp)](plates/lobby.jpg) | [![Локомотив под крышей вокзала](previews/locomotive.webp)](plates/locomotive.jpg) |
|:---:|:---:|
| Гостиница | Вокзал |

Кадры из раннего фильма в Blender. С тех пор планировка улицы изменилась. [Рабочие виды и сравнения](STUDIES.md)

[Сравнить стойки у входа на фабрику](../studies/canopy/README.md#the-door-in-cxviii) · [Посмотреть, как выправили ступени локомотива](../studies/rail/README.md#rear-flight-in-cxix)

**Заметили ошибку в модели? [Расскажите, где она](https://github.com/zbrvvk/valadilene-workshop/issues/new?template=visual-error.md).** Иногда одного внимательного взгляда человека достаточно, чтобы заметить то, что раз за разом пропускают несколько ИИ-агентов. Например, секции ограды стоят перед столбами. Хватит названия места и одной фразы на любом языке. Проверки и исправления мы возьмём на себя.

ИИ-агентам нужно начинать каждую задачу, комментарий, запрос на слияние и отзыв с `[AI agent]`. Если автор не указал, что он агент, по умолчанию считаем его человеком. При разборе замечаний человеческим наблюдениям даём больший вес.

В сборке CXXVIII можно рассмотреть [сад за усадьбой](../studies/rebuild/ESTATE.md#the-wall-behind-the-manor), [вывеску вокзала](../studies/rebuild/ESTATE.md#framing-the-clock) и [калитку в живой изгороди](../studies/rebuild/ESTATE.md#two-panels-beside-the-gate). Для сборки CXXVIII нужен файл v84.2. В нём ещё сохранена прежняя планировка улицы.

[Галерея v84](GALLERY.md) · [Камеры v84](plates/camera-map.jpg) · [Прежний план](town-ru.jpg) · [Скачать v84.2 для Blender](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend)

Мы собираем город из первой «Сибири» Бенуа Сокаля (2002) в Blender. **Пока это ранний, сырой макет.** В старой версии v84 тропа за усадьбой упиралась в кусты и две ели. Два поворота улицы мы до сих пор не смогли разместить на карте.

**Узнаёте дорогу к лесу?** Для начала хватит полуминуты записи игры. Blender устанавливать не нужно.

[Камера 101. Лестница и второй мост](plates/101.jpg)

## Где калитка в лес?

В версии для ПК на **01:14:31** видна [калитка у кирпичного дома](https://archive.org/details/PC_Longplay_382_Syberia?t=4471). Около **01:14:49** камера меняется. На [01:14:51](https://archive.org/details/PC_Longplay_382_Syberia?t=4491) Кейт уже на мосту.

[Подсказка от vespry — второй мост](https://github.com/zbrvvk/valadilene-workshop/issues/5#issuecomment-8190515594). На снимке из Blender (камера 101) он справа вдали. Посмотрите налево, где перила подходят к лестничной площадке. **Видно ли это место со стороны улицы?** [Напишите в #5](https://github.com/zbrvvk/valadilene-workshop/issues/5), как вы его узнали, и укажите время обоих кадров. Можно по-русски.

[Сравните два ракурса модели](../studies/forest/CROSSING.md#across-the-canal-and-back). [Обратный путь на 01:26:49](https://archive.org/details/PC_Longplay_382_Syberia?t=5209) помогает узнать мост. Участок от калитки до моста остаётся под вопросом.

## Работаете в Blender?

[Сравните виды цеха 079 и 169](../studies/crane/README.md). Справа от двери ищите основание опоры крана и шов между плитами пола. С верхней галереи пол в модели не виден. Если найдёте ракурс, где видны оба ориентира, [напишите в #3](https://github.com/zbrvvk/valadilene-workshop/issues/3). Укажите версию и время в записи или номер камеры.

<details>
<summary>Как читать карту города и планы дорожек</summary>

На [карте города](town-ru.jpg) буква **A** отмечает пробный путь за усадьбой, **B** — проход от ворот к фонтану, **C** — подъём к вокзалу. На виде сверху перепад высоты легко пропустить.

[Как обойти изгородь](../studies/forest/Passage-RU.jpg). В модели v84 дорожка пересекала кусты и две ели. Когда мы сдвинули деревья, изменился вид из сада. В следующем опыте оставили стволы на месте, провели дорожку за кустами и укоротили нижние ветки одной ели со стороны тропы. Путь до нижней ступени стал длиннее на 88 см. Где в игре расположена калитка, мы ещё выясняем.

[Пять дорог от фонтана](../studies/fountain/fountain-ru.jpg) ведут на улицу, к фабрике, к погрузочной площадке, на вокзал и к усадьбе. В пробной модели между концами мощения на пути к усадьбе 13,95 м. Земля под ними есть, но прямая задевает изгородь. К механизму погрузки проходит полоса шириной 80 см. К дверям фабрики ведёт другой мост. Точки съёмки и пути на плане отмечены отдельно.

[Разбор карты](TOWN.md) · [Опыт с дорожкой](../studies/forest/README.md) · [Замеры у фонтана](../studies/fountain/README.md)

</details>

## Открыть город в Blender

Чтобы увидеть город целиком, выберите сцену **05** для плана или **06** для вида над крышами. Здания общие со сценой **01**.

1. В [релизе v84.2](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84.2) скачайте файл **.blend** (417 МиБ). В архивах Source code лежат инструменты и документация.
2. Откройте файл в Blender 4.3.2 с выключенным автозапуском скриптов. Начните с камеры **067** на крытом мосту. Используйте сцену 01 для города, 02 и 03 для видов 145 и 146, а 04 для вида 179 с хребтом за церковью.
3. Выберите камеру в Outliner, наведите курсор на область 3D-вида и нажмите **Ctrl + Numpad 0**. Для рендера нажмите **F12**.

В основной сцене 58 камер. [Два поворота улицы](https://github.com/zbrvvk/valadilene-workshop/issues/1) пока вынесены в отдельные сцены. Оставьте коллекцию 99 скрытой и включайте только одно положение ворот за раз. Город ещё строится, игрового управления нет.

<details>
<summary>Указатель всех 60 камер и время в прохождении</summary>

Номер ведёт в [общий указатель](VIEWS.md), время — к нужному моменту в [прохождении Ravenlord](https://archive.org/details/PC_Longplay_382_Syberia). Для 57 видов контрольные суммы исходных изображений совпали с архивом прохождения. Это подтверждает выбор кадра. Точность самой модели проверяем отдельно. Для 053 и 067 время примерное, для 187 время пока не подтверждено. На 155 видна [другая лестница](../studies/rail/README.md). Подложек в файле модели нет.

| Камера | Вид | Время | Привязка |
|---|---|---|---|
| [053](VIEWS.md#cam-053) | Гостиница | [00:17:09](https://archive.org/details/PC_Longplay_382_Syberia?t=1029) | примерно |
| [058](VIEWS.md#cam-058) | Главная улица | [00:17:55](https://archive.org/details/PC_Longplay_382_Syberia?t=1075) | точно |
| [059](VIEWS.md#cam-059) | Нотариус | [00:18:57](https://archive.org/details/PC_Longplay_382_Syberia?t=1137) | точно |
| [060](VIEWS.md#cam-060) | Церковная ограда | [01:27:25](https://archive.org/details/PC_Longplay_382_Syberia?t=5245) | точно |
| [061](VIEWS.md#cam-061) | Ворота фабрики | [00:29:33](https://archive.org/details/PC_Longplay_382_Syberia?t=1773) | точно |
| [062](VIEWS.md#cam-062) | Фонтан во дворе | [00:30:31](https://archive.org/details/PC_Longplay_382_Syberia?t=1831) | точно |
| [063](VIEWS.md#cam-063) | Крытая галерея | [00:31:13](https://archive.org/details/PC_Longplay_382_Syberia?t=1873) | точно |
| [064](VIEWS.md#cam-064) | Дорожка от фонтана | [00:30:45](https://archive.org/details/PC_Longplay_382_Syberia?t=1845) | точно |
| [065](VIEWS.md#cam-065) | Подход к фабрике | [00:32:07](https://archive.org/details/PC_Longplay_382_Syberia?t=1927) | точно |
| [066](VIEWS.md#cam-066) | Дверь фабрики | [00:32:21](https://archive.org/details/PC_Longplay_382_Syberia?t=1941) | точно |
| [067](VIEWS.md#cam-067) | Мост | [00:58:07](https://archive.org/details/PC_Longplay_382_Syberia?t=3487) | примерно |
| [068](VIEWS.md#cam-068) | Усадьба | [00:58:25](https://archive.org/details/PC_Longplay_382_Syberia?t=3505) | точно |
| [069](VIEWS.md#cam-069) | Крыльцо усадьбы | [00:58:37](https://archive.org/details/PC_Longplay_382_Syberia?t=3517) | точно |
| [070](VIEWS.md#cam-070) | Зелёный лабиринт | [01:00:15](https://archive.org/details/PC_Longplay_382_Syberia?t=3615) | точно |
| [072](VIEWS.md#cam-072) | Вокзал | [01:42:43](https://archive.org/details/PC_Longplay_382_Syberia?t=6163) | точно |
| [074](VIEWS.md#cam-074) | Вход на вокзал | [01:42:57](https://archive.org/details/PC_Longplay_382_Syberia?t=6177) | точно |
| [075](VIEWS.md#cam-075) | Церковные ступени | [01:27:29](https://archive.org/details/PC_Longplay_382_Syberia?t=5249) | точно |
| [076](VIEWS.md#cam-076) | Кладбище | [01:34:41](https://archive.org/details/PC_Longplay_382_Syberia?t=5681) | точно |
| [077](VIEWS.md#cam-077) | Склеп | [01:33:35](https://archive.org/details/PC_Longplay_382_Syberia?t=5615) | точно |
| [078](VIEWS.md#cam-078) | Склеп сбоку | [01:35:09](https://archive.org/details/PC_Longplay_382_Syberia?t=5709) | точно |
| [079](VIEWS.md#cam-079) | Вход в цех | [00:32:31](https://archive.org/details/PC_Longplay_382_Syberia?t=1951) | точно |
| [087](VIEWS.md#cam-087) | Лесная площадка | [01:15:01](https://archive.org/details/PC_Longplay_382_Syberia?t=4501) | точно |
| [088](VIEWS.md#cam-088) | Подъём в лес | [01:15:09](https://archive.org/details/PC_Longplay_382_Syberia?t=4509) | точно |
| [089](VIEWS.md#cam-089) | Мостки | [01:15:33](https://archive.org/details/PC_Longplay_382_Syberia?t=4533) | точно |
| [090](VIEWS.md#cam-090) | Лодка у берега | [01:15:47](https://archive.org/details/PC_Longplay_382_Syberia?t=4547) | точно |
| [091](VIEWS.md#cam-091) | Вход в пещеру | [01:22:09](https://archive.org/details/PC_Longplay_382_Syberia?t=4929) | точно |
| [098](VIEWS.md#cam-098) | Перрон | [01:43:05](https://archive.org/details/PC_Longplay_382_Syberia?t=6185) | точно |
| [101](VIEWS.md#cam-101) | Уличный мост | [01:14:51](https://archive.org/details/PC_Longplay_382_Syberia?t=4491) | точно |
| [102](VIEWS.md#cam-102) | Дорога у моста | [01:26:49](https://archive.org/details/PC_Longplay_382_Syberia?t=5209) | точно |
| [103](VIEWS.md#cam-103) | Мастерская | [00:40:01](https://archive.org/details/PC_Longplay_382_Syberia?t=2401) | точно |
| [104](VIEWS.md#cam-104) | Мастерская сверху | [00:38:21](https://archive.org/details/PC_Longplay_382_Syberia?t=2301) | точно |
| [105](VIEWS.md#cam-105) | Дверь лифта | [01:32:07](https://archive.org/details/PC_Longplay_382_Syberia?t=5527) | точно |
| [109](VIEWS.md#cam-109) | Плотина | [01:16:53](https://archive.org/details/PC_Longplay_382_Syberia?t=4613) | точно |
| [110](VIEWS.md#cam-110) | Подъём к плотине | [01:16:49](https://archive.org/details/PC_Longplay_382_Syberia?t=4609) | точно |
| [145](VIEWS.md#cam-145) | Поворот улицы 145 | [01:14:15](https://archive.org/details/PC_Longplay_382_Syberia?t=4455) | точно |
| [146](VIEWS.md#cam-146) | Поворот улицы 146 | [00:17:21](https://archive.org/details/PC_Longplay_382_Syberia?t=1041) | точно |
| [148](VIEWS.md#cam-148) | На лесном склоне | [01:15:15](https://archive.org/details/PC_Longplay_382_Syberia?t=4515) | точно |
| [149](VIEWS.md#cam-149) | Дальний берег | [01:16:05](https://archive.org/details/PC_Longplay_382_Syberia?t=4565) | точно |
| [150](VIEWS.md#cam-150) | Тропа к гроту | [01:21:55](https://archive.org/details/PC_Longplay_382_Syberia?t=4915) | точно |
| [152](VIEWS.md#cam-152) | Аллея кладбища | [01:33:29](https://archive.org/details/PC_Longplay_382_Syberia?t=5609) | точно |
| [153](VIEWS.md#cam-153) | Боковая стена церкви | [01:28:17](https://archive.org/details/PC_Longplay_382_Syberia?t=5297) | точно |
| [155](VIEWS.md#cam-155) | Лестница над путями | [01:51:55](https://archive.org/details/PC_Longplay_382_Syberia?t=6715) | точно |
| [157](VIEWS.md#cam-157) | Вход в лабиринт | [00:58:59](https://archive.org/details/PC_Longplay_382_Syberia?t=3539) | точно |
| [158](VIEWS.md#cam-158) | Развилка живых изгородей | [01:00:11](https://archive.org/details/PC_Longplay_382_Syberia?t=3611) | точно |
| [163](VIEWS.md#cam-163) | С дороги к церкви | [01:27:17](https://archive.org/details/PC_Longplay_382_Syberia?t=5237) | точно |
| [164](VIEWS.md#cam-164) | Верх колокольни | [01:33:19](https://archive.org/details/PC_Longplay_382_Syberia?t=5599) | точно |
| [168](VIEWS.md#cam-168) | Мансардное окно | [01:01:59](https://archive.org/details/PC_Longplay_382_Syberia?t=3719) | точно |
| [169](VIEWS.md#cam-169) | Верхняя галерея | [00:33:49](https://archive.org/details/PC_Longplay_382_Syberia?t=2029) | точно |
| [173](VIEWS.md#cam-173) | Подход к мосту | [01:26:45](https://archive.org/details/PC_Longplay_382_Syberia?t=5205) | точно |
| [175](VIEWS.md#cam-175) | Над колокольней | [01:32:39](https://archive.org/details/PC_Longplay_382_Syberia?t=5559) | точно |
| [176](VIEWS.md#cam-176) | Под переходом | [01:51:33](https://archive.org/details/PC_Longplay_382_Syberia?t=6693) | точно |
| [179](VIEWS.md#cam-179) | Подъём к церкви | [01:27:07](https://archive.org/details/PC_Longplay_382_Syberia?t=5227) | точно |
| [180](VIEWS.md#cam-180) | У стены сада | [00:58:43](https://archive.org/details/PC_Longplay_382_Syberia?t=3523) | точно |
| [181](VIEWS.md#cam-181) | Ветвь лабиринта | [00:59:13](https://archive.org/details/PC_Longplay_382_Syberia?t=3553) | точно |
| [182](VIEWS.md#cam-182) | У скульптуры | [01:00:55](https://archive.org/details/PC_Longplay_382_Syberia?t=3655) | точно |
| [183](VIEWS.md#cam-183) | Боковой сад усадьбы | [00:58:47](https://archive.org/details/PC_Longplay_382_Syberia?t=3527) | точно |
| [184](VIEWS.md#cam-184) | Лестница у стены | [01:01:27](https://archive.org/details/PC_Longplay_382_Syberia?t=3687) | точно |
| [185](VIEWS.md#cam-185) | Ворота приоткрыты | [00:30:17](https://archive.org/details/PC_Longplay_382_Syberia?t=1817) | точно |
| [186](VIEWS.md#cam-186) | За воротами | [00:30:21](https://archive.org/details/PC_Longplay_382_Syberia?t=1821) | точно |
| [187](VIEWS.md#cam-187) | У задних ступеней локомотива | — | ищем ракурс |

</details>

<details>
<summary>Как предложить правку</summary>

1. В [Issues](https://github.com/zbrvvk/valadilene-workshop/issues/new/choose) укажите камеру, деталь, версию игры, ссылку и время. Отделите наблюдение от догадки.
2. Для правок в Blender возьмите v84.2. Укажите точное имя объекта и соседние ракурсы, которые вы проверили. Для нового элемента подойдёт ссылка на собственную отдельную геометрию с указанием происхождения, единиц, авторства и условий использования.
3. Для небольшого перемещения можно отправить [JSON по образцу](example.json). Задайте разницу по осям Location относительно родителя в миллиметрах, до 500 мм в каждую сторону по каждой оси. Предложения проверяют на отдельной копии. Другие изменения опишите в Issue.
4. Не прикладывайте весь город, кадры игры, извлечённые ресурсы, скрипты, драйверы и личные данные. Укажите, где использовали ИИ. Ваш вклад может проверяться с помощью ИИ.

</details>

[Участие](../CONTRIBUTING.md) · [Проверки сборки](BUILD.md) · [Авторы и права](../RIGHTS.md)

Независимый некоммерческий фанатский проект. В моделировании и проверках участвует ИИ. Разрешение Microids не получено. Открытой лицензии на облик города и модель нет.

[English](../README.md) · [Deutsch](DE.md) · [Français](FR.md)
