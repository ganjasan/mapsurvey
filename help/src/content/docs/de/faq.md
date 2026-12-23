---
title: FAQ
description: Kurze Antworten auf die Fragen, die uns tatsächlich gestellt werden – jeweils mit Link zu der Seite, die ausführlich antwortet.
tableOfContents: false
---

<!--
Rules for this page (help/CONTRIBUTING.md):
- A question is added only when someone asked it: support chat, email, demo request,
  or a landing-page FAQ. Put the source in a comment right above the question.
- Answers are at most three sentences and link to the page that answers in full.
- Keep the groups below; add a jump link for every question in the list at the top.
-->

**Erste Schritte**

- [Ist Mapsurvey kostenlos?](#ist-mapsurvey-kostenlos)
- [Brauchen Teilnehmende ein Konto oder eine App?](#brauchen-teilnehmende-ein-konto-oder-eine-app)
- [Eignet sich Mapsurvey für PPGIS und partizipative Forschung?](#eignet-sich-mapsurvey-für-ppgis-und-partizipative-forschung)
- [Lässt sich mit Mapsurvey ein Bürgerhaushalt durchführen?](#lässt-sich-mit-mapsurvey-ein-bürgerhaushalt-durchführen)

**Umfragen und Fragen**

- [Was können Teilnehmende auf der Karte markieren?](#was-können-teilnehmende-auf-der-karte-markieren)
- [Wie stelle ich Folgefragen zu jedem Ort, den eine teilnehmende Person markiert?](#wie-stelle-ich-folgefragen-zu-jedem-ort-den-eine-teilnehmende-person-markiert)
- [Wie schlagen Einwohnerinnen und Einwohner ein Projekt auf der Karte vor?](#wie-schlagen-einwohnerinnen-und-einwohner-ein-projekt-auf-der-karte-vor)

**Karten und Ebenen**

- [Wie zeigen wir den Beteiligten die Pläne?](#wie-zeigen-wir-den-beteiligten-die-pläne)
- [Können Einwohnerinnen und Einwohner auf die Vorschläge der anderen reagieren?](#können-einwohnerinnen-und-einwohner-auf-die-vorschläge-der-anderen-reagieren)

**Antworten und Export**

- [Wie bekomme ich die räumlichen Rohdaten in QGIS oder ArcGIS?](#wie-bekomme-ich-die-räumlichen-rohdaten-in-qgis-oder-arcgis)
- [Welche Exportformate gibt es, und wem gehören die Daten?](#welche-exportformate-gibt-es-und-wem-gehören-die-daten)
- [Wie gelangen die Antworten in den Beteiligungsbericht?](#wie-gelangen-die-antworten-in-den-beteiligungsbericht)

**Teilen und Einbetten**

- [Wie teile ich eine Umfrage mit den Einwohnerinnen und Einwohnern?](#wie-teile-ich-eine-umfrage-mit-den-einwohnerinnen-und-einwohnern)
- [Wie zeige ich die Ergebnisse den Menschen, die teilgenommen haben?](#wie-zeige-ich-die-ergebnisse-den-menschen-die-teilgenommen-haben)

**Konto und Pro**

- [Was kostet Pro, und was bietet es zusätzlich?](#was-kostet-pro-und-was-bietet-es-zusätzlich)
- [Was kostet ein Project, und was bekommen wir dafür?](#was-kostet-ein-project-und-was-bekommen-wir-dafür)
- [Gibt es Rabatte für wissenschaftliche oder gemeinnützige Arbeit?](#gibt-es-rabatte-für-wissenschaftliche-oder-gemeinnützige-arbeit)
- [Gibt es Gebühren pro Projekt, pro Umfrage oder pro Nutzerplatz?](#gibt-es-gebühren-pro-projekt-pro-umfrage-oder-pro-nutzerplatz)
- [Kann ein Arbeitsbereich die Beteiligung für eine ganze Stadt abdecken?](#kann-ein-arbeitsbereich-die-beteiligung-für-eine-ganze-stadt-abdecken)
- [Welche Regelungen gelten für Verfügbarkeit und Support?](#welche-regelungen-gelten-für-verfügbarkeit-und-support)

**Selbst hosten**

- [Können wir Mapsurvey selbst hosten?](#können-wir-mapsurvey-selbst-hosten)
- [Wo werden die Daten des gehosteten Dienstes gespeichert, und können wir Daten in der EU halten?](#wo-werden-die-daten-des-gehosteten-dienstes-gespeichert-und-können-wir-daten-in-der-eu-halten)

## Erste Schritte

<!-- source: landing /for-planners/, /for-researchers/, /for-government/, /for-educators/, /for-consultants/, /civic-engagement/, /alternatives/maptionnaire/, /alternatives/metroquest/ -->
### Ist Mapsurvey kostenlos?

Ja. Der Free-Tarif ist das vollständige Produkt, keine Testphase: jeder Fragetyp, unbegrenzt viele Umfragen und Teammitglieder, jedes Exportformat und keine zeitliche Begrenzung. Die Erhebung ist nie begrenzt, und ein kostenloser Arbeitsbereich sieht und exportiert die ersten 50 Antworten jeder Umfrage ([Details](/de/reference/free-plan-limit/)). Pro ist eine optionale kostenpflichtige Stufe pro Arbeitsbereich; siehe [Tarife und Abrechnung](/de/reference/plans-and-billing/).

<!-- source: landing /for-planners/, /for-researchers/, /for-government/, /for-educators/, /for-consultants/, /community-engagement-platform/, /citizen-engagement-platform/, /public-consultation-software/, /civic-engagement/, /participatory-budgeting/ -->
### Brauchen Teilnehmende ein Konto oder eine App?

Nein. Teilnehmende öffnen den Umfrage-Link in einem beliebigen aktuellen Browser, auf dem Smartphone oder am Computer, und antworten; es gibt nichts zu installieren und keine Registrierung. Nur wer Umfragen erstellt, braucht ein Konto. Siehe [Teilen und Zugriff](/de/reference/sharing-and-access/).

<!-- source: landing /for-researchers/ -->
### Eignet sich Mapsurvey für PPGIS und partizipative Forschung?

Ja. Eingaben als Punkt, Linie und Fläche werden zu Ihren eigenen Fragen erfasst und als GeoJSON mit einer CSV-Datei der nicht räumlichen Antworten exportiert – bereit für QGIS, R oder Python. [Eine Kartenumfrage entwerfen](/de/learn/designing-a-map-survey/) behandelt die Methode; unter [Wissen](/de/learn/) ist die Hintergrundlektüre gesammelt.

<!-- source: landing /participatory-budgeting/ -->
### Lässt sich mit Mapsurvey ein Bürgerhaushalt durchführen?

Mapsurvey übernimmt die räumliche Seite: Einwohnerinnen und Einwohner markieren, wo Investitionen nötig sind, beschreiben ein Projekt direkt am Ort und reagieren auf einer gemeinsamen Karte auf Standorte der engeren Auswahl. Es ist kein Werkzeug für Abstimmungen oder die Verteilung eines Budgets; führen Sie die abschließende Abstimmung über ein festes Budget daher an anderer Stelle durch. [Eine Kartenumfrage entwerfen](/de/learn/designing-a-map-survey/) zeigt, wie Sie die Vorschlagsphase aufbauen.

## Umfragen und Fragen

<!-- source: landing /for-planners/, /for-government/, /for-educators/, /community-engagement-platform/, /public-consultation-software/, /alternatives/maptionnaire/, /alternatives/social-pinpoint/, /alternatives/metroquest/ -->
### Was können Teilnehmende auf der Karte markieren?

Punkte, Linien (Routen) und Flächen (Gebiete), jeweils als eigener Fragetyp, neben gewöhnlichen Umfragefragen. Eine teilnehmende Person kann bei einer Frage mehrere Markierungen setzen, und Sie können an jede Markierung Fragen anhängen. Siehe [Fragetypen](/de/reference/question-types/) und [Eine Kartenfrage hinzufügen](/de/how-to/add-a-map-question/).

<!-- source: landing /civic-engagement/ ("How do you engage people on a map?") -->
### Wie stelle ich Folgefragen zu jedem Ort, den eine teilnehmende Person markiert?

Fügen Sie der Kartenfrage Unterfragen hinzu: ein oder zwei kurze Fragen, die bei jedem Punkt, jeder Linie oder jeder Fläche erscheinen, die die teilnehmende Person setzt. Beschränken Sie sich auf wenige; die Antwortquote sinkt mit jedem zusätzlichen Feld. [Unterfragen hinzufügen](/de/how-to/add-sub-questions/) zeigt die Schritte.

<!-- source: landing /participatory-budgeting/ -->
### Wie schlagen Einwohnerinnen und Einwohner ein Projekt auf der Karte vor?

Erstellen Sie eine Kartenfrage, die nach einem Punkt oder einer Fläche fragt, und hängen Sie Unterfragen dazu an, was gebaut werden soll und warum, sowie für ein Foto. Die Einwohnerinnen und Einwohner öffnen den Link, markieren den Ort und antworten; ein Konto ist nicht nötig, und es funktioniert auf dem Smartphone. Siehe [Eine Kartenfrage hinzufügen](/de/how-to/add-a-map-question/) und [Unterfragen hinzufügen](/de/how-to/add-sub-questions/).

## Karten und Ebenen

<!-- source: landing /public-consultation-software/ -->
### Wie zeigen wir den Beteiligten die Pläne?

Laden Sie das Vorhaben als Referenzebene hoch (GeoJSON, GeoPackage, Shapefile, KML oder CSV, in jedem Koordinatensystem). Sie erscheint in jedem Abschnitt mit Karte unter den Antworten der Teilnehmenden, und mit einer Frage vom Typ **Objects on the map** („Objekte auf der Karte“) können diese zu jedem Objekt darin antworten, etwa zu einem geplanten Übergang oder einer neuen Route. Siehe [Eine Referenzebene hinzufügen](/de/how-to/add-a-reference-layer/).

### Warum ist meine Ebene nicht auf der Karte?

Eine Ebene wird in den Abschnitten angezeigt, die ihre Einstellung **Wo sie angezeigt wird** nennt. Öffnen Sie unter „Aufbauen“ die Karte **Karte** des Abschnitts und aktivieren Sie die Ebene, oder stellen Sie sie unter **Umfrageeinstellungen › Hier verwendete Ebenen** auf **Jeder Abschnitt mit Karte**. Der Veröffentlichungsdialog führt außerdem jede Ebene auf, die auf keiner Karte liegt. Siehe [Eine Referenzebene hinzufügen](/de/how-to/add-a-reference-layer/).

### Lassen sich Teilnehmende auf unser Gebiet beschränken?

Ja. Legen Sie das Untersuchungsgebiet der Umfrage über seinen Ortsnamen fest: Die Karte öffnet sich darauf und graut den Rest aus, und Sie können Kartenantworten außerhalb davon ablehnen. Siehe [Das Untersuchungsgebiet festlegen](/de/how-to/set-the-study-area/).

<!-- source: landing /participatory-budgeting/ -->
### Können Einwohnerinnen und Einwohner auf die Vorschläge der anderen reagieren?

Ja. Zeigen Sie die Vorschläge der engeren Auswahl als Ebene und fügen Sie eine Frage vom Typ **Objects on the map** hinzu; die Einwohnerinnen und Einwohner geben jedem Vorschlag einen Daumen nach oben oder unten und einen Kommentar. Reaktionen sind auf eine pro Browsersitzung begrenzt und erfolgen ohne Authentifizierung der Abstimmenden; nutzen Sie sie daher zur Priorisierung und nicht als verbindliche Abstimmung. Siehe [Fragetypen](/de/reference/question-types/).

## Antworten und Export

<!-- source: landing /for-planners/, /for-researchers/, /for-government/, /for-educators/, /for-consultants/, /civic-engagement/, /participatory-budgeting/, /alternatives/maptionnaire/, /alternatives/social-pinpoint/, /alternatives/metroquest/ -->
### Wie bekomme ich die räumlichen Rohdaten in QGIS oder ArcGIS?

Exportieren Sie die Antworten auf der Antwortenseite der Umfrage. Der ZIP-Export enthält GeoJSON für jede Antwort mit Geometrie sowie eine CSV-Datei der übrigen Antworten, und GeoPackage, Shapefile und KML stehen direkt zur Verfügung. [Antworten exportieren](/de/how-to/export-responses/) führt Sie Schritt für Schritt hindurch.

<!-- source: landing /citizen-engagement-platform/, /community-engagement-platform/ ("Do we own the data we collect?") -->
### Welche Exportformate gibt es, und wem gehören die Daten?

ZIP (GeoJSON plus CSV), XLSX, CSV, GeoPackage, Shapefile und KML – jederzeit und in jedem Tarif. Die Daten gehören Ihnen: Sie können sie exportieren und die Umfrage samt ihren Antworten löschen, wann immer Sie möchten. [Exporte](/de/reference/exports/) führt auf, was jedes Format enthält.

<!-- source: landing /public-consultation-software/ -->
### Wie gelangen die Antworten in den Beteiligungsbericht?

Exportieren Sie jede Antwort mit ihrer Geometrie in dem Format, das Ihr GIS oder Ihre Tabellenkalkulation liest, oder veröffentlichen Sie zur Dokumentation eine öffentliche Ergebnisseite mit aggregierten Daten. Einzelne Freitextantworten werden nie veröffentlicht. Siehe [Antworten exportieren](/de/how-to/export-responses/) und [Ergebnisse öffentlich teilen](/de/how-to/share-results-publicly/).

## Teilen und Einbetten

<!-- source: landing /civic-engagement/ ("How do you engage people on a map?"), /for-educators/ ("Do students need to install anything?") -->
### Wie teile ich eine Umfrage mit den Einwohnerinnen und Einwohnern?

Veröffentlichen Sie die Umfrage und teilen Sie ihren Link: in einem Newsletter, als QR-Code auf einem Aushang oder eingebettet in die Projektseite, die Sie bereits haben. Teilnehmende brauchen kein Konto und können auf dem Smartphone antworten. Siehe [Teilen und Zugriff](/de/reference/sharing-and-access/) und [Eine Umfrage einbetten](/de/how-to/embed-a-survey/).

<!-- source: landing /civic-engagement/ ("How do you engage people on a map?") -->
### Wie zeige ich die Ergebnisse den Menschen, die teilgenommen haben?

Veröffentlichen Sie eine öffentliche Ergebnisseite mit aggregierten Karten und Diagrammen, damit die Teilnehmenden sehen, dass ihr Beitrag gezählt wurde. Freitextantworten bleiben privat. [Ergebnisse öffentlich teilen](/de/how-to/share-results-publicly/) zeigt, wie Sie eine solche Seite einrichten.

## Konto und Pro

<!-- source: landing /community-engagement-platform/, /citizen-engagement-platform/, /public-consultation-software/, /civic-engagement/, /participatory-budgeting/ -->
### Was kostet Pro, und was bietet es zusätzlich?

Pro kostet $49 pro Monat oder $490 pro Jahr je Arbeitsbereich, mit beliebig vielen Nutzenden, Umfragen und Antworten. Es zeigt jede Antwort jeder Umfrage (der kostenlose Tarif zeigt die ersten 50 jeder Umfrage) und entfernt das Badge „Made with Mapsurvey“ von Ihren Umfragen; jede andere Funktion ist auch im kostenlosen Tarif enthalten. Pro ist dafür gedacht, dass Sie Ihre Umfragen selbst durchführen: Unsere Mitarbeit gibt es als Project. Siehe [Tarife und Abrechnung](/de/reference/plans-and-billing/) und [Auf Pro umsteigen](/de/how-to/upgrade-to-pro/).

<!-- source: landing /pricing/ ("How is a Project priced?") -->
### Was kostet ein Project, und was bekommen wir dafür?

Ab $1.500 pro Projekt, mit einem Angebot nach einem kurzen Gespräch über Ihre Ausschreibung, Ihre Zielgruppe und den Zeitplan. Die Demo für Ihr Angebot ist kostenlos; wenn Sie den Zuschlag erhalten, führen wir das Beteiligungsverfahren mit Ihnen durch – von der Umfrage bis zur Auswertung und zum Abschlussbericht –, und Sie zahlen, wenn das Projekt startet. Ein Projekt ist ein Arbeitsbereich, der am Ende mit allen Daten an Ihren Auftraggeber übergeben wird, und die Rechnung nennt das Projekt. Siehe [Project](/de/reference/plans-and-billing/#project) oder [sprechen Sie mit uns](https://mapsurvey.org/demo/).

<!-- source: landing /pricing/ ("Academic or non-profit work?") -->
### Gibt es Rabatte für wissenschaftliche oder gemeinnützige Arbeit?

Studierende, Lehrende und Forschende erhalten Pro für nicht kommerzielle wissenschaftliche Arbeit im Rahmen des Academic-Programms kostenlos, gemeinnützige Organisationen erhalten Pro zu einem Preis nach Vereinbarung, ab 0 $; beides auf Anfrage. Siehe [Academic Pro](/de/reference/citing-mapsurvey/#academic-pro) und [Tarife und Abrechnung](/de/reference/plans-and-billing/#wissenschaft-gemeinnützige-organisationen-und-städte).

<!-- source: landing /for-consultants/, /citizen-engagement-platform/ -->
### Gibt es Gebühren pro Projekt, pro Umfrage oder pro Nutzerplatz?

Nicht bei Free oder Pro. Free hat keine Obergrenze für Umfragen, Antworten oder Teammitglieder, und Pro ist ein Pauschalpreis pro Arbeitsbereich ohne Abrechnung nach Projekt, Nutzerplatz oder Antwort. Nur ein Project, bei dem wir das Beteiligungsverfahren mit Ihnen durchführen, wird pro Projekt berechnet. Siehe [Tarife und Abrechnung](/de/reference/plans-and-billing/).

<!-- source: landing /civic-engagement/ -->
### Kann ein Arbeitsbereich die Beteiligung für eine ganze Stadt abdecken?

Ja. Ein Arbeitsbereich fasst beliebig viele Umfragen, Teammitglieder und Teilnehmende; jede Umfrage hat ihren eigenen Link und ihre eigene Ergebnisseite, und jede Antwort lässt sich in das GIS der Stadt exportieren. Siehe [Tarife und Abrechnung](/de/reference/plans-and-billing/).

<!-- source: landing /citizen-engagement-platform/ -->
### Welche Regelungen gelten für Verfügbarkeit und Support?

Der gehostete Dienst hat kein vertragliches SLA; Deployments erfolgen ohne Ausfallzeit, das System wird überwacht, und Störungen behebt der Entwickler, der es betreibt. Jeder Arbeitsbereich wird in jedem Tarif per E-Mail und über den öffentlichen Issue-Tracker unterstützt; bei einem Project arbeiten wir durchgehend mit Ihrem Team zusammen. Eine Organisation, die eine Verfügbarkeitsgarantie braucht, kann selbst hosten. Siehe [Tarife und Abrechnung](/de/reference/plans-and-billing/).

## Selbst hosten

<!-- source: landing /for-planners/, /for-researchers/, /for-government/, /for-educators/, /for-consultants/, /community-engagement-platform/, /public-consultation-software/, /participatory-budgeting/, /alternatives/maptionnaire/, /alternatives/social-pinpoint/, /alternatives/metroquest/ -->
### Können wir Mapsurvey selbst hosten?

Ja. Mapsurvey ist Open Source unter der AGPLv3 und wird als Docker-Compose-Stack mit einer PostGIS-Datenbank ausgeliefert, sodass die Antwortdaten ohne Lizenzkosten auf Servern bleiben, die Sie kontrollieren. Die [README auf GitHub](https://github.com/ganjasan/mapsurvey) enthält die Installationsschritte und die Mindest-VPS-Anforderungen.

<!-- source: landing /community-engagement-platform/, /citizen-engagement-platform/, /alternatives/maptionnaire/ ("Can I self-host or keep data in the EU?") -->
### Wo werden die Daten des gehosteten Dienstes gespeichert, und können wir Daten in der EU halten?

Der gehostete Dienst auf mapsurvey.org läuft in den Vereinigten Staaten (Render, Region Oregon). Wenn Ihre Vorschriften verlangen, dass die Daten in Ihrer eigenen Rechtsordnung bleiben, hosten Sie denselben Docker-Stack selbst auf Ihrer eigenen Infrastruktur; eine Wahl der Hosting-Region für den gehosteten Dienst steht auf der Pro-Roadmap. Die [Trust-Seite](https://mapsurvey.org/trust/) führt die Auftragsverarbeiter auf.

---

Ihre Frage nicht gefunden? [Support kontaktieren](https://mapsurvey.org/?support=1) – wenn sie häufig gestellt wird, landet sie hier.
