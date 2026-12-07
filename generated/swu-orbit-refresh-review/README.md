# Orbitgebäude: Prüfung und Korrekturen

Geprüft am 2026-12-07 anhand der Sitzung `01a24ff6-5a13-7671-bfc9-0932db51e854` und der aktuellen Spieldaten.

Die Auswahl umfasst alle 30 Gebäude-IDs mit `allowedFieldTypes: orbit` in `game-data/data/buildings/stu-buildings.yaml`. Diese IDs verwenden 24 Motive. Elf Motive für 14 IDs waren durch Fundamente, Bodeneingänge, Standfüße oder geschlossene Landeflächen unpassend. Ihre 22 Tag- und Nachtgrafiken sind im lokalen Runtimebestand ersetzt.

[Korrekturen bei 64 × 64 px](orbit-corrections-64.png) · [Alle Orbitmotive bei 64 × 64 px](orbit-all-64.png) · [Befund je Motiv und Gebäude-ID](audit.json).

Die übrigen 13 Motive passen bereits zum Orbit. Die beiden Jägerwerften verwenden passende ältere Grafiken. Ihr bestehender Resolver verwendet dieselbe Grafik bei Tag und Nacht.

## Quellen und Export

Die Korrekturen wurden mit dem `gpt-image-2`-MCP erzeugt. Jeder Aufruf verwendet genau eine bestehende Gebäudegrafik als Referenz. Orbitmotive erhalten eigene Bildbögen. Die Magenta-Freistellfläche wird nach der Generierung entfernt.

- [Exakte Prompts, Referenzen und Generierungsmetadaten](generation.json). Verworfene Erstfassungen bleiben als Quellen erhalten. Das Rebellenlabor hat eine separate Nachtkorrektur. Die Ionenbatterie hat einen zweiten, breiteren Entwurf für die Erkennbarkeit bei 64 px.
- `before/` enthält die bisherigen Grafiken. `sprites/` enthält die finalen 256 × 256 px RGBA-PNGs. `masters/` enthält die 512 × 512 px Master.
- [Exportprüfung](export-verification.json) dokumentiert den gemeinsamen Ausschnitt, die Verschiebung der Nachtfassung und die Silhouettenübereinstimmung. Die längste sichtbare Motivkante entspricht der vorherigen Tagesgrafik. Beide Zustände verwenden denselben Maßstab.
- [Runtimepfade und Prüfsummen](installed.json) dokumentieren die ersetzten Dateien. Die Spielzuordnungen bleiben erhalten.

Die Exporte und Vergleichsbögen lassen sich aus den gespeicherten Quellen erneut erzeugen:

```sh
python3 assets/generated/swu-orbit-refresh-review/export-pairs.py
python3 assets/generated/swu-orbit-refresh-review/comparison.py
```

## Prüfung

Alle elf Paare wurden bei 64 × 64 px gesichtet. Die Außenränder sind transparent. Trainingsring und Reparaturbucht haben in beiden Zuständen einen transparenten Mittelpunkt. Die Tag-Nacht-Silhouetten stimmen nach einer reinen Positionskorrektur zu mindestens 95 % überein.

[Vier Resolver- und FieldCell-Tests sowie vollständige Inventarprüfung](checks.json) bestanden. Die beiden Inventare enthalten sämtliche 354 beziehungsweise 164 erwarteten Dateien in gültigem Format. [48 HTTP-Anfragen](http-verification.json) prüfen alle 60 Gebäude-Zeit-Zustände der Orbitauswahl. Die ausgelieferten Bilder sind bytegleich mit den lokalen Dateien. [Pixelprüfung](pixel-verification.json) bestanden.

Die verbindlichen Orbitmerkmale stehen in [der Orbitstilvorgabe](orbit-style.md).
