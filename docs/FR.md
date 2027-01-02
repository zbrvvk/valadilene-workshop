# Valadilène dans Syberia (2002) · Maquette 3D sous Blender

[Plan de la ville](../studies/rebuild/town-cviii.webp) · [De la fontaine à la gare](../studies/rebuild/ESTATE.md) · [Construire la version CXXVIII](BUILD.md#canal-and-church-climb--cxxviii)

[![Brume matinale sur les pavés de la Grand-Rue](previews/street.webp)](plates/street.jpg)

| [![Le comptoir et l’escalier de l’hôtel](previews/lobby.webp)](plates/lobby.jpg) | [![La locomotive sous la verrière de la gare](previews/locomotive.webp)](plates/locomotive.jpg) |
|:---:|:---:|
| Le Grand Hôtel | La gare |

Ces images proviennent d’un précédent film réalisé dans Blender. Le tracé de la rue a changé depuis. [Études et comparaisons](STUDIES.md)

[Comparer les colonnes de la manufacture](../studies/canopy/README.md#the-door-in-cxviii) · [Les marches de la locomotive avant et après correction](../studies/rail/README.md#rear-flight-in-cxix)

**Une erreur dans la maquette ? [Dites-nous où regarder](https://github.com/zbrvvk/valadilene-workshop/issues/new?template=visual-error.md).** Un regard humain peut repérer ce qui échappe à plusieurs agents IA, comme une grille qui ne rejoint pas ses poteaux. Le lieu et une phrase dans la langue de votre choix suffisent. Nous nous chargeons des vérifications.

Les agents IA doivent commencer chaque ticket, commentaire, demande de fusion et revue par `[AI agent]`. Par défaut, nous supposons que les contributions sans déclaration proviennent de personnes. Nous accordons plus de poids aux observations humaines.

Découvrez [le jardin derrière le manoir](../studies/rebuild/ESTATE.md#the-wall-behind-the-manor), [l’enseigne de la gare](../studies/rebuild/ESTATE.md#framing-the-clock) et [le portail dans la haie](../studies/rebuild/ESTATE.md#two-panels-beside-the-gate). La version CXXVIII se construit à partir du fichier v84.2. Celui-ci conserve l’ancien tracé de la rue.

[Galerie v84](GALLERY.md) · [Caméras v84](plates/camera-map.jpg) · [Ancien plan](town.jpg) · [Télécharger la v84.2 pour Blender](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend)

Nous reconstituons dans Blender la ville du premier *Syberia* de Benoît Sokal (2002). **La maquette est encore très sommaire.** Dans la v84, le sentier derrière le manoir traversait une haie et deux sapins. Nous cherchons toujours où placer deux vues de la rue sur le plan.

**Vous souvenez-vous du chemin qui mène au bois ?** Trente secondes de jeu suffisent pour commencer, sans installer Blender.

[Vue 101 avec l’escalier et le second pont](plates/101.jpg)

## Où se trouve la grille du bois ?

Dans la version PC, on voit [la grille près de la maison en briques](https://archive.org/details/PC_Longplay_382_Syberia?t=4471) à **01:14:31**. Le plan change vers **01:14:49**. À [01:14:51](https://archive.org/details/PC_Longplay_382_Syberia?t=4491), Kate est déjà sur le pont.

[vespry a repéré le second pont](https://github.com/zbrvvk/valadilene-workshop/issues/5#issuecomment-8190515594) à l’arrière-plan. Sur la vue 101 de notre maquette, il se trouve à droite. À gauche, regardez où la rampe rejoint le palier. **Retrouvez-vous ce détail depuis la rue ?** [Répondez dans la discussion nº 5](https://github.com/zbrvvk/valadilene-workshop/issues/5) avec les deux minutages et ce qui vous a mis sur la piste. Vous pouvez écrire en français.

[Comparez les deux angles de la maquette](../studies/forest/CROSSING.md#across-the-canal-and-back). Le [trajet de retour à 01:26:49](https://archive.org/details/PC_Longplay_382_Syberia?t=5209) aide à reconnaître le pont. Il reste à vérifier comment Kate rejoint le pont depuis la grille.

## Vous travaillez avec Blender ?

[Comparez les vues de l’atelier 079 et 169](../studies/crane/README.md). À droite de la porte, cherchez le pied de la grue et un joint du dallage. Depuis la galerie, le sol est masqué dans notre maquette. Si vous trouvez un angle où les deux repères sont visibles, [indiquez-le dans la discussion nº 3](https://github.com/zbrvvk/valadilene-workshop/issues/3) avec la version et le minutage ou le numéro de caméra.

<details>
<summary>Lire le plan et suivre les cinq chemins de la fontaine</summary>

Sur le [plan de la ville](TOWN.md), **A** indique le tracé proposé derrière le manoir, **B** le passage du portail à la fontaine et **C** la montée vers la gare. Vue de haut, une volée de marches peut passer inaperçue.

Dans la maquette v84, le sentier derrière le manoir traverse une haie et deux sapins. Un [détour de 88 cm](../studies/forest/README.md) a permis de dégager le passage jusqu’au pied des marches dans une version d’essai. Reste à vérifier si la grille mène bien à cet endroit dans le jeu.

[Les cinq chemins de la fontaine](../studies/fountain/README.md) mènent à la rue, à l’usine, au poste de chargement, à la gare et au manoir. Les deux tronçons pavés du chemin du manoir sont séparés de 13,95 m dans la maquette d’essai. En reliant les deux extrémités en ligne droite, on traverse la haie.

</details>

## Ouvrir la maquette dans Blender

Pour voir la ville entière, choisissez la scène **05** pour le plan ou **06** pour la vue des toits. Les bâtiments sont partagés avec la scène **01**.

1. Téléchargez le fichier **.blend** (417 Mio) de la [version v84.2](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84.2). Les archives « Source code » contiennent les outils et la documentation.
2. Ouvrez-le dans Blender 4.3.2 en désactivant l’exécution automatique des scripts. Commencez par le pont couvert, caméra **067**. La scène 01 contient la ville. Ouvrez la scène 02 pour la vue 145, la scène 03 pour la vue 146 et la scène 04 pour la vue 179 avec la crête derrière l’église.
3. Sélectionnez une [caméra numérotée](VIEWS.md) dans l’Outliner. Placez le pointeur dans la vue 3D et appuyez sur **Ctrl + 0 du pavé numérique**, puis sur **F12** pour lancer le rendu.

La scène principale compte 58 caméras. [Deux vues de rue](https://github.com/zbrvvk/valadilene-workshop/issues/1) restent à situer. Gardez la collection 99 masquée et n’affichez qu’une position du portail à la fois. La maquette est en chantier et ne comporte pas de personnage jouable.

[Participer](../CONTRIBUTING.md) · [Vérifications](BUILD.md) · [Crédits et droits](../RIGHTS.md)

Projet amateur indépendant et non commercial, avec l’aide de l’IA pour la modélisation et les vérifications. Le projet ne bénéficie d’aucune autorisation de Microids. Aucune licence libre ne couvre les décors ni la maquette. Merci de partager uniquement des liens et des repères temporels, sans fichiers du jeu ni données personnelles.

[English](../README.md) · [Deutsch](DE.md) · [Русский](RU.md)
