---
title: Eine veröffentlichte Umfrage bearbeiten
description: Korrigieren Sie Formulierungen direkt in einer laufenden Umfrage oder nehmen Sie strukturelle Änderungen in unveröffentlichten Änderungen vor und veröffentlichen Sie sie als neue Version.
sidebar:
  order: 15
---

Am Ende wissen Sie, welche Änderungen Teilnehmende sofort erreichen und welche über unveröffentlichte Änderungen laufen, und wie Sie diese Änderungen veröffentlichen oder verwerfen.

## Bevor Sie beginnen

- Die Umfrage ist **Veröffentlicht** und hat mindestens eine Antwort gesammelt. Vor der ersten Antwort wird im Veröffentlichungs-Widget noch **Zurück zum Entwurf** angeboten; damit können Sie frei bearbeiten.
- Sie brauchen für die Umfrage die Rolle Bearbeiter oder höher; das Veröffentlichen von Änderungen ist dem Eigentümer der Umfrage vorbehalten.

## Welche Änderungen direkt gespeichert werden

Während Personen antworten, werden diese Änderungen direkt in der laufenden Umfrage gespeichert, und die nächste teilnehmende Person sieht sie:

- Formulierungen: Name der Umfrage, Titel und Unterüberschriften der Abschnitte, Namen und Hilfstexte der Fragen;
- Übersetzungen;
- Antwortoptionen einer Auswahlfrage (lassen Sie die Codes unverändert, denn über die Codes werden die Ergebnisse zugeordnet);
- Umfrageeinstellungen wie die Dankeseite, die Hintergrundkarten, die Kartenposition und die Gestaltung der Referenzebenen.

Alles, was ändert, *was gefragt wird*, läuft über unveröffentlichte Änderungen: Fragen und Abschnitte hinzufügen, löschen oder umsortieren, eine Frage in einen anderen Abschnitt verschieben (**In Abschnitt verschieben…** in der Fragenzeile), den Typ einer Frage ändern, Unterfragen hinzufügen und Sichtbarkeitsregeln ändern. Im Editor sind diese Bedienelemente bei einer laufenden Umfrage deaktiviert und zeigen den Hinweis **Entwurf anlegen, um zu bearbeiten**.

## Schritte

### Unveröffentlichte Änderungen beginnen

1. Klicken Sie auf ein deaktiviertes Bedienelement oder im Veröffentlichungs-Widget auf **Change structure (unpublished changes)** („Struktur ändern (unveröffentlichte Änderungen)“).
2. Lesen Sie den Dialog **Change the structure of a live survey** („Die Struktur einer laufenden Umfrage ändern“) und klicken Sie auf **Start unpublished changes** („Unveröffentlichte Änderungen beginnen“). Wenn Sie beim nächsten Mal nicht gefragt werden möchten, haken Sie **Don’t ask again** („Nicht mehr fragen“) an.
3. Der Editor trägt jetzt das Abzeichen **Unpublished changes** („Unveröffentlichte Änderungen“) und ein Banner: Teilnehmende behalten die laufende Umfrage, bis Sie auf **Publish changes** („Änderungen veröffentlichen“) klicken. Nehmen Sie Ihre Änderungen vor; hier ist alles erlaubt, und die **Live-Vorschau** zeigt den Entwurf.

Solange es unveröffentlichte Änderungen gibt, ist die laufende Umfrage selbst schreibgeschützt, einschließlich ihrer Formulierungen: Jede Änderung, so klein sie auch ist, geht in den Entwurf und erreicht Teilnehmende, wenn Sie veröffentlichen. Schließen Sie den Entwurf ab oder verwerfen Sie ihn, bevor Sie wieder eine direkte Korrektur brauchen.

Sie können die Seite verlassen und später zurückkommen. Die Karte der Umfrage im Dashboard und ihr Veröffentlichungs-Widget bieten **Zum Entwurf** und **Entwurf weiter bearbeiten →** an, und die laufende Umfrage sammelt währenddessen weiter. Im Entwurf zeigt die Seite **Antworten** weiterhin die Antworten der laufenden Umfrage; Testantworten, die Sie in der Vorschau des Entwurfs abgeben, werden getrennt gehalten und nie zu den echten gezählt.

<!-- screenshot: the editor with the Unpublished changes badge and the banner above the section list -->

### Die Änderungen veröffentlichen

1. Klicken Sie auf **Publish changes**.
2. Mapsurvey prüft den Entwurf gegen die laufende Version. Findet es Änderungen, die die Kompatibilität brechen – zum Beispiel eine Frage, deren Typ sich geändert hat, sodass vorhandene Antworten nicht mehr passen –, listet es sie unter **Kompatibilitätsprobleme gefunden** auf. Klicken Sie auf **Abbrechen**, um es sich noch einmal zu überlegen, oder auf **Veröffentlichen erzwingen**, wenn Sie hinnehmen, dass die alten Antworten auf diese Fragen unter einer anderen Spalte stehen.
3. Hat die Umfrage mehrere Sprachen und ist neuer Text teilweise nicht übersetzt, werden Sie gewarnt, dass diese Teilnehmenden die Hauptsprache sehen werden. Veröffentlichen Sie trotzdem oder gehen Sie zurück und übersetzen Sie.
4. Bestätigen Sie mit **Veröffentlichen**.

Neue Teilnehmende erhalten sofort die aktualisierte Umfrage. Wer mitten in der Umfrage ist, beendet die Version, die er oder sie begonnen hat.

### Oder die Änderungen verwerfen

Klicken Sie auf **Discard changes** („Änderungen verwerfen“) und bestätigen Sie mit **Verwerfen**. Der Entwurf wird gelöscht, einschließlich aller darin abgegebenen Testantworten; die laufende Umfrage bleibt genau so, wie sie ist.

## Ergebnis

Das Veröffentlichen erzeugt eine neue Version: Die vorherige wird mit ihren Antworten archiviert, und das Veröffentlichungs-Widget zeigt die Versionsnummer. Auf der Seite **Antworten** und im Exportdialog können Sie über die Auswahl **Version** **Alle Versionen**, die Version **Aktuell** oder jede frühere Version für sich ansehen. Fragen, die ihren Code behalten haben, werden über die Versionen hinweg als eine Spalte ausgegeben. Der Link zur Umfrage ändert sich nicht.

## Verwandte Themen

- [Veröffentlichen und teilen](/de/start-here/publish-and-share/)
- [Antworten exportieren](/de/how-to/export-responses/)
- [Teilen und Zugriff](/de/reference/sharing-and-access/)
