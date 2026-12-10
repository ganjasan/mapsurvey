---
title: Tarife und Abrechnung
description: Was Free und Pro enthalten, was Pro kostet, wie die Zahlung über PayPro Global funktioniert und was passiert, wenn ein Tarif gekündigt wird oder ausläuft.
sidebar:
  order: 50
---

Tarife gelten pro Organisation (Ihrem Arbeitsbereich). Der Eigentümer der Organisation findet sie unter **Tarif & Abrechnung** im Kontomenü und auf der Seite **Organisationseinstellungen**.

## Free und Pro

| | Free | Pro |
|---|---|---|
| Umfragen und Mitglieder | Unbegrenzt | Unbegrenzt |
| Gesammelte Antworten | Unbegrenzt | Unbegrenzt |
| Antworten, die Sie sehen und exportieren | Alle bis zum 12. Januar 2027; danach die ersten 50 jeder Umfrage – siehe [Das Antwortlimit im kostenlosen Tarif](/de/reference/free-plan-limit/) | Alle |
| Fragetypen, Kartenfragen, Referenzebenen, Exporte, öffentliche Ergebnisse, Einbettung, Übersetzungen | Alle | Alle |
| **Remove "Made with Mapsurvey" from your surveys** („Made with Mapsurvey“ aus Ihren Umfragen entfernen) | – | Ja: Der Schalter **Show the "Made with Mapsurvey" badge** („Made with Mapsurvey“-Badge anzeigen) in den Umfrageeinstellungen wird bedienbar |
| **Beratung zu Ihrer Umfrage und den Ergebnissen** | – | Ja: das Anfrageformular im Kontomenü und im „?“-Menü |
| **REST-API, MCP-Server und persönliche Zugriffstoken** | Token lassen sich erstellen; Aufrufe antworten mit `pro_required` | Ja: Aufrufe zu den Umfragen des Arbeitsbereichs funktionieren – siehe [Ein persönliches Zugriffstoken erstellen](/de/how-to/personal-tokens/) |
| **Websites für Ihre Beteiligungsverfahren** | Eine Website in der Pro-Testphase | Ja: [Websites](/de/how-to/sites/) erstellen und veröffentlichen; eine veröffentlichte Website bleibt online, wenn der Tarif endet |

Alles andere, was heute kostenlos ist, bleibt kostenlos. Pro bietet Ihrem Team Beratung durch das Mapsurvey-Team zu Ihrer Umfrage und ihren Ergebnissen, eine aufgeräumte Umfrage ohne Branding, die Erfassung von Papierantworten und die API. Praktische Arbeit – eine Umfrage für Sie erstellen, ein Auswertungspaket, ein schriftlicher Bericht – wird gesondert angeboten. Jede Free-Organisation erhält eine kostenlose Pro-Testphase, die mit der ersten Pro-Nutzung von selbst beginnt; Pro-Bedienelemente tragen eine violette **Pro**-Markierung.

Eine Free-Organisation, die eine Seite öffnet, die es nur in Pro gibt, sieht „This is a Pro feature“ („Dies ist eine Pro-Funktion“) mit einem Link zu den Tarifen.

## Preis

$49 pro Monat oder $490 pro Jahr, je Organisation. Die Preise gelten in USD (in EUR derselbe Betrag); andere Währungen werden beim Checkout umgerechnet.

## So funktioniert die Zahlung

PayPro Global ist der Merchant of Record: Checkout, Karten, Steuern, Rechnungen, Erstattungen und Rückbuchungen wickelt PayPro Global ab, nicht Mapsurvey.

| | Monatlich | Jährlich |
|---|---|---|
| Beginnt mit | **Upgrade — monthly** („Upgrade – monatlich“) | **Upgrade — yearly** („Upgrade – jährlich“) oder **Get a quote** („Angebot anfordern“) |
| Zahlungsarten | Kredit- oder Debitkarte, PayPal | Karte, PayPal, Banküberweisung oder Bestellung (Purchase Order). **Get a quote** öffnet denselben Checkout im Angebotsmodus und erzeugt ein PDF, das Sie durch Ihre Beschaffung geben können |
| Verlängerung | Automatisch jeden Monat | Automatisch jedes Jahr oder – nach einer Banküberweisung oder Bestellung – per Rechnung: PayPro Global sendet vor dem Verlängerungsdatum einen Zahlungslink per E-Mail |

