---
title: Ergebnisse öffentlich teilen
description: Veröffentlichen Sie eine Seite mit Diagrammen und Karten unter einer kurzen Adresse, damit Teilnehmende und die Öffentlichkeit sehen, was andere gesagt haben.
sidebar:
  order: 80
---

Am Ende haben Sie eine öffentliche Ergebnisseite unter `https://mapsurvey.org/r/<slug>/`. Sie zeigt zusammengefasste Antworten – nie einzelne – und lässt sich von der Dankeseite, aus einem Newsletter oder von der Website der Gemeinde verlinken.

## Bevor Sie beginnen

Berichte gehören zu **Pro**. In einem Arbeitsbereich ohne Pro öffnet sich ein Bericht schreibgeschützt; Ihre erste Änderung startet eine 90-tägige Pro-Testphase, ohne Karte. Wenn eine Testphase oder ein Abonnement endet, bleiben veröffentlichte Berichte unter derselben Adresse online, mit den Zahlen jenes Tages („Datenstand …“). Sie können sie weiterhin exportieren und ihr PDF erstellen, und nichts wird gelöscht.

- Die Umfrage ist **Veröffentlicht**. Die Ergebnisseite einer Umfrage im Entwurf lässt sich nicht veröffentlichen.
- Entscheiden Sie, was die Öffentlichkeit sehen soll. Textantworten werden nie gezeigt; Fragen der Typen Auswahl, Bewertung, Zahl, Bereich und Daumen werden zu Diagrammen; Kartenfragen werden zu Karten; Fragen des Typs **Objects on the map** („Objekte auf der Karte“) werden zu Summen je Objekt.

## Schritte

1. Öffnen Sie die Umfrage und wählen Sie den Tab **Öffentliche Ergebnisse**. Mapsurvey hat aus Ihren Fragen bereits eine Seite entworfen, mit einem Block je veröffentlichbarer Frage. Der Bericht selbst steht in der Mitte des Bildschirms: Dort schreiben und ordnen Sie ihn. Die Gliederung seiner Blöcke steht links, und das Panel rechts enthält die Einstellungen des Blocks, den Sie angeklickt haben – oder die des ganzen Berichts, wenn kein Block ausgewählt ist.
   <!-- screenshot: the report builder — outline, the report, the settings panel -->
2. Ordnen Sie die Blöcke: Ziehen Sie einen Block an seinem Griff oder nutzen Sie die Pfeile in der Leiste, die über ihm erscheint; schalten Sie im Panel **Ausgeblendet** für die Blöcke ein, die Sie nicht zeigen möchten; und klicken Sie auf **Block hinzufügen** – oder auf das **+** zwischen zwei Blöcken, um genau dort einen einzufügen. In der Bibliothek stehen die Blöcke, die Sie selbst schreiben, zuerst; unter **Fragen** wählen Sie eine Frage, um ihr Diagramm oder ihre Karte hinzuzufügen.
3. Klicken Sie auf einen Kartenblock und wählen Sie im Panel dessen **Felder im Punkt-Pop-up** – die Unterfragen, die Besucherinnen und Besucher zusammengefasst sehen, wenn sie auf ein Quadrat der Karte klicken. Unterfragen mit Freitext lassen sich nicht zeigen. Die öffentliche Karte zeigt nie den eigenen Punkt, die eigene Linie oder die eigene Fläche einer teilnehmenden Person: Sie zeigt Quadrate, eingefärbt danach, wie viele Teilnehmende sie markiert haben, und blendet jedes Quadrat aus, in dem weniger Teilnehmende liegen als die Schwelle für k-Anonymität – eine einzelne Markierung an einer Haustür kann der Nachbarschaft verraten, wer geantwortet hat und was. Die genauen Punkte bleiben in **Antworten** und im Export.
4. Klicken Sie in der Gliederung auf **Titel und Einleitung**, um im Panel die **Berichtseinstellungen** zu öffnen, und wählen Sie:
   - **Sichtbarkeit**: **Öffentlich** wird von Suchmaschinen indexiert und kann gelistet werden; **Nicht gelistet** öffnet sich nur über den direkten Link und wird nicht indexiert.
   - **Datenmodus**: Live-Daten oder **Stand einfrieren**, um eine feste Kopie zu veröffentlichen. Eine eingefrorene Seite zeigt den Stand so lange, bis Sie auf **Stand aktualisieren** oder **Zurück zu live** klicken.
   - **Schwelle für k-Anonymität**: Gruppen, die kleiner sind als diese Zahl, werden in jedem Diagramm und auf jeder Karte als „<K“ maskiert. Der Standardwert ist 3; mit 1 schalten Sie die Maskierung aus.
   - **Antwortzähler zeigen** und **Schaltfläche „An der Umfrage teilnehmen“ zeigen** (die Schaltfläche erscheint nur, solange die Umfrage geöffnet ist).
