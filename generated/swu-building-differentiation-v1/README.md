# Unterscheidbare FZ1-Gebäude

## Stadtkomplex, Cortosis-Mine und ähnliche Funktionsgebäude

Korrektur vom 2026-12-09 mit Dateiversion `review-v2`. Die kompakten Stadtkomplex- und Minenfassungen verwenden `review-v2-compact`.

| Familie | Gestaltung | Varianten |
| --- | --- | --- |
| Stadtkomplex `15010100`, `15010300` | Große verbundene Wohnkörper mit dominantem Zentraldach, wenigen Dachdetails und kompaktem Grundriss. | Standard und Tiefwasser |
| Cortosis-Mine, Grafikschlüssel `SEC1L`, sechs IDs | Großer Förderschacht in steiler Draufsicht mit dicht angeschlossener Aufbereitung und kurzem Fördermodul. | Standard und Tiefwasser |
| Rebellen-Protonentorpedo-Fabrik `81990100` | Einzelne Montagebucht mit drei großen sichtbaren Torpedokörpern und asymmetrischem Serviceflügel. | Standard und Tiefwasser |
| Imperiales Gezeitenkraftwerk `31020300`, `31020332` | Geschlossenes Turbinenhaus mit breitem Einlass, Auslass und Generatoranbau. | Standard, Wasser und Tiefwasser |

Die neun Tag-/Nachtpaare verwenden die bestehende Familienzuordnung. Stadtkomplex und Mine behalten ihre gemeinsamen Grafiken für beide Fraktionen. Waffenmodulfertigung und Strömungsturbinen bleiben die Vergleichsmotive. Die generischen Geländeansichten dienen der Kompositionsprüfung und ändern keine Feldfreigaben.

[Vorher und nachher bei 64 px](review-v2-comparison-64.png) · [Neue Motive](review-v2-after-64.png) · [Vergleich auf Kartenfeldern mit Nachbarn](fieldcell-review-v2-neighbours.png) · [Quellen, exakte Prompts und GPT-Image-2-MCP-Metadaten](review-v2-sources.json).

Die ursprünglichen Bilder und Generierungsquellen bleiben erhalten. Verworfene Entwürfe stehen als Archiv in `sources.json`. Der vorhandene Export und die Terrain-Registry erzeugen die Runtime-Dateien und ihre Zuordnungen. `python3 assets/generated/swu-building-differentiation-v1/verify-review-v2.py` prüft alle neun Paare bei 256 und 512 px, Dateihashes, transparente Außenränder, Magentareste und identische Tag-/Nachtformen. Der vorhandene Browserlauf wählt `buildingArtVersion = 'review-v2'` und prüft fünf FieldCell-Zustände.

Alle 90 gezielten Resolver-, Inventar- und Geländetests sowie Typecheck sind bestanden. Nach der kompakten Überarbeitung wurden die vier Inventartests, alle neun PNG-Paare und die fünf FieldCell-Zustände erneut geprüft. Der Browserlauf erfasst auch die `review-v2-compact`-Dateien. Die Kartenansicht vergleicht 15 Gebäude bei Tag und Nacht. Genau neun Grafikvarianten ändern sich; die übrigen 340 Ersatzzuordnungen und die Auswahl der Wasseransicht bleiben erhalten. [Prüfergebnisse](review-v2-checks.json) · [PNG-Prüfung](review-v2-verification.json) · [Browserprüfung](review-v2-browser-checks.txt). Kein vollständiger Build.

## Aurodium-Presse

Korrektur vom 2026-12-09 nach Rückmeldung zur Verwechslung mit der Antriebsmodulfertigung. Die Presse verwendet einen einzelnen kompakten Pressenrahmen, vier Druckzylinder, eine sichtbare Druckplatte und goldfarbene Aurodium-Barren. Die zwei langen Hallen entfallen. Die Antriebsmodulfertigung und ihre Ausbaufolge bleiben erhalten.

