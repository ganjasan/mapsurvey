---
title: Daten
description: Jeder Ortsdatensatz Ihres Arbeitsbereichs in einer Liste – die Ebenen, die Sie hochgeladen oder gezeichnet haben, und die Antworten, die Ihre Umfragen sammeln – samt der Angabe, wer jeden davon verwendet.
sidebar:
  order: 80
---

**Daten** führt jeden Ortsdatensatz Ihres Arbeitsbereichs an einer Stelle auf:

- **Ebenen**, die Sie für die Karte einer Umfrage hochgeladen oder gezeichnet haben (Bushaltestellen, Bäume, Projektgebiete).
- **Gemeinsame Karten**, die aus den Antworten der Anwohnenden entstehen.
- **Einzelantworten** auf jede Kartenfrage einer Umfrage – alle Versionen der Umfrage zusammen.
- **Antworten** – eine Zeile je teilnehmende Person einer Umfrage.

Dafür wird nichts verschoben oder kopiert: Die Liste liest die Daten dort, wo sie bereits liegen.

## Die Liste öffnen

Wählen Sie **Daten** in der linken Seitenleiste. Jede Zeile zeigt, woher der Datensatz stammt, wie viele Zeilen er hat, an wie vielen Stellen er verwendet wird (eine Umfrage, eine Ergebnisseite, ein Website-Block) und wann er zuletzt geändert wurde. Klicken Sie auf eine Zeile, um die Seite des Datensatzes zu öffnen; **Quelle öffnen** führt Sie von dort an die Stelle, an der Sie ihn heute bearbeiten oder lesen – eine Ebene in den Einstellungen der Umfrage, Antworten unter **Antworten**.

Filtern Sie nach Quelle (Ebene, Gemeinsame Karte, Einzelantworten, Antworten) oder nach Datenschutzklasse, oder suchen Sie nach dem Namen. Eine gefilterte Liste ist ein Link, den Sie mit Kolleginnen und Kollegen teilen können.

## Eine Datei hochladen

Klicken Sie auf **Neuer Datensatz** und wählen Sie eine Datei. Mapsurvey liest:

- **GeoPackage** (`.gpkg`), ein **gezipptes Shapefile** (`.zip` mit `.shp`, `.dbf`, `.shx` und `.prj`), **KML** und **GeoJSON** – in jedem Koordinatensystem, das die Datei angibt; Mapsurvey rechnet es um.
- **CSV** mit den Spalten `latitude` und `longitude` oder mit den Spalten `easting` und `northing` im British National Grid. Für jedes andere projizierte Gitter exportieren Sie die Datei zuerst als WGS 84.

Die Datei wird im Hintergrund gelesen – Sie können die Seite verlassen. Sobald sie fertig ist, zeigt eine Karte, wie viele Objekte erstellt wurden, welches Koordinatensystem gelesen wurde und welche Zeilen übersprungen wurden: Zeilen ohne Ort und doppelte Schlüssel halten den Import nie auf.

Spalten, die nach E-Mail-Adressen, Telefonnummern oder Personennamen aussehen, bleiben **privat** – sie verlassen den Datensatz nie. Ein neuer Upload ist als Ganzes privat, bis Sie anders entscheiden.

Limits: 10 MB und 5.000 Objekte je Datei in Free; 50 MB und 100.000 Objekte in Pro.

## Einen Datensatz beschreiben

Die Seite eines Datensatzes enthält seine **Angaben**: Name, Beschreibung, Thema, Verantwortliche (das Team oder die Rolle, die ihn aktuell hält), wie oft er aktualisiert wird, und die Lizenz. Die Lizenz ist eine der folgenden: Open Government Licence v3.0, CC BY 4.0, CC0 und Datenlizenz Deutschland – Namensnennung 2.0.

Bei einer Ebene führt die Seite außerdem ihre **Felder** auf – die Spalten der Datei oder die Eigenschaften der Objekte, die Sie gezeichnet haben. Für jedes Feld können Sie festlegen:

- eine **Bezeichnung**, die Menschen statt des Rohnamens lesen: Aus `TR_HGT_M` wird „Baumhöhe (m)“ auf der Objektkarte, die eine teilnehmende Person öffnet, und in den Downloads;
- seinen **Typ** und eine kurze **Beschreibung**;
- **privat** – das Feld bleibt auf dieser Seite und im Objekteditor. Keine Karte, kein Export, kein Download und keine API zeigt es, und eine Kartenbeschriftung oder Stilregel, die darauf aufbaut, ist ausgeschaltet, solange es privat ist.

Eigentümer, Administratoren und Bearbeiter, die an der Umfrage arbeiten, ändern die Angaben; Betrachter lesen sie.

## Einen Datensatz in einer Umfrage oder auf einer Website verwenden