5. Klicken Sie auf **Veröffentlichen**. Sobald der Bericht online ist, steht auf derselben Schaltfläche **Veröffentlicht**: Sie zeigt die Adresse mit einer Schaltfläche zum Kopieren, und derselbe Link erscheint unter **Ergebnisseite** auf der Seite zum Teilen.
6. Um Teilnehmenden die Seite nach dem Abschluss zu zeigen, schalten Sie auf der Dankeseite **Schaltfläche „Ergebnisse ansehen“ zeigen** ein.

## Einen Bericht beginnen

Klicken Sie auf der Seite **Berichte** auf **Neuer Bericht**. Sofort öffnet sich ein leerer Bericht: Schreiben Sie Titel und Einleitung direkt auf die Seite und fügen Sie dann Blöcke hinzu – Überschriften, Text, Bilder, Kennzahlen, Zitate sowie die Diagramme und Karten zu den Fragen beliebiger Umfragen. Er ist erst veröffentlicht, wenn Sie ihn veröffentlichen.

Die Diagramme und Karten stammen aus einer Umfrage, die Sie in der Bibliothek wählen: **Block hinzufügen** zeigt oben **Diagramme und Karten aus** mit den veröffentlichten Umfragen des Arbeitsbereichs. Die Umfrage des ersten Diagramms oder der ersten Karte, die Sie hinzufügen, wird zur eigenen Umfrage des Berichts – von da an öffnet sich die Bibliothek mit deren Fragen, und der Antwortzähler und der Link „An der Umfrage teilnehmen“ gehören zu ihr. Um im selben Bericht eine Frage aus einer anderen Umfrage zu zeigen, wählen Sie diese Umfrage unter **Diagramme und Karten aus**, bevor Sie die Frage auswählen. Die Umfrage des Berichts lässt sich unter **Berichtseinstellungen → Umfrage** ändern oder entfernen; die Blöcke bleiben, wie sie sind.

## Zwei Runden in einem Bild

Um beide Runden in einem Bild zu zeigen, fügen Sie einen Block **Compare** („Vergleich“) hinzu: Wählen Sie eine Frage und die andere Umfrage. Für jede Antwort zeigt er den Anteil der Personen in beiden Umfragen und dazu, wie viele in jeder geantwortet haben. Die andere Umfrage braucht eine Frage mit demselben Code. Kleine Gruppen werden in jeder Umfrage getrennt ausgeblendet.

## Als Geschichte erzählen

Die Seite wird wie ein Artikel von oben nach unten gelesen – schreiben Sie sie also auch so. Unter **Block hinzufügen** gibt es neben den Ergebnissen einer Frage Blöcke, die Sie selbst schreiben:

- **Überschrift** beginnt einen Abschnitt.
- **Text** ist ein Absatz, eine Liste oder mehrere davon, mit Fett, Kursiv und Links.
- **Bild** ist ein Bild mit Bildunterschrift – ein Foto oder ein Diagramm oder eine Karte, die Sie anderswo erstellt haben.
- **Kennzahlen** ist eine Reihe von Zahlen mit je einem Wort darunter. Im Bericht einer Umfrage kommt der Block bereits gefüllt mit den Zahlen, mit denen Berichte üblicherweise beginnen – wie viele Personen die Umfrage geöffnet, geantwortet und sie abgeschlossen haben, und die Markierungen auf der Karte. Diese Zahlen folgen neuen Antworten (ein grüner Punkt kennzeichnet sie). **Zahl hinzufügen** bietet die Zahlen der Umfrage mit ihren aktuellen Werten an oder **Eine Zahl, die Sie eingeben** – sie bleibt so, wie Sie sie eingegeben haben. Klicken Sie auf eine Zahl mit grünem Punkt, um sie zu ändern; klicken Sie auf das Wort unter einer beliebigen Zahl, um es neu zu schreiben. In einem Bericht ohne Umfrage geben Sie jede Zahl selbst ein.
- **Zitate** zeigt, was Menschen geschrieben haben. Tippen Sie jedes Zitat direkt auf der Seite ein oder fügen Sie es ein, bei Bedarf mit einer Quellenangabe darunter; **Zitat hinzufügen** ergänzt ein weiteres. Ein Zitat wird genau so veröffentlicht, wie Sie es eingeben – lassen Sie also alles weg, was eine Person benennt.

