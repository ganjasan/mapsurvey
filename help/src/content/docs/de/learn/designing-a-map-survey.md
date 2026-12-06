---
title: Eine Kartenumfrage entwerfen
description: Zehn Gestaltungsregeln für kartenbasierte Umfragen, die Belege hinter jeder Regel und die vier Dinge, die laut Forschung trotzdem schiefgehen.
sidebar:
  order: 2
---

Eine Kartenumfrage scheitert auf eine Weise, wie es eine einfache Umfrage nicht tut: Sie kann fertig aussehen und nichts erheben. Die folgenden Regeln stammen aus der PPGIS-Forschung und aus den Umfragen, die mit Mapsurvey gelaufen sind. Sie werden mit ihren Quellen im Mapsurvey-Repository gepflegt, in [survey-design-rules.md](https://github.com/ganjasan/mapsurvey/blob/master/docs/research/survey-design-rules.md); dieser Essay erläutert sie.

## Mit Punkten beginnen, Flächen sparsam einsetzen

Punkte zu setzen ist für Laien einfacher und kostet pro Antwort weniger Mühe, als Flächen zu zeichnen. Brown und Kyttä (2014) halten das in ihrer Übersicht über PPGIS-Methoden fest ([*Key issues and research priorities for PPGIS*](https://doi.org/10.1016/j.apgeog.2013.11.004)) und zitieren Brown und Pullar (2012), die beides verglichen und feststellten, dass Punkte vergleichbare räumliche Informationen bei geringerer Belastung der Teilnehmenden liefern ([*An evaluation of the use of points versus polygons in PPGIS*](https://doi.org/10.1080/13658816.2011.585139)). Die Zahlen von Mapsurvey selbst bestätigen das: Über alle produktiven Umfragen hinweg werden Punktfragen von 32 % der Teilnehmenden beantwortet, die sie erreichen, Linien von 31 %, Flächen (Polygone) von 16,5 %, gegenüber 40–48 % bei Fragen ohne Karte. Ein Entwurf, der mit Flächen um sich wirft, sieht gründlich aus und erhebt wenig.

Stimmen Sie die Geometrie auf die Absicht ab (Alderton et al. 2026, [*Opportunities and next steps for advancing PPGIS methodology*](https://doi.org/10.1080/23748834.2026.2644000)): **Punkte** für besuchte Orte oder beobachtete Dinge, **Linien** für tatsächlich zurückgelegte Wege, **Flächen** für wahrgenommene Ausdehnungen, etwa „das Gebiet, das Sie als Ihre Nachbarschaft ansehen“. Die Mikroplanungsumfrage in Pszów nutzte alle drei, jede dort, wo sie passte: Pins dafür, wo Menschen warten, Linien für die Abkürzungen, die sie gehen, einen Umriss für das Gebiet, das die größte Veränderung braucht ([Mikroplanung im öffentlichen Raum](/de/use-cases/public-space-microplanning/)).

## Eine Kartenaufgabe pro Umfrage

Jede Kartenfrage ist ein eigener Arbeitsgang auf der Karte: den Ort finden, das Werkzeug wählen, das Objekt setzen, das Pop-up beantworten. Verlangen Sie eine Aufgabe, hängen Sie Unterfragen daran und lassen Sie die Teilnehmenden mehrere Objekte hinzufügen, wenn sie mehr zu sagen haben; „Markieren Sie bis zu drei Orte“ ist eine Aufgabe, nicht drei. Wenn eine Umfrage mehr als eine Aufgabe braucht, stellen Sie die wichtigste an den Anfang, denn mit jeder weiteren sinkt die Abschlussquote.

## Entscheiden, wessen Orte die Karte sammelt

Beobachtungsumfragen fragen die Teilnehmenden nach der Welt um sie herum; Selbstregistrierungsumfragen bitten sie, *sich selbst* auf die Karte zu setzen – ihren Betrieb, ihr Grundstück oder ihr Projekt. Beide teilen die Mechanik und brauchen eine entgegengesetzte Formulierung. Wenn die Zielgruppe selbst das ist, was kartiert wird, schreiben Sie in der zweiten Person, erfassen Sie ein Hauptobjekt pro teilnehmender Person und lassen Sie die Unterfragen diesen Ort beschreiben. Die ausführliche Begründung steht in [Was partizipative Kartierung ist](/de/learn/what-participatory-mapping-is/).

## Fragen, was Menschen bereits tun, nicht nur, was nicht stimmt

Eine Wiener Studie zur Sommerhitze (Seebauer et al. 2024, [*Feeling hot is being hot?*](https://doi.org/10.1016/j.scitotenv.2024.173952), n = 1.983) nimmt das Anpassungsverhalten – das, was Menschen bereits tun, um zurechtzukommen – als ersten Block in jede Analyse auf und stellt fest, dass die empfundene Belastung auch nach der Anpassung erhöht bleibt. Ohne diesen Block sehen „nicht betroffen“ und „kommt allein zurecht“ in den Daten gleich aus, und sie verlangen entgegengesetzte Reaktionen. Verallgemeinert: Fragen Sie, was die teilnehmende Person derzeit gegen das Problem unternimmt, nicht nur, ob es sie stört. „Wo warten Sie normalerweise?“ ergab in der Umfrage in Pszów den Ort mit der größten Übereinstimmung überhaupt.

## Erheben, was funktioniert, nicht nur, was kaputt ist

Lehnert et al. (2023) ließen Einwohnerinnen und Einwohner von Plzeň und Olomouc sowohl thermische „Hotspots“ als auch „Coolspots“ kartieren; das planungsrelevante Ergebnis war die ungleiche Verteilung der guten Orte, nicht der schlechten ([*Thermal comfort in urban areas on hot summer days and its improvement through participatory mapping*](https://doi.org/10.1016/j.landurbplan.2023.104713)). Eine Umfrage, die nur Beschwerden einsammelt, kann niemandem sagen, was zu schützen ist. Remington fragte zuerst nach geschätzten Orten, und 86 Einwohnerinnen und Einwohner setzten 274 Pins auf die Parks, Gärten und Wege, die sie erhalten sehen wollten ([Quartiersplan](/de/use-cases/neighbourhood-plan/)).

## Zugänglichkeit zu einem ausdrücklichen Attribut machen

Ein Ort, der Geld kostet, früh schließt, ohne Auto nicht erreichbar oder nicht barrierefrei ist, steht den Menschen nicht zur Verfügung, für die ein öffentlicher Plan gemacht wird. Eine Umfrage von 2025 zur Grünflächengerechtigkeit in Bochum baute auf dieser Unterscheidung auf ([Urban Forestry & Urban Greening](https://doi.org/10.1016/j.ufug.2025.128989)). Wenn es in der Umfrage um eine Ressource geht, fragen Sie danach, wie man sie erreicht, nicht nur danach, ob sie gefällt: „Wie kommen Sie hierher?“ als Unterfrage am Pin.

## Annahmen der Planenden in Fragen verwandeln

In der Studie von Lehnert et al. schlugen Bürgerinnen und Bürger Wasserelemente weit seltener vor, als die Planenden erwartet hatten. Wenn ein Auftrag eine Annahme darüber enthält, was Menschen wollen, formulieren Sie sie als Option, die gewählt oder verworfen werden kann, nicht als Struktur der Umfrage. „Wo würden Sie einen großen Schattenbaum pflanzen?“ setzt voraus, dass ein Baum gewünscht ist; „Was fehlt hier?“ mit „Schatten“, „Sitzgelegenheiten“ und „Unterstand“ als Optionen lässt die Daten das sagen. Pszów fragte beides, und Unterstand und Sitzgelegenheiten wurden häufiger genannt als alles andere.

## Von geringer Kartenkompetenz und lückenhafter Ortskenntnis ausgehen

PPGIS setzt räumliches Vorstellungsvermögen, digitale Kompetenz, Kartenlesen und Vertrautheit mit dem Ort voraus und schließt damit kleine Kinder, manche ältere Menschen und Neuzugezogene aus (Alderton et al. 2026; Laborgne und Klöcker 2023 berichten genau das aus einer Umfrage zur Hitzeentlastung in Karlsruhe, [*Exploring PPGIS as a way of digital participation*](https://doi.org/10.1007/978-3-031-32664-6_15)). Zwei Folgen für einen Entwurf: Halten Sie die Kartenaufgabe einzeln und eindeutig, und stellen Sie sicher, dass die Umfrage auch von jemandem brauchbare Antworten liefert, der die Karte nie anrührt. In der Umfrage zu den Abfallbehältern in Whitehouse tippten die Einwohnerinnen und Einwohner zunächst auf die Karte statt auf die Schaltfläche zum Setzen, und der Gemeinderat benannte die Aufforderung mitten in der Umfrage um ([Wohin mit den Abfallbehältern](/de/use-cases/where-to-put-the-bins/)). Eine Referenzebene mit dem, was bereits vorhanden ist, gibt Orientierung.

## Pflichtfelder auf ein Minimum beschränken

Selbstselektierte Online-Beteiligung ist ohnehin zu den Engagierten hin verzerrt, und internetbasiertes PPGIS mit zufälliger Haushaltsstichprobe erreicht im Durchschnitt 13–15 % Rücklauf (Brown und Kyttä 2014). Pflichtfragen, die sich wie ein Verhör anfühlen, kosten Antworten gerade von den schwerer erreichbaren Menschen. Machen Sie allenfalls die Kartenaufgabe zur Pflicht; sonst nichts. Stellen Sie demografische Angaben ans Ende und nehmen Sie hin, dass manche sie nicht ausfüllen.

## Geschlossene Antworten bevorzugen, aber eine Tür offen lassen

Auswahl-, Mehrfachauswahl- und Bewertungsfragen werden häufiger beantwortet als Freitext und lassen sich ohne manuelle Codierung aggregieren; die vier Gründe für einen Abfallbehälter in Whitehouse ergaben eine Tabelle, die der Gemeinderat an einem Abend lesen konnte. Behalten Sie ein oder zwei offene Fragen für das, was die Optionsliste nicht abdeckt; dort stecken die Überraschungen. Die offene Frage in Remington nach einem typischen Tag in zehn Jahren erhielt 115 Antworten, und die gesperrte Brücke, die die Kartierung dominierte, tauchte in 32 davon ungefragt auf.

## Nur fragen, worauf die erstellende Person reagieren kann

Demografische Angaben sind ihre Länge nur wert, wenn die Ergebnisse danach aufgeschlüsselt werden. Jede Frage, deren Sinn eine teilnehmende Person nicht erkennt, ist eine Gelegenheit, die Umfrage abzubrechen. Benennen Sie, bevor Sie eine Frage hinzufügen, die Entscheidung, die sie verändert; gibt es keine, streichen Sie die Frage.

## Was laut Forschung trotzdem schiefgeht

Es lohnt sich, das einem Auftraggeber zu sagen, bevor er es selbst entdeckt.

- **Die Stichprobe, nicht die Software, ist das Problem der Datenqualität.** Brown und Kyttä behandeln das Stichprobendesign als den zentralen Faktor dafür, ob PPGIS-Daten eine Entscheidung legitim stützen können. Brown, Kelly und Whitall (2014) verglichen in einer Umfrage zu öffentlichem Land eine zufällige Haushaltsstichprobe mit freiwillig Teilnehmenden und stellten fest, dass die beiden „Öffentlichkeiten“ unterschiedlich kartierten ([*Which 'public'? Sampling effects in PPGIS and VGI*](https://doi.org/10.1080/09640568.2012.741045)). Zählen Sie die Antworten, nicht die Aufrufe des Links: Aus den 350 Aufrufen in Remington wurden 146 abgeschlossene Umfragen.
- **Die digitale Kluft schließt die Zielgruppe aus.** Ein Plan für ältere, kranke und isolierte Menschen richtet sich an diejenigen, die eine Online-Karte am wenigsten wahrscheinlich beantworten. Machen Sie PPGIS zu einem Kanal unter mehreren; persönlich ausgeteilte Papierexemplare sind Teil des Konzepts, keine Notlösung.
- **Selbst eingetragene Geometrie muss bereinigt werden.** Rechnen Sie mit Pins im Fluss und mit Flächen, die die ganze Stadt bedecken; planen Sie vor der Auswertung einen Durchgang für Ausreißer ein (Alderton et al. 2026).
- **Ergebnisse, die verschwinden, zerstören die nächste Runde.** Teilnehmende wenden sich ab, wenn ihre Rolle rein informativ ist (Brown und Kyttä 2014). Sagen Sie auf der ersten Seite, was mit den Antworten geschieht, und veröffentlichen Sie die Ergebnisse dort, wo die Teilnehmenden sie finden können.

## Wenn Sie die Umfrage aufbauen

Der erste Pin ist [Eine Kartenfrage hinzufügen](/de/how-to/add-a-map-question/); die Attribute daran sind [Unterfragen hinzufügen](/de/how-to/add-sub-questions/); die vorhandene Infrastruktur unter der Karte ist [Eine Referenzebene hinzufügen](/de/how-to/add-a-reference-layer/). Wie Sie Pflichtfelder auf ein Minimum beschränken und trotzdem Folgefragen stellen, lesen Sie unter [Eine Frage an eine Bedingung knüpfen](/de/how-to/make-a-question-conditional/). Die Formulierung der Fragen selbst ist Thema des nächsten Essays, [Fragen formulieren, die sich auf einer Karte beantworten lassen](/de/learn/writing-map-questions/).