Eine Ebene in Daten lässt sich an mehreren Stellen zeigen, ohne sie erneut hochzuladen. Sie wird **verknüpft, nicht kopiert**: Ändert sich der Datensatz, ändert sich auch jede Umfrage und jede Website, die ihn zeigt.

- **In einer Umfrage**: In den Einstellungen der Umfrage enthält die Karte **Referenzebenen** die Schaltfläche **Aus Daten**. Wählen Sie den Datensatz und klicken Sie auf **Hinzufügen**. Die Ebene erscheint in der Liste mit dem Vermerk *Aus Daten*; wählen Sie, welche Felder ihre Objektkarte zeigt, oder klicken Sie auf **Verknüpfung lösen**. Farbe, Stil und Objekte werden in Daten bearbeitet, für alle Stellen zugleich.
- **Auf einer Website**: In einem Block **Karte** wählt **Show** („Anzeigen“) den Datensatz anstelle eines hochgeladenen Gebiets.

Nur ein **öffentlicher** Datensatz kann verknüpft werden – ein neuer Upload ist privat, bis Sie auf seiner Seite **Zugang** auf *Öffentlich* stellen. Ein verknüpfter Datensatz bleibt öffentlich, bis Sie die Verknüpfung überall lösen. Eine Umfragekarte nimmt bis zu 5.000 Objekte und 10 MB je Ebene auf und bis zu 10 Ebenen.

Die Seite des Datensatzes führt unter **Verwendet in** alles auf, was ihn verwendet: die Umfrage, zu der er gehört, die Umfragen und Websites, die ihn verknüpfen, und die Fragen, die ihn zeigen.

## Ein Beteiligungsverfahren mit Tags bündeln

Ein Beteiligungsverfahren besteht meist aus einer Umfrage, einer Website und einigen Datensätzen. **Tags** halten sie zusammen: Geben Sie sie auf der Seite eines Datensatzes (unter den Angaben) und im Einstellungsbereich einer Umfrage ein, durch Kommas getrennt – „Uferplan 2027“, „Parks“. Ein Tag entsteht, wenn Sie es zum ersten Mal verwenden, und verschwindet, wenn nichts es mehr trägt.

Die Liste **Daten** und das Umfrage-Dashboard zeigen die Tags jedes Eintrags; klicken Sie auf ein Tag, um nur das zu sehen, was es trägt – auch die Suche im Dashboard findet Tags. Über die API und MCP werden die Tags einer Umfrage mitgeliefert, `GET /api/v1/surveys?tag=…` filtert nach einem Tag und `PUT /api/v1/surveys/{uuid}/tags` (oder das Tool `set_survey_tags`) setzt sie.

## Eine Ansicht speichern

Eine **Ansicht** ist eine gespeicherte Auswahl aus einem Datensatz, die ihren Namen behält: „Bäume in schlechtem Zustand“, „Antworten auf *Wo würden Sie einen Baum pflanzen?* als Zählungen“. Umfragen und Kartenblöcke von Websites können eine Ansicht anstelle des ganzen Datensatzes zeigen, und sie folgt jeder neuen Version des Datensatzes.

- Öffnen Sie bei einer **Ebene** unter **Ansichten** den Punkt **Neue Ansicht**: Geben Sie ihr einen Namen und eine Farbe, fügen Sie bis zu drei Bedingungen hinzu (ein Feld *ist*, *ist eines von*, *größer als* oder *kleiner als* ein Wert) und haken Sie die Felder an, die sie behält. Nur öffentliche Felder können verwendet werden.
- Bei den **Einzelantworten** auf eine Kartenfrage ist eine Ansicht immer ein Raster, nie die eigene Markierung einer Person. Wählen Sie unter **Was sie zeigt**, was eine Zelle aussagt:
  - **Raster mit Zählungen** – wie viele Teilnehmende die Zelle markiert haben.
  - **Abdeckung** (Routen und Flächen) – wie viele Teilnehmende über die Zelle gezeichnet haben, und ihr Anteil an allen, die gezeichnet haben.
  - **Dichte** (Orte und Sprühflächen) – wie viele Markierungen in die Zelle fallen.

  Eine Zelle mit weniger Teilnehmenden als der Datenschutzschwelle wird weggelassen, wie viele Markierungen sie auch enthält. Diese Ansichten können im Block **Karte** einer Website gezeigt werden, nicht als Umfrageebene.
- Bei den **Antworten** einer Umfrage berechnet eine Ansicht eine Tabelle:
  - **Teilnahme** – wie viele Menschen die Umfrage geöffnet, mindestens eine Frage beantwortet und sie abgeschlossen haben, insgesamt und je Tag, Woche oder Monat.
  - **Kreuztabelle** – zwei Auswahl-, Bewertungs- oder Daumenfragen gegeneinander: wie viele Teilnehmende jedes Antwortpaar gegeben haben, unter denen, die beide beantwortet haben. Wählen Sie die Frage für die Zeilen und die für die Spalten.

  Öffnen Sie neben einer Ansicht die **Vorschau**, um ihr Ergebnis genau so zu sehen, wie ein Bericht es zeigen wird. Eine Zählung unter der Schwelle erscheint als „<3“, und ihr Wert wird nie gesendet, auch nicht über die API; die Summen dieser Zeile und Spalte und die Zahl der Teilnehmenden, die beide beantwortet haben, erscheinen dann als „—“, weil sie die Zählung verraten würden.