Blöcke, die den Antworten folgen:

- **Kreuztabelle** stellt zwei Fragen einander gegenüber – etwa Verkehrsmittel nach Alter: wie viele Personen jedes Antwortpaar gegeben haben, unter denen, die beide Fragen beantwortet haben. Wählen Sie beim Hinzufügen die Frage für die Zeilen und die für die Spalten.
- **Teilnahme** zeigt, wie viele Personen die Umfrage geöffnet, geantwortet und sie abgeschlossen haben und wie sich das über die Zeit entwickelt hat.
- Ein **Kartenblock** wird so gezeichnet, wie Sie es in seinen Einstellungen unter **Vorgeschlagene Ansichten** wählen: **Wärme** schattiert die Karte, dunkler dort, wo mehr Personen markiert haben; **Brennpunkte** (Punktfragen) nummeriert die Orte, die die meisten Personen markiert haben, den größten zuerst, und listet sie unter der Karte auf; **Quadrate** zeigt die Quadrate, die Teilnehmende zählen; **Alle Markierungen** zeigt jeden Ort, jede Linie und jede Fläche so, wie sie gezeichnet wurden. Verschieben und zoomen Sie die Karte auf der Seite und klicken Sie darunter auf **Diesen Ausschnitt behalten**, um den Teil festzulegen, den die Leserinnen und Leser sehen; **Alle Antworten zeigen** kehrt zur Gesamtansicht zurück.
- Eine Karte kann **mehrere Fragen zugleich** zeigen: Wählen Sie unter **Ebenen der Karte** *Kartenfrage als Ebene hinzufügen* – etwa wo es zu heiß ist und wo sich die Menschen abkühlen. Jede Ebene hat ihre eigene Ansicht, ihre eigene Farbe und ihren eigenen Namen in der Legende sowie die Einstellungen ihrer Ansicht: wie breit und kräftig die Schattierung ist, wie viele Brennpunkte nummeriert werden und was als ein Ort zählt, feinere oder gröbere Quadrate, die Größe der Markierungen. Eine Legende unter der Karte benennt die Ebenen; schalten Sie **Leser können Ebenen ein- und ausschalten** ein, damit Leserinnen und Leser eine Ebene ausblenden können.
- Unabhängig von der Ansicht sehen Leserinnen und Leser nur Bereiche, die von genügend Personen markiert wurden (die Datenschutzschwelle). Schalten Sie für eine Ebene **Jede Markierung verwenden** ein, um sie stattdessen aus allen Markierungen zu zeichnen; die Ansicht „Alle Markierungen“ schaltet das ein. Eine Markierung kann auf das Zuhause einer Person zeigen – entscheiden Sie also, ob das für Ihre Umfrage angemessen ist; die Option bleibt aus, solange Sie sie nicht einschalten.
- **Zahlen im Text** können den Antworten ebenfalls folgen. Schreiben Sie `{responses}` in einen Text oder in den Einleitungsabsatz, und die Seite setzt ein, wie viele Personen geantwortet haben; `{opened}` und `{finished}` sind die beiden anderen Schritte, `{marks:CODE}` die Markierungen zu einer Kartenfrage und `{respondents:CODE}` die Personen, die eine Frage beantwortet haben – CODE ist dabei der Code der Frage. Eine eingefrorene Seite behält die Zahlen des Tages, an dem sie eingefroren wurde. Eine Anzahl unterhalb der Datenschutzschwelle erscheint als „<3“.

