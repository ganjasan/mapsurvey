---
title: Fragen formulieren, die sich auf einer Karte beantworten lassen
description: Wie Sie eine Kartenaufgabe formulieren, Folgefragen zu Attributen machen, Auswahllisten aufbauen und eine Umfrage so kurz halten, dass sie sich auf dem Smartphone abschließen lässt.
sidebar:
  order: 3
---

Eine Kartenfrage wird beantwortet, indem man etwas tut, nicht indem man liest und ankreuzt. Die Formulierung muss der teilnehmenden Person sagen, was sie tun soll, wo, und was gefragt wird, sobald sie es getan hat. Dieser Essay behandelt die Formulierung der Kartenaufgabe, die Unterfragen an jedem Objekt, die Auswahllisten dahinter, den Bildschirm, auf dem all das erscheint, und die beiden Einschränkungen, die alles andere überlagern: Länge und Smartphone.

## Der Bildschirm der Teilnehmenden

Gestaltungsregeln ergeben nur vor dem Hintergrund der tatsächlichen Oberfläche Sinn. Wer an einer Mapsurvey-Umfrage teilnimmt, öffnet eine Seite mit den Fragen auf der einen und einer Karte auf der anderen Seite. Was Sie wissen sollten, aus Teil 1 von [survey-design-rules.md](https://github.com/ganjasan/mapsurvey/blob/master/docs/research/survey-design-rules.md):

- **Ein Abschnitt ist ein Bildschirm.** Die Teilnehmenden wechseln mit **Weiter** zwischen den Abschnitten. Ein langer Abschnitt bedeutet langes Scrollen, nicht mehr Seiten; ein Abschnitt mit zwölf Fragen sind also zwölf Fragen auf einem Bildschirm.
- **Kartenfragen werden auf der Karte beantwortet.** Die teilnehmende Person setzt einen Marker (Punkt), zeichnet einen Weg (Linie) oder zeichnet eine Fläche (Polygon). Eine Kartenfrage nimmt mehrere Objekte an.
- **Unterfragen öffnen sich in einem Pop-up am Objekt**, das die teilnehmende Person gerade gesetzt hat. Sie sind die einzige Möglichkeit, einem Ort Attribute zuzuordnen.
- **Die Namen der Unterfragen werden beim Export zu Spaltennamen.** Eine Unterfrage mit dem Namen „Was stimmt hier nicht?“ wird zu dieser Spalte im GIS der auswertenden Person. Das ist die Benennungsentscheidung mit der größten Hebelwirkung in der ganzen Umfrage.
- **Skalenfragen leiten ihre Skala aus ihren Auswahlcodes ab**, die ganze Zahlen in aufsteigender Reihenfolge sein müssen.
- **Eine mehrsprachige Umfrage braucht jede Frage in jeder Sprache**, sonst erhält die teilnehmende Person stillschweigend die Hauptsprache.

Alle Einzelheiten zu jedem Typ finden Sie unter [Fragetypen](/de/reference/question-types/).

## Die Kartenaufgabe formulieren

Die Aufgabe besteht aus einem Verb, einer Geometrie und einer einzigen Sache: „Markieren Sie, wo Sie normalerweise warten.“ „Zeichnen Sie die Abkürzung, die Sie tatsächlich gehen.“ „Umreißen Sie das Gebiet, das die größte Veränderung braucht.“ Wer die Frage liest, sollte wissen, ob ein Punkt zu setzen, ein Weg nachzuzeichnen oder eine Form zu zeichnen ist und wie viele davon gewünscht sind („bis zu drei Orte“).

Zwei Befunde aus der allgemeinen Umfragemethodik lassen sich auf die Karte übertragen. Tourangeau, Rips und Rasinski (2000) beschreiben das Antworten als vier Schritte: die Frage verstehen, das Relevante abrufen, urteilen und die Antwort an das Format anpassen ([*The psychology of survey response*](https://doi.org/10.1017/CBO9780511819322)); eine Kartenfrage, die schon im ersten Schritt vage ist („Wo sind die Probleme?“), erzeugt Pins, die niemand deuten kann. Krosnick (1991) beschreibt *Satisficing*, das Ausweichen auf eine gerade noch ausreichende Antwort, wenn die Aufgabe schwer oder lang ist ([*Response strategies for coping with the cognitive demands of attitude measures*](https://doi.org/10.1002/acp.2350050305)); auf einer Karte ist Satisficing ein Pin, der in der Mitte des Bildschirms abgesetzt wird. Fragen Sie also nach etwas, das die teilnehmende Person erlebt hat: „der Weg, den Sie gehen“, nicht „der beste Weg“.

Vermeiden Sie zwei Formulierungen. „Wo wünschen Sie sich Verbesserungen?“ hat keine Antwort, die nicht „überall“ lautet. Und eine Frage mit zwei Gegenständen („Markieren Sie Orte, die geschätzt werden oder unsicher sind“) erzeugt eine einzige Ebene von Pins, die sich nicht auseinanderhalten lassen; machen Sie daraus zwei Fragen oder eine Unterfrage.

## Unterfragen sind Attribute

Alles, was eine teilnehmende Person über einen Ort sagt, ist eine Unterfrage zu diesem Ort, und jede Unterfrage ist eine Spalte. Benennen Sie sie so, wie die auswertende Person sie lesen wird: „Grund“, „Was fehlt“, „Wie oft“, nicht „Q3b“ und kein ganzer Satz. Beschränken Sie jede auf ein einziges Attribut. Ein Pin mit drei Unterfragen – einer Auswahlliste, einer Bewertung und einem optionalen Kommentar – ist ungefähr die Grenze, bevor das Pop-up zum Formular wird.

Die Umfrage in Remington verlangte zu jedem Pin eine kurze Erläuterung, und 717 Erläuterungen machten aus einer Punktkarte etwas, das Planende zitieren konnten ([Quartiersplan](/de/use-cases/neighbourhood-plan/)). Die Umfrage in Pszów stellte „Was fehlt hier?“ als Liste von Kontrollkästchen an den Pin für den Warteort, und 33 von 53 Antworten nannten einen Unterstand ([Mikroplanung im öffentlichen Raum](/de/use-cases/public-space-microplanning/)). In beiden Fällen: ein Pop-up, ein Attribut nach dem anderen.

Wenn eine Folgefrage nur für manche Antworten gilt (ein Kommentarfeld nach „Sonstiges“, eine Bewertung der Schwere nach „Verschmutzung hier“), knüpfen Sie sie an eine Bedingung, statt sie allen zu zeigen; siehe [Eine Frage an eine Bedingung knüpfen](/de/how-to/make-a-question-conditional/).

## Auswahllisten

Eine Auswahlliste sollte vollständig sein, bei Einfachauswahl überschneidungsfrei, kurz und in den Worten der Teilnehmenden geschrieben. Vier bis sieben Optionen sind auf dem Smartphone der übliche Rahmen; bei einer Liste, in der man innerhalb eines Pop-ups scrollen muss, gehen die unteren Optionen verloren. Bringen Sie die Optionen in eine sinnvolle Reihenfolge (Häufigkeit, Schwere oder die Reihenfolge, in der Planende darauf reagieren werden), nicht alphabetisch – es sei denn, die Liste ist so lang, dass Menschen darin suchen.

Bevorzugen Sie geschlossene Antworten, weil sie häufiger beantwortet werden und sich ohne Codierung von Hand aggregieren lassen, und lassen Sie eine Tür offen: ein „Sonstiges“ mit Kommentar oder eine offene Frage am Ende. Die Umfrage zu den Abfallbehältern in Whitehouse hatte vier Gründe und einen optionalen Kommentar; die vier Gründe lieferten dem Gemeinderat seine Tabelle, und die Kommentare sagten ihm, warum eine bestimmte Ecke wichtig war ([Wohin mit den Abfallbehältern](/de/use-cases/where-to-put-the-bins/)).

Zwei mechanische Regeln. Wenn eine Frage eine Skala ist (Bewertung, Bereich), sind ihre Auswahlcodes die Skala: ganze Zahlen, aufsteigend, also „1 = sehr unsicher“ bis „5 = sehr sicher“. Und „neutral“ gehört in die Mitte, „weiß nicht“ ans Ende, außerhalb der Skala; ein „weiß nicht“ mit dem Code 3 ist ein Fehler in den Daten.

## Länge

Galesic und Bosnjak (2009) variierten zufällig die angekündigte Länge einer Web-Umfrage und stellten fest, dass längere Umfragen niedrigere Start- und Abschlussquoten hatten und dass die Antworten auf Fragen, die spät in einer langen Umfrage standen, kürzer und einförmiger ausfielen ([*Effects of questionnaire length on participation and indicators of response quality in a web survey*](https://doi.org/10.1093/poq/nfp031)). Eine Kartenaufgabe wiegt schwerer als ein Häkchen, das Budget ist also kleiner als bei einer einfachen Umfrage. Die Umfragen in den Anwendungsfällen dauerten im Median 90 Sekunden (ein Pin, ein Grund), sieben Minuten (sechs Kartenaufgaben und eine Seite mit demografischen Angaben) und etwa 18 Minuten (neun Seiten, drei Kartenfragen, mehrere offene Fragen); die ersten beiden wurden von den meisten abgeschlossen, die sie begonnen hatten, die dritte von 146 der 350 Personen, die den Link geöffnet hatten.

Ordnen Sie nach Priorität, nicht nach Logik: Die Kartenaufgabe, für die es die Umfrage gibt, kommt zuerst, die demografischen Angaben zuletzt. Wenn die Umfrage lang ist, weil der Auftraggeber vieles wissen will, kürzen Sie oder teilen Sie sie in zwei Umfragen auf.

## Mobilgeräte

Die meisten Teilnehmenden nutzen ein Smartphone: 38 von 39 in Whitehouse, sieben von zehn in Remington, „überwiegend“ in Pszów. Antoun, Couper und Conrad (2017) verglichen dieselbe Web-Umfrage auf Smartphones und PCs und stellten fest, dass die Antwortqualität weitgehend ähnlich war, Freitextantworten auf Smartphones aber kürzer ausfielen und das Ausfüllen länger dauerte ([*Effects of mobile versus PC web on survey response quality*](https://doi.org/10.1093/poq/nfw088)). Bei einer Kartenumfrage kommen auf dem Smartphone ein kleiner Bildschirm hinzu, den sich Karte und Fragen teilen, ein Finger statt eines Mauszeigers und oft ein Spaziergang, der gerade im Gang ist. Was daraus für die Formulierung folgt:

- Eine Kartenaufgabe pro Bildschirm, und der Aufgabensatz so kurz, dass er sich lesen lässt, ohne die Karte wegzuscrollen.
- Sagen Sie, worauf zu tippen ist. „Tippen Sie auf **Place a marker** („Marker setzen“) und dann auf die Karte“ ist auf einem 6-Zoll-Bildschirm nicht herablassend; es ist die Anweisung, die der Gemeinderat von Whitehouse nachträglich ergänzen musste.
- Bevorzugen Sie Auswahl gegenüber Tippen. Ein optionaler Kommentar ist in Ordnung; ein verpflichtender Absatz ist es nicht.
- Rechnen Sie damit, dass Pins ungenauer sind als am Desktop, und verlangen Sie keine Genauigkeit, die die teilnehmende Person nicht liefern kann („Markieren Sie genau den Laternenmast“).
- Sehen Sie sich die Umfrage vor dem Veröffentlichen in der Vorschau auf einem Smartphone an, nicht nur im Editor.

## Wenn Sie die Umfrage aufbauen

Die Kartenaufgabe selbst ist [Eine Kartenfrage hinzufügen](/de/how-to/add-a-map-question/); die Attribute an jedem Objekt sind [Unterfragen hinzufügen](/de/how-to/add-sub-questions/); die vollständige Liste der Typen und ihres Verhaltens beim Export steht in [Fragetypen](/de/reference/question-types/) und [Exporte](/de/reference/exports/). Um zu sehen, wie die Spaltennamen ausfallen, bevor die Teilnehmenden kommen, veröffentlichen Sie für eine Testgruppe, antworten Sie einmal und führen Sie [Antworten exportieren](/de/how-to/export-responses/) aus.