- Ein **Antwortfilter** wird auf der Seite „Antworten“ gespeichert, nicht hier: Filtern Sie die Tabelle, öffnen Sie in ihrer Symbolleiste **Ansichten** und benennen Sie den Filter. Er wird bei den Antworten der Umfrage aufgeführt, und **In „Antworten“ öffnen** wendet ihn erneut an. Er benennt Fragen über ihren Code und funktioniert deshalb weiter, nachdem Sie Änderungen veröffentlicht haben; ein Filter auf eine Antwortoption vergleicht den Wortlaut der Option, wie es auch die Tabelle tut.

Wählen Sie eine Ansicht in der Liste **Aus Daten** einer Umfrage oder im Block **Karte** einer Website – sie erscheint als *Datensatz › Ansicht*. Eine Ansicht, die irgendwo gezeigt wird, kann erst gelöscht werden, wenn die Verknüpfung dort gelöst ist.

## Eine neue Version hochladen

Wenn sich die Daten ändern – die Bäume wurden neu begutachtet, die Bushaltestellen verlegt –, klicken Sie auf der Seite des Datensatzes auf **Neue Version hochladen** und wählen Sie die neue Datei. Zeilen werden den Objekten des Datensatzes über seine **Schlüsselspalte** zugeordnet (eine ID je Zeile, etwa `TREE_ID`), der Datensatz braucht also eine: Für eine Datei, die ohne ID-Spalte hochgeladen wurde, ist stattdessen ein neuer Upload nötig.

Bevor etwas gespeichert wird, zeigt die Seite, wie viele Objekte **hinzugefügt**, **geändert** und **entfernt** werden und wie viele **unverändert** bleiben, und wie viele Antworten an den Objekten hängen, die entfernt würden. Schreiben Sie, was sich geändert hat, und klicken Sie auf **Version anwenden** – oder auf **Verwerfen**.

Objekte, deren Schlüssel bleibt, werden an Ort und Stelle aktualisiert: Antworten, die Anwohnende zu ihnen gegeben haben, bleiben daran hängen. Jede Umfrage und jede Website, die den Datensatz zeigt, zeigt sofort die neue Version. Die Liste **Versionen** bewahrt Datum, Autor, Notiz und Zählungen jeder Version.

## Einen Datensatz löschen

**Datensatz löschen** auf der Seite eines Datensatzes, den Sie hochgeladen haben, führt zuerst jede Stelle auf, die ihn verwendet. Umfragen und Websites zeigen ihn nicht mehr, sobald Sie bestätigen. Solange eine Frage vom Typ „Objects on the map“ („Objekte auf der Karte“) ihn zeigt, wartet das Löschen: Entfernen Sie zuerst die Frage oder wählen Sie eine andere Ebene für sie. Eine Ebene, die zu einer Umfrage gehört, wird in den Einstellungen dieser Umfrage gelöscht.

## Eine Ebene herunterladen

Auf der Seite einer Ebene laden **CSV** und **GeoJSON** ihre Objekte herunter, mit den Feldbezeichnungen als Spaltennamen. Private Felder werden weggelassen.

## Datenschutz

Jeder Datensatz hat eine Datenschutzklasse:

- **Öffentlich** – Zeilen dürfen so gezeigt werden, wie sie sind. Ebenen, die Sie einer Umfrage hinzufügen, sind öffentlich, weil Teilnehmende sie ohnehin auf der Karte sehen.
- **Aggregiert** – nur Zählungen und Flächen dürfen den Arbeitsbereich verlassen, kleine Gruppen werden ausgeblendet. Alles, was Ihre Umfragen sammeln, ist aggregiert: Öffentliche Ergebnisseiten und Website-Blöcke zeigen Zählungen und Raster, nie eine einzelne Antwort.
- **Privat** – nur für Mitglieder des Arbeitsbereichs.

Die Liste selbst zeigt nur Zählungen. Einzelne Antworten bleiben unter **Antworten**.

## Wer was sieht

Eigentümer, Administratoren und Betrachter des Arbeitsbereichs sehen jeden Datensatz. Ein Bearbeiter sieht die Datensätze der Umfragen, an denen er arbeitet.

## Verwandte Themen

- [Eine Referenzebene hinzufügen](/de/how-to/add-a-reference-layer/)
- [Ergebnisse öffentlich teilen](/de/how-to/share-results-publicly/)
- [Antworten exportieren](/de/how-to/export-responses/)