Stellen Sie die **Breite** eines Blocks auf *Halbe Breite*, um auf einem breiten Bildschirm zwei Blöcke nebeneinanderzusetzen; auf einem Smartphone stehen sie untereinander. Die Zeile über dem Titel, der Titel und der Einleitungsabsatz werden oben auf der Seite selbst geschrieben. Eine Einleitung, die den Antworten folgt, zeigt auf der Seite die Zahl; klicken Sie darauf, um ihr Token zu sehen und zu ändern.

Alle Berichte des Arbeitsbereichs finden Sie auf der Seite **Berichte** in der Seitenleiste. **Neuer Bericht** beginnt einen leeren Bericht, der zu keiner Umfrage gehört. **Bericht exportieren** (Berichtseinstellungen → Berichtsdatei) speichert den gesamten Bericht – Text, Zahlen, Zitate, Bilder und welche Fragen seine Diagramme und Karten zeigen – als eine Datei; **Bericht importieren** auf der Seite „Berichte“ holt eine solche Datei herein, hier oder in einem anderen Arbeitsbereich. Ein importierter Bericht ist nicht veröffentlicht, und nur der Arbeitsbereich sieht ihn, bis Sie das ändern; ein Diagramm oder eine Karte zu einer Umfrage, die der Arbeitsbereich nicht hat, wird ausgelassen, und Sie erfahren, welche.

## Bevor Sie veröffentlichen

**Veröffentlichen** öffnet zunächst einen kurzen Dialog.

- **Personen in diesem Bericht** führt auf, was auf eine Person hinweisen könnte: jedes Zitat, das Sie zeigen möchten, im Wortlaut; jede Karte, die die Markierungen selbst zeigt; und eine Warnung, falls kleine Gruppen nicht ausgeblendet werden. Gibt es Zitate oder solche Karten, setzen Sie das Häkchen bei **Ich habe die oben aufgeführten Zitate und Karten gelesen** – ohne es wird der Bericht nicht veröffentlicht. Ob ein Zitat oder eine Markierung hinausgehen darf, entscheiden Sie; der Dialog stellt sicher, dass Sie sie gesehen haben.
- Darunter stehen Dinge, die unfertig wirken würden, jeweils mit einer Schaltfläche: ein Block ohne Inhalt (**Block löschen**), eine Karte, die niemand beschrieben hat (**Block öffnen** und in einem Satz sagen, was sie zeigt – der Satz erscheint unter der Karte und wird von Screenreadern vorgelesen), ein fehlender Titel. Nichts davon hindert Sie am Veröffentlichen.
- Wählen Sie, **wer den Bericht öffnen kann** und ob die **Zahlen** live bleiben oder auf dem jetzigen Stand eingefroren werden.

Die Schaltflächen für Smartphone und Bildschirm oben zeigen den Bericht wie auf einem Smartphone oder auf einem Computer; **Vorschau** öffnet ihn in einem neuen Tab, genau so, wie ihn die Leserinnen und Leser erhalten.

## Ein PDF für die Sitzungsunterlagen

Klicken Sie unter **Seiteneinstellungen → Berichtsdatei** auf **PDF (A4)**. Das PDF wird im Hintergrund erstellt – bei einem Bericht mit mehreren Karten dauert das bis zu einer Minute – und öffnet sich, sobald es fertig ist. Es enthält denselben Text, dieselben Zahlen, Diagramme und Karten wie die Seite, in derselben Reihenfolge, mit der Adresse des Berichts und der Seitenzahl am Fuß jeder Seite; ein Block wird nie auf zwei Seiten aufgeteilt.

Das PDF eines **eingefrorenen** Berichts wird einmal erstellt: Danach zeigt seine veröffentlichte Seite neben „Datenstand“ einen Link **PDF**, für alle, die die Seite öffnen können. Das PDF eines **Live-Berichts** zeigt die Zahlen des Augenblicks, in dem Sie es anfordern, und wird von der Seite nicht verlinkt.

## Auf einer anderen Website, in Folien oder in einem Dokument zeigen

