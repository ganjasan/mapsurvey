---
title: Kartenstile
description: Die Hintergrundkarten unter Ihren Umfragen – die fünf Vorgaben, Ihre eigenen Kopien davon und wie Sie einen Stil in einer Umfrage auswählen.
sidebar:
  order: 78
---

Jede Umfragekarte, online und auf dem gedruckten Formular, liegt auf einem **Kartenstil**. Die Stile Ihres Arbeitsbereichs liegen an einem Ort – **Kartenstile** in der Seitenleiste unter *Bibliothek* –, und jeder davon kann in jeder Umfrage ausgewählt werden.

## Was es gibt

- **Straßen**, **Satellit**, **Topografie** – die Hintergrundkarten für allgemeine Zwecke.
- **Papier A** – eine klare Straßenkarte für den Druck: weißer Grund, Straßen mit Kontur und Namen, keine Ladensymbole, Städtenamen nur bei kleinem Maßstab. Eine Stiftmarkierung bleibt auch auf einer Graustufenkopie sichtbar.
- **Papier B** – die Karte für die Planung: weiße Straßen, fette Straßennamen, hellgrüne Parks, blaugrünes Wasser.
- **Your styles** („Ihre Stile“) – Kopien, die Sie angelegt haben, unter Ihren eigenen Namen.

Jede Karte zeigt einen Ausschnitt der Karte rund um Ihre neueste Umfrage und wie viele Ihrer Umfragen den Stil verwenden.

## Einen Stil für eine Umfrage auswählen

1. Öffnen Sie die **Einstellungen** der Umfrage und suchen Sie **Hintergrundkarten**.
2. Haken Sie die Stile an, zwischen denen Teilnehmende wechseln dürfen, und wählen Sie die **Standard-Hintergrundkarte**.
3. Ein einzelner Abschnitt kann eine andere Hintergrundkarte verwenden: Öffnen Sie die Kartenauswahl des Abschnitts und stellen Sie **Hintergrundkarte überschreiben** ein.

Das gedruckte Formular verwendet denselben Stil wie der Abschnitt, den es druckt.

## Einen eigenen Stil anlegen

1. Klicken Sie oben auf der Seite auf **Neuer Stil** und wählen Sie, wovon Sie ausgehen möchten: Straßen, Papier A oder Papier B.
2. Der neue Stil öffnet sich sofort im Editor. Geben Sie ihm einen Namen, ändern Sie, was Sie möchten, und klicken Sie auf **Speichern**.
3. Seine gehostete Karte wird in wenigen Sekunden veröffentlicht; danach kann der Stil in den Umfrageeinstellungen ausgewählt werden.

**Dublette** auf einer Karte tut dasselbe, ausgehend vom Stil dieser Karte, und öffnet die Kopie ebenfalls im Editor. Satellit und Topografie können kein Ausgangspunkt sein.

Das Anlegen und Bearbeiten von Stilen ist eine **Pro**-Funktion; die Testphase enthält zwei Stile. Einen Stil zu verwenden, den es bereits gibt – eine Vorgabe oder einen eigenen –, erfordert nie Pro; eine Umfrage behält also ihre Karte, wenn ein Abonnement ausläuft.

## Einen Stil bearbeiten

Der Editor zeigt links die Bedienelemente und rechts die Karte, ausgerichtet auf eine Ihrer Umfragen (wählen Sie in der Auswahlliste über der Karte eine andere).

- **Was auf der Karte bleibt** – Symbole und Namen von Orten, Fußwege, Routenschilder und Pfeile, Relief und Fähren, regionale Grenzen, Gebäude. Entfernen Sie das Häkchen bei allem, worauf eine Papierkarte verzichten kann.
- **Farben** – Land, Parks, Wasser, Staatsgrenzen, Straßen- und Städtenamen, Gewässer- und Bezirksnamen. Wählen Sie ein Farbfeld oder tippen Sie eine Farbe wie `#dcefd2` ein. Eine Warnung unter einer Farbe bedeutet, dass sie auf einer Fotokopie schwer vom Land zu unterscheiden ist.
- **Straßen und Beschriftungen** – das Aussehen der Straßen (leicht, mittel, kräftig), fette Straßennamen, die Zoomstufe, bis zu der Städte- und Regionsnamen erscheinen, und **Graustufen** für eine Karte, die von Anfang an schwarz-weiß ist.

Jede Änderung zeichnet die Karte sofort neu. Klicken Sie auf **Speichern**, um die neue Version zu veröffentlichen; das dauert einige Sekunden, und das Namensfeld wird mitgespeichert. Der Reiter **Druck** zeigt die zuletzt veröffentlichte Version so, wie das gedruckte Formular sie darstellt; haken Sie **Als Fotokopie** an, um sie in Graustufen zu sehen.

Eine bereits veröffentlichte Umfrage behält die Version, mit der sie veröffentlicht wurde, bis Sie sie erneut veröffentlichen; Entwürfe und die Vorschau im Editor verwenden immer die neueste.

## Einen Stil exportieren und importieren

**Export** auf einer Karte lädt den Stil als eine kleine JSON-Datei herunter; **Stil importieren** oben auf der Seite liest eine solche Datei in diesen Arbeitsbereich ein und veröffentlicht sie wie eine Kopie. So wandert ein Hausstil zwischen Ihren Arbeitsbereichen – oder zu einer Kollegin oder einem Kollegen.

Die Datei enthält nur den Stil selbst:

```json
{
  "format": "mapsurvey-map-style",
  "version": 1,
  "name": "House style",
  "base": "mapbox/streets-v12",
  "settings": { "poi": false, "park": "#cfe6b8", "water": "#2f8f86" }
}
```

Sie enthält keine Kennungen Ihres Kontos oder Arbeitsbereichs. Beim Import durchlaufen die Einstellungen dieselben Bedienelemente, die der Editor hat; eine Datei kann also nicht mehr als der Editor. Ein Name, den es in der Bibliothek schon gibt, erhält eine Nummer dahinter. Ein Import zählt als Anlegen eines Stils (eine **Pro**-Funktion); auch der Export erfordert Pro.

## Einen Stil löschen

**Löschen** funktioniert nur, wenn keine Umfrage den Stil verwendet. Verwendet ihn eine, nennt die Meldung sie: Wählen Sie dort zuerst eine andere Hintergrundkarte.

## Kommen Sie nicht weiter?

Schreiben Sie uns über das Menü **?**.
