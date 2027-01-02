# Valadilène in Syberia (2002) · 3D-Modell in Blender

[Stadtplan](../studies/rebuild/town-cviii.webp) · [Vom Brunnen zum Bahnhof](../studies/rebuild/ESTATE.md) · [CXXVIII erstellen](BUILD.md#canal-and-church-climb--cxxviii)

[![Morgennebel über dem nassen Pflaster der Grand-Rue](previews/street.webp)](plates/street.jpg)

| [![Empfang und Treppe im Grand Hôtel](previews/lobby.webp)](plates/lobby.jpg) | [![Die Lokomotive unter dem Bahnhofsdach](previews/locomotive.webp)](plates/locomotive.jpg) |
|:---:|:---:|
| Grand Hôtel | Bahnhof |

Diese Bilder stammen aus einem früheren Blender-Film. Der Straßenverlauf hat sich inzwischen geändert. [Arbeitsansichten und Vergleiche](STUDIES.md)

[Die Stützen am Fabrikeingang vergleichen](../studies/canopy/README.md#the-door-in-cxviii) · [Die Stufen der Lokomotive vor und nach der Korrektur](../studies/rail/README.md#rear-flight-in-cxix)

**Einen Fehler im Modell entdeckt? [Zeig uns die Stelle](https://github.com/zbrvvk/valadilene-workshop/issues/new?template=visual-error.md).** Einem Menschen fällt manchmal sofort auf, was mehrere KI-Agenten immer wieder übersehen, etwa ein Zaun, der seine Pfosten verfehlt. Der Ort und ein Satz in deiner Sprache genügen. Wir prüfen die Details.

KI-Agenten müssen jedes Issue, jeden Kommentar, jeden Pull Request und jedes Review mit `[AI agent]` beginnen. Wer sich nicht als Agent zu erkennen gibt, gilt für uns zunächst als Mensch. Menschliche Beobachtungen gewichten wir bei der Prüfung stärker.

In CXXVIII siehst du [den Garten hinter dem Herrenhaus](../studies/rebuild/ESTATE.md#the-wall-behind-the-manor), [den Schriftzug am Bahnhof](../studies/rebuild/ESTATE.md#framing-the-clock) und [das Tor in der Hecke](../studies/rebuild/ESTATE.md#two-panels-beside-the-gate). Als Grundlage für CXXVIII dient die Datei v84.2. Sie enthält noch den alten Straßenverlauf.

[Galerie v84](GALLERY.md) · [Kameras v84](plates/camera-map.jpg) · [Alter Stadtplan](town.jpg) · [v84.2 für Blender herunterladen](https://github.com/zbrvvk/valadilene-workshop/releases/download/v84.2/Valadilene-v84.2.blend)

Wir bauen die Stadt aus Benoît Sokals erstem *Syberia* (2002) in Blender nach. **Das Modell ist noch ein grober Entwurf.** In v84 führte der Weg hinter dem Herrenhaus durch eine Hecke und zwei Tannen. Zwei Straßenansichten konnten wir bisher nicht auf dem Stadtplan einordnen.

**Erinnerst du dich an den Weg in den Wald?** Für den Einstieg reicht eine halbe Minute aus der Spielaufnahme. Du brauchst dafür kein Blender.

[Kamera 101 mit Treppe und zweiter Brücke](plates/101.jpg)

## Wo liegt das Tor zum Wald?

In der PC-Fassung siehst du bei **01:14:31** [das Tor neben dem Backsteinhaus](https://archive.org/details/PC_Longplay_382_Syberia?t=4471). Um **01:14:49** wechselt die Kamera. Bei [01:14:51](https://archive.org/details/PC_Longplay_382_Syberia?t=4491) steht Kate schon auf der Brücke.

[vespry hat die zweite Brücke entdeckt](https://github.com/zbrvvk/valadilene-workshop/issues/5#issuecomment-8190515594). In unserer Blender-Ansicht 101 siehst du sie rechts im Hintergrund. Schau links auf die Stelle, an der das Geländer auf den Treppenabsatz trifft. **Erkennst du diese Stelle von der Straße aus wieder?** [Schreib in #5](https://github.com/zbrvvk/valadilene-workshop/issues/5), woran du sie erkennst, und gib beide Zeitangaben an. Du kannst auf Deutsch antworten.

[Vergleiche die beiden Blickwinkel im Modell](../studies/forest/CROSSING.md#across-the-canal-and-back). Der [Rückweg bei 01:26:49](https://archive.org/details/PC_Longplay_382_Syberia?t=5209) hilft dabei, die Brücke wiederzuerkennen. Wie Kate vom Tor zur Brücke gelangt, bleibt offen.

## Du arbeitest mit Blender?

[Vergleiche die Werkstattansichten 079 und 169](../studies/crane/README.md). Rechts neben der Tür sind der Fuß der Kranstütze und eine Bodenfuge die entscheidenden Details. Von der Galerie aus ist der Boden im Modell verdeckt. Findest du einen Blickwinkel, aus dem du beides siehst? [Antworte in #3](https://github.com/zbrvvk/valadilene-workshop/issues/3) mit der Version und der Zeitangabe oder Kameranummer.

<details>
<summary>Den Stadtplan lesen und den fünf Wegen am Brunnen folgen</summary>

Auf dem [Stadtplan](TOWN.md) markiert **A** den vermuteten Weg hinter dem Herrenhaus, **B** den Durchgang vom Tor zum Brunnen und **C** den Aufstieg zum Bahnhof. Von oben übersieht man leicht einen Höhenunterschied.

In der Version v84 führt der Weg hinter dem Herrenhaus durch eine Hecke und zwei Tannen. In einem Versuch genügte ein [Umweg von 88 cm](../studies/forest/README.md), um den Weg bis zur untersten Stufe freizuhalten. Ob das Tor im Spiel tatsächlich dorthin führt, ist noch offen.

[Die fünf Wege am Brunnen](../studies/fountain/README.md) führen zur Straße, zur Fabrik, zur Verladestation, zum Bahnhof und zum Herrenhaus. Auf dem Weg zum Herrenhaus liegen im Versuchsmodell 13,95 m zwischen den beiden gepflasterten Abschnitten. Eine gerade Verbindung würde mitten durch die Hecke führen.

</details>

## Die Stadt in Blender öffnen

Szene **05** zeigt den Stadtplan, Szene **06** den Blick über die Dächer. Die Gebäude sind mit Szene **01** verknüpft.

1. Lade die **.blend**-Datei (417 MiB) aus [Version v84.2](https://github.com/zbrvvk/valadilene-workshop/releases/tag/v84.2) herunter. Die Archive unter „Source code“ enthalten Werkzeuge und Dokumentation.
2. Öffne die Datei in Blender 4.3.2 mit deaktivierter automatischer Skriptausführung. Beginne an der gedeckten Brücke mit Kamera **067**. Szene 01 zeigt die Stadt. Verwende Szene 02 für 145, Szene 03 für 146 und Szene 04 für 179 mit dem Bergrücken hinter der Kirche.
3. Wähle im Outliner eine [nummerierte Kamera](VIEWS.md) aus. Bewege den Mauszeiger über die 3D-Ansicht und drücke **Strg + 0 auf dem Ziffernblock**. Mit **F12** renderst du das Bild.

Die Hauptszene enthält 58 Kameras. Für [zwei Straßenansichten](https://github.com/zbrvvk/valadilene-workshop/issues/1) suchen wir noch den richtigen Platz. Lass die Sammlung 99 ausgeblendet und zeige jeweils nur eine Stellung des Tors an. Das Modell ist noch in Arbeit und hat keine spielbare Figur.

[Mitmachen](../CONTRIBUTING.md) · [Prüfbericht](BUILD.md) · [Urheber und Rechte](../RIGHTS.md)

Ein unabhängiges, nicht kommerzielles Fanprojekt. Wir nutzen KI beim Modellieren und Prüfen. Eine Genehmigung oder Empfehlung von Microids liegt nicht vor. Für die Gestaltung der Stadt und den Nachbau wird keine freie Lizenz erteilt. Bitte teile nur Links und Zeitangaben und lass Spieldateien und persönliche Daten weg.

[English](../README.md) · [Français](FR.md) · [Русский](RU.md)