Beide Fraktionen erhalten Standard und Tiefwasser bei Tag und Nacht, zusammen vier Bildpaare mit Dateiversion `press-v2`. [Kartenvergleich mit Antriebsgebäuden](fieldcell-press-v2-neighbours.png) · [Tag und Nacht](fieldcell-press-v2-1.png) · [Quellen und Prompts](press-v2-sources.json) · [PNG-Prüfung](press-v2-verification.json).

Alle 88 gezielten Resolver-, Inventar- und Geländetests sind bestanden. Die vier neuen Paare sind in fünf FieldCell-Zuständen geprüft. Die PNG-Prüfung der 32 Bildpaare der vorigen Serie besteht ebenfalls. Im Browserprüfskript wählt `const buildingArtVersion = "press-v2";` ausschließlich diese Korrektur.

## Labor-, Raumhafen- und Wohnserie v2

Stand 2026-12-09. 32 neue Bildpaare sind aktiv: Forschungszentren I–III, Raumhafen, Versorgungskuppel, Wohnkomplex, Siedlung und Versorgungslager. Beide Fraktionen erhalten Standard- und Tiefwassermotive bei Tag und Nacht.

Die Forschungsfolge zeigt einen wachsenden Laborverbund mit wissenschaftlichem Experimentierkern. Der Raumhafen hat zwei Hangars und Andocktechnik. Die Versorgungskuppel übernimmt die Kuppelarchitektur der Habitatkuppel. Wohnanlagen zeigen größere verbundene Baukörper. Ihre Höfe und alle Außenflächen des Versorgungslagers bleiben transparent.

[Vorher bei 64 px](refresh-v2-before-64.png) · [Nachher bei 64 px](refresh-v2-after-64.png) · Kartenprüfung [1](fieldcell-v2-1.png), [2](fieldcell-v2-2.png), [3](fieldcell-v2-3.png) · [Vergleich mit unveränderten Nachbarn](fieldcell-v2-neighbours.png).

Die Originalquellen bleiben erhalten. `refresh-v2-sources.json` enthält die exakten Prompts, Fraktionsreferenzen und Bildzellen. Das optionale `prefix` in `exports.json` benennt versionierte Dateien; die logische Familien- und Gelände-ID bleibt gleich.

`python3 assets/generated/swu-building-differentiation-v1/verify-refresh-v2.py` prüft die vollständige 32-Paar-Matrix, Dateihashes, Bildgrößen, transparente Außenränder und Siedlungshöfe, Magentareste und identische Tag-Nacht-Alpha. [PNG-Prüfbericht](refresh-v2-verification.json).

Der bestehende Browserlauf prüft die echte FieldCell in Normal-, Baustellen-, Inaktiv-, Beschädigt- und Adminzustand. Für diese Serie wird `const buildingArtVersion = "v2";` vor das Skript gesetzt. Ohne diese Variable prüft das Skript den gesamten aktiven Bestand. Eine leere Auswahl ist ein Fehler.

```sh
python3 -c 'from pathlib import Path; print("const buildingArtVersion = \"v2\";"); print(Path("assets/generated/swu-building-differentiation-v1/dev-browser-check.js").read_text())' | DEV_BROWSER_HOME=/private/tmp/swu-building-v2-browser dev-browser --headless -b swu-building-v2 -t 60
```

Alle 1.378 Frontend-Tests, Typecheck und Build sind bestanden. Die PNG- und Browserprüfungen sind grün. [Gesammelte Prüfergebnisse](refresh-v2-checks.json).

## Erste Korrekturrunde

[Vorher bei 64 px](baseline-64.png) · [Neue Grafiken](updated-64.png) · [Koloniekarte bei Tag und Nacht](fieldcell-64.png)