Nur der Eigentümer der Organisation kann einen Checkout starten; andere Mitglieder sehen „Only the organisation owner can upgrade.“ („Nur der Eigentümer der Organisation kann upgraden.“)

Nach dem Checkout leitet PayPro Global Sie auf eine Mapsurvey-Seite zurück, die auf die Zahlungsbestätigung wartet – meist wenige Sekunden. Pro ist aktiv, wenn die Abrechnungsseite **Pro** mit dem Badge **Active** („Aktiv“) zeigt. Eine per Banküberweisung bezahlte Bestellung zeigt „awaiting your bank transfer“ („wartet auf Ihre Banküberweisung“), bis das Geld eingeht – in der Regel innerhalb von 2–5 Werktagen –, und Sie erhalten dann eine E-Mail.

## Ein Abonnement verwalten

Unter **Tarif & Abrechnung**:

| Bedienelement | Was es tut |
|---|---|
| **Update payment method** („Zahlungsmethode aktualisieren“) | Öffnet PayPro Global, um die Karte zu ändern |
| **Manage in PayPro customer account** („Im PayPro-Kundenkonto verwalten“) | Öffnet Ihr PayPro-Global-Konto: Rechnungen, Belege, Abonnement |
| **Last invoice** („Letzte Rechnung“) | Die neueste Rechnung von PayPro Global |
| **Switch to yearly** („Auf jährlich umstellen“) / **Switch to monthly** („Auf monatlich umstellen“) | Ändert den Abrechnungszeitraum; die Änderung gilt ab der nächsten Abbuchung |
| **Cancel plan** („Tarif kündigen“) | Fragt nach dem Grund, dann **Confirm cancellation** („Kündigung bestätigen“) |
| **Resubscribe** („Erneut abonnieren“) | Startet ein gekündigtes oder ausgelaufenes Abonnement neu |
| **Email me a PayPro login link** („PayPro-Anmeldelink per E-Mail senden“) | Sendet einen Anmeldelink für das PayPro-Global-Kundenkonto |

Die Bedienelemente zum Umstellen, Kündigen und erneuten Abonnieren sind auf mapsurvey.org noch nicht aktiv: Sie erscheinen, sobald die Anbindung von Mapsurvey an die API von PayPro Global eingeschaltet ist. Bis dahin kündigen oder ändern Sie den Tarif im PayPro-Kundenkonto (**Email me a PayPro login link**) oder schreiben Sie an den Support.

## Zustände, die Sie sehen können

| Badge | Bedeutung |
|---|---|
| **Active** („Aktiv“) | Pro, Verlängerung am angezeigten Datum |
| **Payment failed** („Zahlung fehlgeschlagen“) | Die letzte Abbuchung ist fehlgeschlagen; Pro bleibt bis zum Ende des Zeitraums aktiv, während PayPro Global es erneut versucht |
| **Cancelling** („Wird gekündigt“) | Gekündigt; Pro bleibt bis zum angezeigten Datum aktiv, danach kehrt die Organisation zu Free zurück |
| **Ended** („Beendet“) | Der Pro-Tarif ist beendet. Alles, was Sie erstellt haben, ist noch da; nur die Pro-Extras sind aus |
| **Change requested…** („Änderung angefragt …“) | Eine Umstellung oder Kündigung wartet auf die Bestätigung von PayPro Global |

## Kündigung und Erstattungen

Sie können jederzeit kündigen. Die Organisation behält Pro bis zum Ende des bereits bezahlten Zeitraums und kehrt dann zu Free zurück – jede Umfrage, jede Antwort und jede Einstellung bleibt, wo sie ist; nur die Pro-Extras werden abgeschaltet. Wird eine Zahlung erstattet oder zurückgebucht, kehrt die Organisation sofort zu Free zurück. Erstattungsanfragen gehen an PayPro Global.

## Verwandte Themen

- [Auf Pro umsteigen](/de/how-to/upgrade-to-pro/)
- [Ein persönliches Zugriffstoken erstellen](/de/how-to/personal-tokens/) – die API ist eine Pro-Funktion
- [Umfrageeinstellungen](/de/reference/survey-settings/) – der Badge-Schalter
- [Teilen und Zugriff](/de/reference/sharing-and-access/) – Organisationsrollen
