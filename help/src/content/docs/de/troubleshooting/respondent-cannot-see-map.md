---
title: Die Karte ist leer oder grau
description: Eine teilnehmende Person sieht ein leeres graues Feld, eine Karte ohne Hintergrundkacheln oder gar nichts an der Stelle, an der die Kartenfrage stehen sollte.
sidebar:
  order: 60
---

Eine teilnehmende Person meldet ein graues Rechteck, eine Karte mit Markierungen, aber ohne Straßen oder Luftbilder dahinter, oder eine leere Fläche an der Stelle, an der die Umfrage stehen sollte, wenn sie in eine andere Website eingebettet ist.

## Warum das passiert

Die Karte wird im Browser der teilnehmenden Person aus mehreren Quellen gezeichnet, und jede davon kann auf deren Seite blockiert sein.

- **Hintergrundkacheln sind blockiert.** Die Grundkarten „Straßen“ und „Topografie“ kommen von Mapbox, „Satellit“ von Esri. Ein Firmennetzwerk, ein strenger Werbeblocker oder eine Datenschutz-Erweiterung lässt die Markierungen über einem grauen Hintergrund zurück.
- **Die Kartenbibliothek ist blockiert.** Der Kartencode wird von unpkg.com und cdnjs.cloudflare.com geladen; sind diese blockiert, bleibt der Kartenbereich leer.
- **Die Umfrage ist auf einer Website eingebettet, die sie nicht in einem Frame anzeigen darf.** Wenn **Sites allowed to embed** („Websites, die einbetten dürfen“) auf der Seite zum Teilen bestimmte Websites aufführt, erhält eine Seite auf jedem anderen Host einen leeren Frame. Eine Host-Seite, die über einfaches `http://` ausgeliefert wird, kann die Umfrage ebenfalls nicht in einem Frame anzeigen.
- **Drittanbieter-Cookies sind in der Einbettung blockiert.** Die Umfrage wird angezeigt, aber Antworten bleiben von Seite zu Seite nicht erhalten.
- **Der Browser ist veraltet.** Browser, die mehrere Jahre alt sind, führen den Kartencode nicht aus.
- **Selbst gehostete Installation ohne Karten-Token.** „Straßen“ und „Topografie“ benötigen ein Mapbox-Zugriffstoken in der Konfiguration.

## Was Sie tun können

1. Bitten Sie die teilnehmende Person, den Umfragelink direkt zu öffnen, außerhalb jeder Einbettung, in einem aktuellen Browser. Wenn die Karte dort erscheint, liegt die Ursache in der Einbettung oder in den Erweiterungen.
2. Bitten Sie sie, Werbeblocker und Datenschutz-Erweiterungen für die Umfrageseite zu deaktivieren oder ein anderes Netzwerk zu versuchen.
3. Wenn die Umfrage eingebettet ist, öffnen Sie die Seite zum Teilen und prüfen Sie **Sites allowed to embed**. Fügen Sie den Host der einbettenden Seite hinzu und klicken Sie auf **Save allowed sites** („Erlaubte Websites speichern“), oder lassen Sie die Liste leer, damit jede Website einbetten kann. Die Host-Seite muss `https://` verwenden. Siehe [Eine Umfrage einbetten](/de/how-to/embed-a-survey/).
4. Wenn Antworten innerhalb einer Einbettung zwischen den Seiten verloren gehen, bitten Sie die teilnehmende Person, den Link direkt zu öffnen.
5. Setzen Sie auf einer selbst gehosteten Instanz das in der README des Projekts beschriebene Mapbox-Token und starten Sie neu.

## Wenn es weiterhin passiert

[Kontaktieren Sie den Support](https://mapsurvey.org/?support=1) mit dem Umfragelink, dem Browser und dem Gerät der teilnehmenden Person, der Angabe, ob die Umfrage direkt oder eingebettet (und wo) geöffnet wurde, und einem Screenshot. Die erste rote Zeile in der Entwicklerkonsole des Browsers verrät uns, welche Anfrage blockiert wurde.