Die imperiale Versorgungskuppel und der imperiale Raumbahnhof hatten fast denselben Grundriss. Der Raumbahnhof trägt jetzt zwei markierte Landeflächen, die Versorgungskuppel eine große Kuppel. Die beiden imperialen Modulfabriken haben jetzt unterschiedliche Baukörper. Der Außenposten bleibt nach dem Vergleich der kompakte Kommandobau. Die Rebellenvarianten dieser Gruppen hatten bereits eigene, erkennbare Grundformen.

Der aktuelle Wohnring bleibt bei beiden Fraktionen erhalten. Er unterscheidet sich bei 64 px von den Einzelblöcken des Wohnkomplexes und zeigt die größere Kapazität von 210 gegenüber 84. Forschungszentrum II des Galaktischen Imperiums und Forschungszentrum I der Rebellenallianz erhalten langgestreckte Laborbaukörper. Sie übernehmen keine Wohnformen oder Versorgungskuppeln.

Die sieben überarbeiteten Familien erhalten jeweils Standard- und Tiefwassermotive. Das Außencamp zeigt größere, kompakt angeordnete Zelte um das Lagerfeuer. Im Tiefwasser übernehmen fünf Druckkapseln den gleichen Grundriss. Der Außenposten behält seine bestehenden Wassermotive. Die neuen Nachtbilder verwenden die Alpha-Maske der Tagbilder und die bestehende FZ1-Lichtkorrektur. Die Form bleibt dadurch pixelgleich. Der Export enthält keine separat generierten Nachtlichtquellen.

`sources.json` enthält die exakten GPT-Image-2-Prompts, Fraktionsreferenzen, Quelldateien und gewählten Bildzellen. `export.py` exportiert die 512px-Master und 256px-Runtime-Dateien und prüft freie Zellränder, Transparenz und Tag-Nacht-Alpha. Die bestehende Terrain-Registry aktiviert die Ersatzpfade und prüft die Dateihashes. Die Zuordnung läuft weiterhin über den ursprünglichen Grafikschlüssel der Familie.

Die Browserprüfung lädt vierzehn neue Paare und drei Nachbarmotive über die echte FieldCell in Normal-, Baustellen-, Inaktiv-, Beschädigt- und Adminzustand.

## Vorgabe für kommende Gebäudegrafiken

Verwende eine orthografische Kamera rund 80° über der Bodenebene, also 10° von der Senkrechten. Richte den Grundriss am Kartenraster aus. Dachflächen dominieren; Fassaden bleiben schmale Streifen. Verwende diese Kamera für beide Fraktionen, alle Geländevarianten sowie Tag und Nacht. Vergleiche jeden Export bei 64 × 64 px mit zwei freigegebenen Gebäuden auf einer echten Kartenkachel. Vergrößere die tragenden Formen kleiner Anlagen und rücke sie zusammen. Schatten und Fundamente zählen nicht zur Motivgröße.

Die korrigierten Bildbögen verwenden die freigegebenen steilen Fraktionsreferenzen. Die früheren Bildbögen und Prompts sind in `sources.json` als Archiv markiert. [Außencamp vor der Korrektur](camp-before-64.png) · [Korrigierte Kartenansicht](fieldcell-64.png).

## Erneuerung des älteren Bestands

Alle 318 im Bestandsaudit markierten Bildpaare sind neu erzeugt und aktiv. Die Überarbeitung umfasst unter anderem Außenposten, Raumhäfen, Forschungszentren, Fischgründe, Schießstände, Modulfabriken sowie Energie- und Bergbauanlagen. In der Prüfliste stehen pro Bildschlüssel die freigegebene Variante und der Status.

Der Export prüft Rand, Transparenz und identische Tag-Nacht-Alpha. Die Zuordnungsprüfung gleicht die Dateien mit ihren SHA-256-Werten ab. Der abschließende Browserlauf prüft alle 332 aktiven Ersatzpaare aus diesem Paket in Normal-, Baustellen-, Inaktiv-, Beschädigt- und Adminzustand. Die Kartenansichten liegen in `fieldcell-audit-1.png` bis `fieldcell-audit-23.png`.
