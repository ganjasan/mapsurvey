---
title: ChatGPT, Claude und andere Apps verbinden
description: Melden Sie sich einmal an und lassen Sie ChatGPT, claude.ai, Claude Code oder jede OAuth-App mit Ihren Umfragen arbeiten – kein Token zu kopieren, ein Klick zum Trennen.
sidebar:
  order: 15
---

Manche Apps können kein [persönliches Zugriffstoken](/de/how-to/personal-tokens/) entgegennehmen: Die Connector-Dialoge von ChatGPT und claude.ai können Sie nur **anmelden**. Mapsurvey unterstützt diesen Ablauf. Die App leitet Sie auf eine Mapsurvey-Seite, Sie prüfen, was sie anfragt, und klicken auf **Erlauben**, und die App erhält ihre eigenen Schlüssel – beschränkt auf die Berechtigungen, die Sie erlaubt haben, und jederzeit in Ihrem Konto widerrufbar.

**Die API ist eine Pro-Funktion.** Eine App verbinden können Sie in jedem Tarif; Aufrufe für eine Umfrage antworten mit `pro_required`, bis der Arbeitsbereich dieser Umfrage Pro nutzt.

## Was die Erlauben-Seite zeigt

- **Zuerst der Host.** Die Adresse, an die die App Sie zurückleitet (zum Beispiel `claude.ai`), ist das Einzige, was eine App nicht fälschen kann. Der Name darunter ist das, was die App sich selbst nennt – lesen Sie den Host.
- **Was sie tun darf.** Umfragen lesen, erstellen und bearbeiten sowie Antworten lesen werden mit Erlauben gewährt. **Veröffentlichen und Löschen** sind Schalter, die aus sind, solange Sie sie nicht einschalten: Diese Aufrufe lassen sich nicht rückgängig machen. **Antworten freigeben, zurückstellen oder ablehnen** ist ebenfalls ein Schalter: Das lässt sich zurücknehmen, aber abgelehnte Antworten verschwinden aus Exporten und öffentlichen Ergebnissen.
- **Wo.** Jeder Arbeitsbereich, dem Sie angehören, in einer eingeklappten Tabelle mit den Pro-Arbeitsbereichen zuerst.

Klicken Sie auf **Abbrechen**, um die App ohne alles wegzuschicken. Haben Sie eine App einmal erlaubt, fragt sie nicht erneut, sofern sie nicht mehr möchte, als Sie gewährt haben.

## Ihren Assistenten einrichten

Jeder Assistent hat seinen eigenen Weg, Mapsurvey hinzuzufügen; [Den MCP-Server nutzen](/de/how-to/use-the-mcp-server/) enthält die Schritte für jeden einzelnen – [Claude](/de/how-to/use-the-mcp-server/#claude), [ChatGPT](/de/how-to/use-the-mcp-server/#chatgpt), [Gemini](/de/how-to/use-the-mcp-server/#gemini), [Le Chat](/de/how-to/use-the-mcp-server/#le-chat), [Perplexity](/de/how-to/use-the-mcp-server/#perplexity), [Cursor](/de/how-to/use-the-mcp-server/#cursor), [VS Code](/de/how-to/use-the-mcp-server/#vs-code), [Claude Code](/de/how-to/use-the-mcp-server/#claude-code), [Codex](/de/how-to/use-the-mcp-server/#codex) und weitere. Im Produkt bietet **MCP** in der Seitenleiste dieselben Schritte mit einer Schaltfläche, wo der Assistent das zulässt.

Desktop-Tools (Claude Code, Codex, Cursor, VS Code) warten auf einem lokalen Port auf die Antwort. Deshalb lautet der Host auf der Erlauben-Seite bei ihnen `localhost (this computer)`.

## Jede andere OAuth-App

Verweisen Sie sie auf `https://mapsurvey.org/.well-known/oauth-authorization-server`. Der Server unterstützt die dynamische Client-Registrierung, PKCE (S256), Refresh-Tokens und `https`-Weiterleitungsadressen (dazu Loopback `http://127.0.0.1` und `http://localhost` für Desktop-Tools). Auf der Seite von Mapsurvey gibt es nichts zu konfigurieren.

## Sehen, was verbunden ist, und trennen

Öffnen Sie **API & Verbindungen** in Ihrem Kontomenü. **Verbundene Apps** listet jede App auf, die Sie erlaubt haben, mit Host, Berechtigungen, dem Zeitpunkt der Verbindung und dem Zeitpunkt des letzten Aufrufs. **Trennen** beendet ihren Zugriff sofort; die App muss dann erneut anfragen.

## Probleme?

- **„Diese App kann sich nicht verbinden“** mit einem Fehlercode – die App hat eine Anfrage gesendet, die Mapsurvey ablehnt (eine Adresse, die sie nicht registriert hat, eine fehlende PKCE-Challenge). Nennen Sie dem Hersteller der App den Code.
- **Die App ist verbunden, aber jeder Aufruf scheitert mit `pro_required`** – der Arbeitsbereich der Umfrage nutzt Free. Siehe [Tarife und Abrechnung](/de/reference/plans-and-billing/).
- **Sie haben eine Nachfrage erwartet, wurden aber nicht gefragt** – Sie haben diese App bereits mit denselben Berechtigungen erlaubt. Trennen Sie sie, um erneut gefragt zu werden.
