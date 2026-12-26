# Hausmusik DE/AT V0.4 – OAuth-Reparatur für Synology

Diese Version aktualisiert ausschließlich die Alexa-Provider-Dateien in der bestehenden Installation V0.3. Kein neues Docker-Image, kein neuer Container, keine Änderungen an DDNS, Reverse Proxy, Caddy, Zertifikat, Ports oder der strikten Signaturprüfung. Die bestehende Alexa-Haussteuerung und Navidrome bleiben unverändert. V0.4 ist eine experimentelle Testversion, noch kein veröffentlichter Amazon-Skill.

## V0.4.2 – Setup-Status / Vue-I18n-Hotfix

Im MA-Frontend 2.17.186.post3 werden ConfigEntry-Labels als Vue-I18n-Fallback-Nachrichten verarbeitet. Enthält eine SMAPI-Antwort JSON-Klammern oder andere reservierte Zeichen, kann die Oberfläche mit `SyntaxError: 2` abbrechen, statt die Antwort zu zeigen. V0.4.2 neutralisiert die reservierten Zeichen ausschließlich in Status-Texten; API-Aufrufe, OAuth-Links, Tokens und tatsächliche IDs bleiben unverändert. Zusätzlich schreibt der Provider den Erfolg oder Misserfolg der einzelnen Setup-Phasen ohne rohe Antwortdaten ins Containerprotokoll.

**Update von V0.4.1:** Nur `ma_provider/setup_ops.py` und `ma_provider/wizard.py` ersetzen, Music Assistant neu starten. Vor einem neuen Setup-Aufruf in der Alexa Developer Console prüfen, ob der private Skill bereits angelegt wurde. Ein bestehender, lokal aufgezeichneter Skill wird beim erneuten Setup weiterverwendet. Falls in Amazon ein Skill vorhanden ist, aber MA keinen Skill aufgezeichnet hat, zunächst den Zustand prüfen, um Duplikate zu vermeiden. Keine OAuth-Verbindung trennen. Drei neue Offline-Tests: `python tools/test_setup_status.py`. Das reale Browser-Rendering und der konkrete SMAPI-Fehler müssen noch auf dem NAS bestätigt werden.

## V0.4.1 – Step 4 / Step 5 Hotfix

Wenn Amazon bereits **Connected** meldet, aber Step 4 trotz eingetragenem Skill-Namen keinen Fortschritt zeigt und der Setup-Knopf fehlt, lag das an einem blockierenden Alias-Zustand: der Wizard prüfte den Namen der noch nicht erstellten Alexa-Skill-Registrierung statt den Namen aus dem Music-Assistant-Formular. V0.4.1 liest den eingetragenen Namen vor der Registrierung direkt aus dem Formular bzw. der Konfiguration. Der gespeicherte Name eines existierenden Skills wird nicht umgeschrieben.

**Update von V0.4:** Nur Music Assistant stoppen und `ma_provider/provider.py`, `ma_provider/wizard.py` und `ma_provider/setup_steps.py` aus dem aktualisierten Branch ersetzen. Music Assistant starten, Alexa-Anbieter öffnen. Die erfolgreiche Amazon-Verbindung und alle Daten bleiben erhalten; nicht erneut verbinden oder trennen. Falls nötig oben den Skill-Namen eingeben, speichern und Anbieter erneut öffnen. Step 4 bestätigt den Namen und **Set up Music Assistant** wird sichtbar, sofern die übrigen Voraussetzungen erfüllt sind.

Vier zusätzliche lokale Regressionstests in `python tools/test_setup_alias.py` prüfen die Blockade, eine leere Eingabe, einen bestehenden Skill-Namen sowie unveränderte Endpoint- und OAuth-Voraussetzungen. Keine Live-Skill-Erstellung ausgeführt.

## Verbesserungen

- `401 invalid_client`: neu eingegebene Client-ID/Client-Secret lesen, verschlüsselte MA-Werte entschlüsseln, gegebenenfalls den gespeicherten Wert für den MA-Platzhalter `this_value_is_encrypted` abrufen. Platzhalter, leere Werte und nicht entschlüsselbare Werte werden vor dem OAuth-Aufruf abgelehnt. Keine Ausgabe der Zugangsdaten.
- Das in MA 2.9.10 vorhandene `AUTH_SESSION`-Ereignis öffnet die offizielle Amazon-Anmeldeseite. Falls der Browser den Popup blockiert, unter **Amazon approval is ready** das Fragezeichen anklicken und im Hilfe-Fenster den Link öffnen. Der lange Link wird nicht mehr in einer nicht kopierbaren Statuszeile ausgegeben. Der Link ist 15 Minuten verwendbar und nur im authentifizierten Einstellungsdialog sichtbar. Keine Weitergabe des Links.
- **Check Amazon connection** aktualisiert den Wizard nach Abschluss des OAuth-Dialogs. Kein Speichern/Neustarten vor der Prüfung nötig.
- OAuth-Callback: aussagekräftige Fehler bei `invalid_client`, `invalid_grant`, `invalid_scope` und abgelehnter Zustimmung; keine rohen Secret-/Token-Fehlermeldungen reflektieren. Nur passende OAuth-State-Werte verbrauchen den Versuch, Einmalverwendung und PKCE bleiben aktiv; Callback-Antworten werden nicht gecacht. Token-Datei wird atomar mit restriktiven Dateiberechtigungen angelegt. Zugangsdaten bleiben lokal in geschützten Dateien (nicht zusätzlich verschlüsselt durch diesen Provider).
- `/privacy` beschreibt die tatsächliche lokale Verarbeitung, Token-/Zugangsdatenhaltung, Diagnoseinformationen und Metadatenübermittlung an Amazon (Deutsch/Englisch). Der Betreiber muss den Hinweis für seine tatsächliche Konfiguration prüfen und ggf. ergänzen.

