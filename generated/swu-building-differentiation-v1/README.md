# Unterscheidbare FZ1-Gebäude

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
