---
title: Was partizipative Kartierung ist und wann sie einer einfachen Umfrage überlegen ist
description: Woher PPGIS kommt, was ein Ort einer Antwort hinzufügt und in welchen Fällen eine Karte das falsche Werkzeug ist.
sidebar:
  order: 1
---

Eine partizipative Kartenumfrage bittet Menschen, mit einem Ort zu antworten. Statt „Wie sicher fühlen Sie sich beim Überqueren der Hauptstraße?“ heißt es „Markieren Sie, wo das Überqueren schwierig oder unsicher ist“, und die Antwort ist ein Pin, eine gezeichnete Route oder eine umrissene Fläche, versehen mit ein paar Worten. Dieser Essay handelt von dieser Praxis: woher sie kommt, was der Ort hinzufügt, wer sie wofür einsetzt und wann eine Karte der Antwort im Weg steht.

## Woher die Praxis kommt

Der Begriff *Public Participation GIS* (PPGIS) stammt aus der Mitte der 1990er-Jahre, als Geoinformationssysteme noch Werkzeuge für Fachleute waren und die Frage lautete, wie Gemeinschaften Zugang zu ihnen bekommen könnten. Die Standardübersicht ist Sieber (2006), [*Public participation geographic information systems: a literature review and framework*](https://doi.org/10.1111/j.1467-8306.2006.00702.x). Sie fasst PPGIS als den Einsatz von GIS, um die Beteiligung der Öffentlichkeit an der Politik zu verbreitern und den Zielen zivilgesellschaftlicher Organisationen zu dienen, und ordnet das Feld danach, wer die Daten hält, wer die Werkzeuge hält und wozu die Beteiligung dient.

Zwei Entwicklungen haben aus diesem Rahmen etwas gemacht, das eine Stadt innerhalb einer Woche durchführen kann. Die eine ist die finnische „softGIS“-Forschungslinie, bei der Einwohnerinnen und Einwohner Erfahrungswissen – die Orte, die sie schätzen oder meiden – auf einer Online-Karte markieren und die Markierungen neben Registerdaten ausgewertet werden (Kyttä et al. 2013, [*Towards contextually sensitive urban densification*](https://doi.org/10.1016/j.landurbplan.2013.01.008)). Die andere sind zwei Jahrzehnte Kartierung von Ortswerten in der Flächen- und Naturschutzplanung, zusammengefasst in Brown, Reed und Raymond (2020), [*Mapping place values: 10 lessons from two decades of public participation GIS empirical research*](https://doi.org/10.1016/j.apgeog.2020.102156). Das Referenzwerk zu Methoden, Stichproben und Datenqualität ist Brown und Kyttä (2014), [*Key issues and research priorities for public participation GIS (PPGIS)*](https://doi.org/10.1016/j.apgeog.2013.11.004).

Eine benachbarte Tradition sind freiwillig erhobene Geoinformationen (Volunteered Geographic Information): Goodchild (2007) beschrieb [Bürgerinnen und Bürger als Sensoren](https://doi.org/10.1007/s10708-007-9111-y), und Haklay (2013) gab der Bürgerwissenschaft eine [Typologie der Beteiligung](https://doi.org/10.1007/978-94-007-4587-2_7), vom Beisteuern von Beobachtungen bis zum Festlegen der Forschungsfrage. Eine Wildtierzählung, die als Kartenumfrage läuft, steht in dieser Tradition; ein Nachbarschaftsplan steht in der PPGIS-Tradition. Die Mechanik ist dieselbe.

Seien Sie ehrlich, wo das auf der älteren Leiter der Beteiligung steht (Arnstein 1969, [*A ladder of citizen participation*](https://doi.org/10.1080/01944366908977225)). Eine Kartenumfrage ist Konsultation: Menschen informieren eine Entscheidung, die jemand anderes trifft. Sie ist keine Mitentscheidung, und die Karte ändert daran nichts. Was sie ändert, ist die Qualität der Information.

## Was das „Wo“ dem „Was“ hinzufügt

Eine einfache Umfrage liefert Häufigkeiten: 64 % der Teilnehmenden fühlen sich irgendwo beim Überqueren unsicher. Mit „irgendwo“ kann eine Planerin oder ein Planer nichts anfangen. Eine Kartenumfrage liefert Orte, und die Orte vieler Menschen verdichten sich zu Übereinstimmung. In der Umfrage zum Nachbarschaftsplan von Remington setzten 85 Einwohnerinnen und Einwohner 214 Pins für Orte, an denen das Fortkommen schwierig ist; 20 davon, von 17 verschiedenen Personen, landeten auf einer einzigen Kreuzung. Das ist ein Befund, den ein Plan benennen kann. Siehe den Fall [Quartiersplan](/de/use-cases/neighbourhood-plan/).

Das Zweite, was eine Karte hinzufügt, ist Genauigkeit ohne lange Frage. Ein einzelner Pin mit der Unterfrage „Was stimmt hier nicht?“ sagt mehr als eine ganze Batterie von Bewertungsskalen zum Straßennetz, und die Teilnehmenden beantworten sie in der Regel, weil sie den Ort vor Augen haben. Brown und Pullar (2012) verglichen Punkte und Flächen (Polygone) bei der Kartierung von Ortswerten und stellten fest, dass Punkte vergleichbare räumliche Informationen bei geringerem Aufwand für die Teilnehmenden liefern ([*An evaluation of the use of points versus polygons in PPGIS*](https://doi.org/10.1080/13658816.2011.585139)). Deshalb beginnen die meisten Kartenumfragen mit Pins.

Das Dritte ist, dass die Karte den Teilnehmenden zeigen kann, was bereits vorhanden ist. Vierzehn vorhandene Hundekotbehälter, auf der Karte eingezeichnet, machten aus „Wo sollte ein Behälter stehen?“ die Frage „Wo ist eine Lücke?“, und die Pins landeten in den Lücken ([Wohin mit den Abfallbehältern](/de/use-cases/where-to-put-the-bins/)). Rall, Hansen und Pauleit (2019) berichten denselben Mehrwert für die Planung grüner Infrastruktur: Einwohnerinnen und Einwohner verorten Nutzungen und Qualitäten, die eine Bestandsaufnahme durch Fachleute nicht erfasst ([*The added value of public participation GIS for urban green infrastructure planning*](https://doi.org/10.1016/j.ufug.2018.06.016)).

## Wessen Orte die Karte sammelt

Zwei Umfrageformen teilen dieselbe Mechanik und brauchen eine entgegengesetzte Rahmung. In einer **Beobachtungsumfrage** berichten die Teilnehmenden über die Welt um sie herum: besuchte Orte, gesehene Probleme, zurückgelegte Wege. In einer **Selbstregistrierungsumfrage** setzen die Teilnehmenden *sich selbst* auf die Karte – ihren Betrieb, ihr Grundstück oder ihre Initiative –, um ein Verzeichnis aufzubauen. Die zweite Form ist in der zweiten Person geschrieben („Tragen Sie Ihr Unternehmen ein“), erfasst ein Hauptobjekt pro teilnehmender Person, und ihre Unterfragen beschreiben den eigenen Ort der teilnehmenden Person. Die Gestaltungsregeln hinter dieser Website dokumentieren ein Umfragekonzept für ein Verzeichnis lokaler Betriebe, das in der Beobachterrahmung entworfen wurde („Wie oft kaufen Sie bei lokalen Betrieben ein?“) und von Hand umgeschrieben werden musste. Wenn die Zielgruppe selbst das ist, was kartiert wird, handelt es sich um eine Selbstregistrierungsumfrage. Siehe Regel 2a in [survey-design-rules.md](https://github.com/ganjasan/mapsurvey/blob/master/docs/research/survey-design-rules.md).

## Wofür sie eingesetzt wird

- **Planungskonsultationen.** Eine Vereinigung von Stadtplanerinnen und Stadtplanern kartierte, wo Menschen warten, welche Abkürzungen sie gehen und was rund um einen Busbahnhof erhalten bleiben soll, bevor ein einziger Entwurf gezeichnet war ([Mikroplanung im öffentlichen Raum](/de/use-cases/public-space-microplanning/)).
- **Nachbarschaftspläne.** Ein Bürgerverein fragte die Einwohnerinnen und Einwohner nach geschätzten Orten, nach Orten, die Aufmerksamkeit brauchen, und nach Orten, an denen das Fortkommen schwierig ist – als Grundlage für einen Zehnjahresplan ([Quartiersplan](/de/use-cases/neighbourhood-plan/)).
- **Standortentscheidungen.** Ein Gemeinderat fand in neun Tagen heraus, wo Abfallbehälter fehlten ([Wohin mit den Abfallbehältern](/de/use-cases/where-to-put-the-bins/)).
- **Campus- und Studierendenstudien.** PPGIS ist eine Standardmethode für Abschlussarbeiten; eine Kartenumfrage exportiert GeoJSON und CSV, die direkt in QGIS oder R übernommen werden können.
- **Bürgerwissenschaft.** Eine Stadt ersetzte bei einer Wildtierzählung die Routenkarten auf Papier durch Pins, die auf dem Smartphone gesetzt werden ([Citizen-Science-Zählung](/de/use-cases/citizen-science-count/)).

## Wann Sie keine Karte verwenden sollten

Eine Karte kostet etwas. Jede Kartenaufgabe ist Arbeit, und die Teilnehmenden überspringen sie häufiger als jede andere Art von Frage: Bei Mapsurvey werden Punktfragen von etwa einem Drittel der Teilnehmenden beantwortet, die sie erreichen, Flächen von einem Sechstel, gegenüber 40–48 % bei Fragen ohne Karte. Zahlen Sie diesen Preis nur, wenn der Ort die Antwort ist. Anzeichen dafür, dass er es nicht ist:

- **Die Frage hat kein „Wo“.** Zufriedenheit mit einer Dienstleistung, Prioritäten im Haushalt, wie oft jemand einen Ort besucht: Stellen Sie das als einfache Fragen, gern in derselben Umfrage, aber nicht auf der Karte.
- **Von den Teilnehmenden kann nicht erwartet werden, dass sie den Ort kennen.** PPGIS setzt Vertrautheit mit dem Gebiet, Kartenlesen und digitale Kompetenz voraus und schließt damit kleine Kinder, manche ältere Menschen und Neuzugezogene aus (Alderton et al. 2026, [*Opportunities and next steps for advancing PPGIS methodology*](https://doi.org/10.1080/23748834.2026.2644000); Laborgne und Klöcker 2023 berichten das aus einer Umfrage zur Hitzeentlastung in Karlsruhe, [*Exploring PPGIS as a way of digital participation*](https://doi.org/10.1007/978-3-031-32664-6_15)).
- **Die Zielgruppe ist offline.** Ein Hitzeaktionsplan ist für ältere, kranke und isolierte Menschen gedacht – für diejenigen, die eine Online-Karte am wenigsten wahrscheinlich beantworten. Eine Online-Karte kann ein Kanal sein, nicht der einzige.
- **Der Ort würde die Person identifizieren.** „Markieren Sie Ihr Zuhause“ ist eine Offenlegung, kein Datenpunkt. Fragen Sie nach dem Gebiet, oder fragen Sie gar nicht.
- **Der Ort wird nicht verwendet.** Kahila-Tani, Kyttä und Geertman (2019) untersuchten 203 Kartenumfrage-Projekte und stellten fest, dass das Erheben der Daten der Teil war, der funktionierte; sie in den Plan zu bringen, war der schwache Schritt ([*Does mapping improve public participation?*](https://doi.org/10.1016/j.landurbplan.2019.02.019)). Wenn niemand das GeoJSON öffnen wird, ist eine einfache Umfrage ehrlicher, und die Zeit der Teilnehmenden ist besser genutzt.

Wenn der Ort die Antwort ist und die Zielgruppe ihn angeben kann, ist eine Kartenumfrage einer einfachen Umfrage überlegen, weil sie etwas liefert, was eine einfache Umfrage nicht liefern kann: einen Ort, über den sich mehrere Menschen einig sind, mitsamt ihren Gründen.

## Wenn Sie die Umfrage aufbauen

Beginnen Sie mit dem Tutorial unter [Erste Schritte](/de/start-here/), das aus einem leeren Arbeitsbereich eine Umfrage mit einer einzigen Kartenaufgabe aufbaut. Der nächste Essay, [Eine Kartenumfrage entwerfen](/de/learn/designing-a-map-survey/), legt die Regeln und die Belege dahinter dar; [Eine Kartenfrage hinzufügen](/de/how-to/add-a-map-question/) ist die Anleitung für den ersten Pin.