## 1. Update einer bestehenden V0.3-Installation

1. Den Branch `de-at-test` als ZIP herunterladen und lokal entpacken:
   https://github.com/AndreasWalder/ma-alexa-music-skill-deAT/tree/de-at-test
2. In DSM → Container Manager → Projekt **hausmusik** stoppen (nicht löschen). Alternativ nur den Music-Assistant-Container stoppen, falls er separat verwaltet wird.
3. Die bisherigen Provider-Dateien und die notwendigen Daten privat sichern, z. B. außerhalb des gemounteten Provider-Ordners. Keine Daten oder Secrets in GitHub laden.
4. In File Station den Ordner `docker/hausmusik/ma_provider/` öffnen und diese acht Dateien aus dem neuen ZIP dorthin kopieren:

   | Datei | Aktion |
   |---|---|
   | `core.py` | ersetzen |
   | `provider.py` | ersetzen |
   | `setup_ops.py` | ersetzen |
   | `smapi_rest.py` | ersetzen |
   | `webserver.py` | ersetzen |
   | `wizard.py` | ersetzen |
   | `lwa_credentials.py` | neu |
   | `setup_steps.py` | ersetzen (V0.4.1) |

   Die vorhandene `docker-compose.yml`, Caddyfile, `data/`, `music/`, NAS-IP, Benutzerkonten und Zertifikate **nicht überschreiben**. Keine zweite Provider-Installation anlegen.
5. Projekt/Container starten und warten, bis der Dienst bereit ist. In MA wieder den Anbieter `ma_alexa` öffnen. **Check the endpoint** erneut prüfen. `/healthz` muss 200, `/diag`, `/captures`, `/queue` müssen 404 liefern. Eine unsignierte Music-Anfrage muss weiterhin 403 ergeben.
6. Die eigene öffentliche `/privacy`-URL öffnen und den aktualisierten Hinweis prüfen. Im bestehenden Amazon-LWA-Sicherheitsprofil bei Bedarf als Consent Privacy Notice URL hinterlegen.

## 2. Amazon-Verbindung erneut aufbauen

1. In der offiziellen Login-with-Amazon-Konsole das eigene separate Sicherheitsprofil → **Web Settings** öffnen. Nicht Client ID/Secret eines anderen Profils oder einer anderen Alexa-Anwendung verwenden.
2. Allowed Return URLs muss exakt `https://DEIN-ALEXA-HOST/setup/oauth/callback` enthalten (Platzhalter durch die bereits geprüfte eigene öffentliche Basisadresse ersetzen, ohne Portnummer, kein Slash danach).
3. Beide Felder in MA → Alexa → **Step 3 – Amazon account** neu füllen. Keine Zugangsdaten oder OAuth-Links teilen. Nicht auf eine Maskierung (Sternchen) verlassen.
4. **Connect to Amazon** klicken. Amazon-Anmeldeseite im Popup/Tab mit dem passenden Entwicklerkonto und den gewünschten Berechtigungen bestätigen. Falls kein Popup erscheint, das Fragezeichen neben **Amazon approval is ready** verwenden und den dortigen Link öffnen. Bei Ablauf neue Verbindung starten.
5. Nach `Connected to Amazon` zurück zu MA und **Check Amazon connection** anklicken. Erfolgsstatus: `Connected. Music Assistant can manage skills and catalogs on this account.`
6. Erst danach **Step 5 – Set up Music Assistant**. Das legt einen privaten Entwicklungs-Skill an, fünf Kataloge und lädt ausgewählte Bibliotheksmetadaten zu Amazon. Der Erfolg in de-DE/AT und die Wiedergabe bleiben im echten Konto zu testen. Keine öffentliche Veröffentlichung anstoßen.

Bei erneutem 401: prüfen, ob ID und Secret wirklich das korrekte Paar derselben LWA-Web-Konfiguration sind. Falls notwendig nur das neu angelegte Test-Sicherheitsprofil untersuchen, keine Secrets vorhandener Haussteuerung zurücksetzen. Keinen weiteren Port freigeben, Signaturprüfung nicht abschalten.

## 3. Teststand / Rückbau

Offline: `python tools/test_lwa.py` (13 Tests), `python tools/test_regional.py` (3 Tests), `python tools/test_synology_proxy.py` (3 Tests). Python-Quellcode kompiliert. Das API-/UI-Verhalten wurde gegen den Quellcode von Music Assistant 2.9.10 und dessen festgelegtes Frontend 2.17.186.post3 geprüft. Eine Live-Amazon-Anmeldung und die vollständige MA/pytest-Suite wurden in der Arbeitsumgebung nicht ausgeführt; die benötigten Framework-Pakete fehlen. Der native Popup-/Hilfe-Link muss auf dem NAS noch praktisch getestet werden. Die neuen Tests verwenden ausschließlich Platzhalter und simulierte Amazon-Antworten.

Rückbau: Nur MA/Projekt stoppen, die ersetzten Dateien aus der privaten V0.3-Sicherung wiederherstellen (die neue `lwa_credentials.py` entfernen), starten und Endpoint prüfen. Die Datenordner und Schutz-Proxy-Konfiguration bleiben erhalten.