- **Den Bericht einbetten.** Kopieren Sie unter **Seiteneinstellungen → Auf einer anderen Website einbetten** den Code und fügen Sie ihn in die Seite Ihrer Website ein. Er zeigt immer den veröffentlichten Bericht und wächst auf dessen Höhe. Um nur ein Diagramm oder eine Karte auf eine Seite zu setzen, öffnen Sie diesen Block und kopieren Sie den Code unter **Diesen Block anderswo verwenden**. Der Code funktioniert, sobald der Bericht als öffentlich oder nicht gelistet veröffentlicht ist; tragen Sie unter **Websites, die ihn einbetten dürfen** Adressen ein, um ihn von anderen Websites fernzuhalten.
- **Ein Diagramm oder eine Karte als Bild, mit den Zahlen dazu.** In den Einstellungen eines Blocks lädt **PNG** den Block als Bild mit seinem Titel herunter und **CSV** seine Zahlen. **Diagramme und Karten (ZIP)** unter Seiteneinstellungen → Berichtsdatei liefert alle auf einmal.

Die Zahlen in einer CSV-Datei sind die, die die Seite zeigt: Eine Gruppe, die zu klein ist, um gezeigt zu werden, erscheint auch dort als „<3“, und eine Karte listet ihre Quadrate auf, nicht die Markierungen der Menschen – es sei denn, Sie haben sich entschieden, die Markierungen zu zeigen.

## Sehen, ob er gelesen wird

**Seiteneinstellungen → Leserschaft** zeigt, wie oft die Seite des Berichts geöffnet wurde, wie oft sie innerhalb einer anderen Website gezeigt wurde und wie oft ihr PDF heruntergeladen wurde – insgesamt und in den letzten 30 Tagen. Gezählt wird auf dem eigenen Server von Mapsurvey: Die Seite lädt kein Analyse-Skript, und über die Lesenden wird nichts gespeichert – es sind also „Aufrufe“, nicht „Personen“. Ihre eigenen Besuche und die Ihrer Kolleginnen und Kollegen werden nicht mitgezählt.

## Mit Tags gruppieren

Geben Sie dem Bericht unter **Seiteneinstellungen → Tags** dieselben Tags wie seinen Umfragen und Datensätzen („Riverside plan 2027“). Die Seite **Berichte** zeigt sie an und filtert nach einem Tag.

## Über Ihren Assistenten oder Ihren eigenen Code

Mit einem Assistenten, der mit Mapsurvey verbunden ist ([MCP-Server nutzen](/de/how-to/use-the-mcp-server/)), können Sie den Bericht selbst anfordern: „Entwirf aus der Riverside-Umfrage eine Zusammenfassung der Beteiligung, füge einen Absatz über die Brücke hinzu und zeig mir die Prüfungen“. Der Assistent entwirft nach denselben Regeln wie die Kacheln, schreibt die Blöcke, um die Sie bitten, und liest Ihnen die Zitate und die Karten mit Markierungen vor, bevor er veröffentlichen darf – ohne Ihr Ja kann er diese nicht veröffentlichen. Dieselben Operationen stehen in der [REST API](/de/reference/api/) unter `/reports` bereit. Bilder werden im Editor hinzugefügt.

## Ergebnis

Besucherinnen und Besucher sehen die Einleitung, die Blöcke in Ihrer Reihenfolge und – bei einer eingefrorenen Seite – ein Datum unter „Datenstand“. Bei kleinen Gruppen steht „Kleine Gruppen werden zum Schutz der Privatsphäre maskiert“; jeder Kartenblock zeigt ein Raster mit der Zahl der Teilnehmenden, die jedes Quadrat markiert haben, nie die einzelnen Punkte, Linien, Flächen oder Sprühpunkte; das Pop-up eines Quadrats listet die darin gegebenen Antworten auf die gewählten Unterfragen auf, kleine Gruppen maskiert. Nur bereinigte Antworten zählen: Antworten im Papierkorb, nicht freigegebene und zurückgestellte Antworten werden ausgelassen. Im Tarif Free trägt die Seite das Badge „Erstellt mit Mapsurvey“.

**Veröffentlichung zurücknehmen** nimmt die Seite vom Netz; die Adresse lässt sich von Besucherinnen und Besuchern nicht mehr öffnen.

## Verwandte Themen

- [Teilen und Zugriff](/de/reference/sharing-and-access/)
- [Fragetypen](/de/reference/question-types/) – welche Typen veröffentlicht werden können
- [Umfrageeinstellungen](/de/reference/survey-settings/) – die Dankeseite
