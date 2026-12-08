# Unterscheidbare FZ1-Gebäude

[Vorher bei 64 px](baseline-64.png) · [Neue Grafiken](updated-64.png) · [Koloniekarte bei Tag und Nacht](fieldcell-64.png)

Die imperiale Versorgungskuppel und der imperiale Raumbahnhof hatten fast denselben Grundriss. Der Raumbahnhof trägt jetzt zwei markierte Landeflächen, die Versorgungskuppel eine große Kuppel. Die beiden imperialen Modulfabriken haben jetzt unterschiedliche Baukörper. Der Außenposten bleibt nach dem Vergleich der kompakte Kommandobau. Die Rebellenvarianten dieser Gruppen hatten bereits eigene, erkennbare Grundformen.

Der aktuelle Wohnring bleibt bei beiden Fraktionen erhalten. Er unterscheidet sich bei 64 px von den Einzelblöcken des Wohnkomplexes und zeigt die größere Kapazität von 210 gegenüber 84. Forschungszentrum II des Galaktischen Imperiums und Forschungszentrum I der Rebellenallianz erhalten langgestreckte Laborbaukörper. Sie übernehmen keine Wohnformen oder Versorgungskuppeln.

Die sechs überarbeiteten Familien erhalten jeweils Standard- und Tiefwassermotive. Der Außenposten behält seine bestehenden Wassermotive. Die neuen Nachtbilder verwenden die Alpha-Maske der Tagbilder und die bestehende FZ1-Lichtkorrektur. Die Form bleibt dadurch pixelgleich. Der Export enthält keine separat generierten Nachtlichtquellen.

`sources.json` enthält die exakten GPT-Image-2-Prompts, Fraktionsreferenzen, Quelldateien und gewählten Bildzellen. `export.py` exportiert die 512px-Master und 256px-Runtime-Dateien und prüft freie Zellränder, Transparenz und Tag-Nacht-Alpha. Die bestehende Terrain-Registry aktiviert die Ersatzpfade und prüft die Dateihashes. Die Zuordnung läuft weiterhin über den ursprünglichen Grafikschlüssel der Familie.

Die Browserprüfung lädt zwölf neue Paare und drei Nachbarmotive über die echte FieldCell in Normal-, Baustellen-, Inaktiv-, Beschädigt- und Adminzustand. Die 24 ausgetauschten PNG-Dateien belegen zusammen 1.586.091 statt 1.686.859 Byte. Die Zahl der Bilddateien bleibt gleich. Das ist ein Vergleich der Asset-Dateien, keine Messung der Ladezeit.
