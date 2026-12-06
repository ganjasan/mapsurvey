---
title: Einen Umfragezeitraum festlegen
description: Öffnen Sie eine Umfrage an einem festgelegten Datum und lassen Sie sie an einem anderen von selbst schließen, ohne dass jemand an den Tag denken muss.
sidebar:
  order: 16
---

Am Ende haben Sie eine Umfrage, die Teilnehmende nur zwischen zwei von Ihnen gewählten Zeitpunkten beantworten können: Vor dem Beginn sehen sie eine Seite, die sagt, wann die Umfrage öffnet, nach dem Ende sehen sie die Seite für geschlossene Umfragen, und die Umfrage schließt von selbst.

## Bevor Sie beginnen

- Sie sind **Eigentümer** der Umfrage (der Zeitraum ist ein Steuerelement der Einstellungen).
- Sie kennen die Zeitzone, in der die Daten gemeint sind. Der Block in den Einstellungen nennt die Zone, die er verwendet: beim ersten Festlegen eines Zeitraums die Ihres Browsers, danach bleibt sie erhalten, damit eine Kollegin oder ein Kollege in einer anderen Zone die Zeiten nicht verschiebt.

## Schritte

1. Öffnen Sie die Umfrage und wählen Sie in der Seitenleiste **Einstellungen**.
2. Füllen Sie unter **Umfragezeitraum** **Öffnet am**, **Schließt am** oder beide aus. Lassen Sie ein Feld leer, wenn es keine Grenze geben soll.
3. Der Block speichert sich selbst. Der Status-Chip oben zeigt nun **Öffnen · Öffnet 3. Nov., 09:00** oder **Öffnen · Schließt 1. Nov., 23:59**.
4. **Veröffentlichen** Sie die Umfrage wie gewohnt, falls sie noch nicht veröffentlicht ist. Bei einer Umfrage im Entwurfs- oder Teststatus bewirkt der Zeitraum nichts.

## Was Teilnehmende sehen

- **Vor dem Beginn**: eine Seite mit dem Namen der Umfrage und „Sie öffnet am 3. Nov. 2026, 09:00 (Europe/Berlin)“. Es wird keine Antwort gespeichert, und Suchmaschinen werden angewiesen, die Seite nicht zu indexieren.
- **Zwischen den beiden Zeitpunkten**: die Umfrage, wie immer.
- **Nach dem Ende**: die Seite für geschlossene Umfragen, ab der ersten Minute. Innerhalb von fünf Minuten wechselt auch der Status der Umfrage zu **Geschlossen**, und die Änderung wird wie ein manuelles Schließen im Verlauf der Umfrage festgehalten.

## Wieder öffnen

Ein Klick auf **Wieder öffnen** nach einem automatischen Schließen löscht den vergangenen Schließzeitpunkt, sodass die Umfrage geöffnet bleibt, bis Sie einen neuen festlegen. Haben Sie die Umfrage vorzeitig von Hand geschlossen, während der Schließzeitpunkt noch in der Zukunft lag, bleibt dieser Zeitpunkt erhalten, und die Umfrage schließt dann.

## Hinweise

- Das Ende muss nach dem Beginn liegen, und ein neues Ende muss in der Zukunft liegen.
- Der Zeitraum gehört zur Live-Umfrage. Unveröffentlichte Änderungen haben keinen eigenen, und ihre Veröffentlichung ändert ihn nicht.
- **Duplizieren** und die Sicherungsdatei übernehmen den Zeitraum nicht: Eine Kopie beginnt ohne.
- Über die [REST-API](/de/how-to/use-the-rest-api/) und den MCP-Server heißen die Felder der Umfrage `opens_at`, `closes_at` und `schedule_timezone`.
