# Hausmusik DE/AT – experimentelle Testversion 0.2

Stand: 26.12.2026 · Basis: 312-dev/ma-alexa-music-skill, Commit bd2c41399b690ced4e0c7e6f99b3ab660b610eca (MIT).

## 1. Was wirklich möglich ist

**Ö3**: direkt auf dem Echo, ohne Bluetooth, Musikserver oder weiteres Abspielgerät. Sage zunächst „Alexa, öffne Ö3“. Die ORF-Hilfe dokumentiert diesen offiziellen Alexa-Zugang. Für eine vorhandene Alexa-Multiroom-Gruppe teste zusätzlich „Alexa, spiele Hitradio Ö3 auf [Gruppenname]“. Ob die Gruppe und der ausgewählte Radioanbieter funktionieren, muss am konkreten Konto getestet werden. Der Ö3-Skill ist nicht automatisch ein Multiroom-Dienst.

**Eigene Musik:** Das Community-Projekt spielt eine eigene Subsonic-Musikbibliothek mit dem nativen Alexa-Player und unterstützt laut Upstream Echo-Gruppen. Es braucht einen ständig laufenden Server. Die vorliegende Anpassung setzt Manifest, Katalog, Amazon-Domain und Wiedergabe-Kommandos auf Deutsch; das ursprüngliche Englisch bleibt als Standard im Python-Code. Amazon dokumentiert Einschränkungen bei Music Skills außerhalb en-US, insbesondere für die öffentliche Verteilung. Deshalb ist die Erstellung und Ausführung eines privaten de-DE-Skills auf deinem österreichischen Amazon-Konto NICHT bestätigt. Deutsche Sprachbefehle sind Hypothesen zum Testen, keine zugesagten Funktionen.

Diese Version integriert bewusst **keine Live-Radio-URL** in den Music-Skill. Die dort erzeugten „Stations“ sind Künstler-Radios aus der eigenen Sammlung, keine Live-Sender. Ö3 bleibt auf dem offiziellen Wiedergabeweg; es werden keine Radioaufnahmen oder Relay-Streams erzeugt. Nutze für die eigene Bibliothek nur eigene bzw. zur Wiedergabe in diesem System berechtigte Dateien. YouTube Music ist nicht integriert.

## 2. Ö3 sofort testen, ohne Installation

1. In der Alexa-App: Mehr → Skills und Spiele, Ö3 suchen und gegebenenfalls den offiziellen Skill aktivieren.
2. Am gewünschten Echo: „Alexa, öffne Ö3“.
3. In der Alexa-App unter Geräte mit dem Plus-Zeichen eine Multiroom-Lautsprechergruppe anlegen (z. B. „Ganzes Haus“). Keine Änderungen an bestehenden Gruppen nötig.
4. Sprachbefehl „Alexa, spiele Hitradio Ö3 auf Ganzes Haus“ ausprobieren. Prüfe, welche Geräte tatsächlich spielen und welcher Anbieter gewählt wird. Falls es nicht klappt, ist der Einzelgeräte-Test trotzdem gültig.
5. Lege in der Alexa-App eine Routine an: Name „Ö3 Küche“, Auslöser manuell oder eigene Sprachphrase; benutzerdefinierte Aktion „öffne Ö3“ (ohne „Alexa“), Ausgabe auf Küchen-Echo. Teste die Routine in der App. Je nach App/Region stehen Radio- oder Musikaktionen zur Verfügung; verwende die funktionierende Aktion.
6. Weitere optionale Routinen: „Ö3 Bad“, „Ö3 Ganzes Haus“ (benutzerdefiniert den zuvor erfolgreich getesteten Gruppenbefehl), „Radio Ganzes Haus stoppen“ (vorher Gruppen-Stopp testen). Falls eine Routine nicht auf eine Gruppe routet, diese nicht automatisieren.

### IP-Symcon

Du hast bereits Echo Remote 2. Es ist keine neue Symcon-Bibliothek nötig, sofern die Funktion `ECHOREMOTE_StartAlexaRoutineByName` vorhanden ist. Die Routine muss in genau dem verknüpften Alexa-Konto existieren.

- In IP-Symcon ein separates PHP-Skript erstellen und `integrations/Radio_Oe3_IPSymcon.php` übernehmen.
- Für jede getestete Routine die passende **Echo-Device-Instanz-ID** (nicht Echo-Account-ID, nicht Variablen-ID) eintragen. 0 steht für nicht konfiguriert. Exakte Routinenamen verwenden.
- Standardmäßig ist das Skript im Vorschau-Modus. Führe es im Editor aus, um die Konfiguration auszugeben.
- Erst nach erfolgreichen manuellen Tests `$enabled = true` setzen.
- Aus einem getrennten Skript: `IPS_RunScriptEx($scriptId, ['RadioAction' => 'oe3_kueche']);` – `$scriptId` ist die ID des neuen Skripts.
- Der Rückgabewert von Echo Remote 2 bestätigt die Übergabe, nicht den hörbaren Wiedergabestatus. Echo Remote 2 verwendet eine inoffizielle Amazon-Anbindung; die Routinenfunktion kann bei Änderungen an Amazon ausfallen.

Es werden keine produktiven Symcon-Objekte, RoomsCatalog-Daten, Skripte oder KNX-Konfigurationen verändert. Die Radio-Routinen können später über freie Befehle in deiner Haussteuerung aufgerufen werden.

## 3. Optionale Musikbibliothek – Installationsarchitektur

Für ein Synology-NAS mit vorhandenem Docker/Container Manager siehe [ANLEITUNG_SYNOLOGY.md](ANLEITUNG_SYNOLOGY.md) und `compose.synology.yaml`. Die folgenden Schritte sind die allgemeine, alternative Installation.

    Eigene Musikdateien → Navidrome → Music Assistant mit ma_alexa
                                     ↕ HTTPS / Alexa Music Skill
                                     Echo / Echo-Multiroom-Gruppe

    IP-Symcon → Echo Remote 2 → Alexa-Routine → Ö3 auf Echo(s)

Voraussetzungen für den experimentellen Music-Skill:
- Dauerhaft laufender Rechner. Dein bestehender Windows-Rechner mit IP-Symcon kann genügen; das NAS kann die Musikdateien bereitstellen. Kein zusätzlicher physischer Rechner notwendig.
- Docker Engine + Compose auf Linux oder Docker Desktop auf unterstütztem Windows 10/11 mit WSL 2. Docker Desktop ist auf Windows Server nicht unterstützt. Auf Windows Server wäre eine unterstützte Linux-VM auf demselben Rechner eine mögliche Variante. Vor der Installation Windows-Version, Virtualisierung und Ressourcen prüfen. Unter Docker Desktop ab 4.34: Settings → Resources → Network → Enable host networking.
- Music Assistant 2.9.10 (vom Originalprojekt getestete Version) und Navidrome (Compose lädt das offizielle Image). Die Versionen später erst nach Kompatibilitätstests aktualisieren. Nicht als produktionsreife oder sicherheitsgeprüfte Plattform betrachten.
- Ein Amazon-Developer-Konto passend zu deinem Alexa-Konto. Keine AWS-Lambda-Instanz erforderlich. Der Provider nutzt auch eine inoffizielle Amazon-Konto-Anbindung.
- Für die Alexa-Musikintegration ein öffentlich erreichbarer HTTPS-Endpunkt mit gültigem Zertifikat und dedizierter Domain. **Nicht** dein Symcon-WebFront, niemals Symcon selbst veröffentlichen. Ö3 funktioniert unabhängig davon.

## 4. Lokal installieren

Das ZIP enthält den vollständigen gepinnten Upstream-Quellcode mit Änderungen. Entpacken; im Terminal in den Ordner `ma-alexa-music-skill-deAT` wechseln. Nicht in eine vorhandene Music-Assistant-Installation kopieren.

Windows PowerShell:

    New-Item -ItemType Directory -Force data/ma,data/navidrome,music
    docker compose -f compose.de-at.yaml config
    docker compose -f compose.de-at.yaml up -d
    docker compose -f compose.de-at.yaml ps
    docker compose -f compose.de-at.yaml logs --tail=100

Linux:

    mkdir -p data/ma data/navidrome music
    docker compose -f compose.de-at.yaml config
    docker compose -f compose.de-at.yaml up -d
    docker compose -f compose.de-at.yaml ps

Die Ordner sind neu und vom Produktivsystem getrennt. Navidrome bindet nur Loopback auf Port 4533; für eine VM Browserzugang auf dem VM-Desktop oder über einen privaten SSH-Tunnel verwenden. Keine LAN-/WAN-Freigabe dafür einrichten. MA nutzt Host-Netzwerk und Port 8095; Konflikte mit vorhandenen Diensten vorab prüfen. Unter Windows muss host networking beide Container erreichen lassen; falls es nicht klappt, zuerst Netzwerk/OS prüfen, nicht den Router öffnen.

- Eigene Testmusikdateien in `music` legen, ggf. den lokalen Ordner im Compose-Dokument auf einen berechtigten NAS-Mount ändern (nur-lesend).
- Im Browser auf dem Host `http://localhost:4533` öffnen, Navidrome-Ersteinrichtung durchführen, anschließend möglichst eigenen, nicht administrativen Musikbenutzer anlegen. Scannen lassen und lokal testen.
- MA unter `http://localhost:8095` öffnen. Das ist eine interne Verwaltungsoberfläche – nur dem vertrauenswürdigen LAN zugänglich machen.
- Anbieter Navidrome/OpenSubsonic hinzufügen: URL `http://127.0.0.1:4533`, Musikbenutzer und Passwort. Bibliothek synchronisieren.
- Prüfe, ob der benutzerdefinierte Provider **Alexa (experimental)** mit Domain `ma_alexa` geladen wird:

    docker compose -f compose.de-at.yaml exec music-assistant ls /app/venv/lib/python3.14/site-packages/music_assistant/providers/ma_alexa

Die Originalanleitung (`ma_provider/README.md`) beschreibt den Provider-Pfad und die Einstellungen detaillierter. Die allgemeine MA-Oberfläche bleibt unverändert; die Einrichtungsdialoge des Providers bleiben größtenteils englisch.

## 5. Music-Skill konfigurieren

**Erst fortfahren, wenn du den öffentlichen Endpunkt und dessen Sicherheit geprüft hast.** Ein praxiserprobter HTTPS-Reverse-Proxy auf demselben Host ist nötig. Eine Beispielkonfiguration liegt als `Caddyfile.de-at.example` bei. Sie ist nicht aktiviert, enthält eine Platzhalterdomain und schließt insbesondere `/queue*`, `/diag`, `/captures` und `/mastream/*` von der Veröffentlichung aus. Bestehenden Reverse-Proxy nicht überschreiben. Nur die vorgesehene HTTPS-Skill-Route freigeben, keine Weiterleitungen von 8095, 4533 oder 5056 aus dem Internet. Firewall und DNS vorab prüfen; bei CGNAT muss ein legitimer öffentlich erreichbarer Endpunkt erst eingerichtet werden. Schutz des internen Netzwerks und der Konto-/OAuth-Daten ist zwingend.

In der vorbereiteten Compose-Datei gilt `VERIFY_REQUESTS=on`: nur authentisch signierte Amazon-Direktiven werden akzeptiert. Die Setup-Prüfung kennt in dieser Version den erwarteten 403 für ihren unsignierten POST; das weist Erreichbarkeit nach, nicht Signatur oder unveränderte Request-Bytes. Falls echte Amazon-Requests abgelehnt werden, abbrechen und Ursache lokal untersuchen; **nicht** die Signaturprüfung für eine öffentliche Installation abschalten. Keine Tokens, Passwörter oder Capture-Logs öffentlich teilen. Der Community-Code ist nicht umfassend sicherheitsgeprüft.

In den Provider-Einstellungen:
- Serve the Alexa endpoint from Music Assistant: EIN
- Music server URL: `http://127.0.0.1:4533`
- Music server username/password: Navidrome-Musikbenutzer
- Amazon domain: `amazon.de`
- Skill invocation name: `hausmusik` (klein), Handoff phrase: `hausmusik auswahl`
- Expose Alexa speaker groups as players: EIN
- Catalog these music providers for voice search: nur Navidrome/autorisierten lokalen Anbieter
- Play tracks that are not on the Subsonic server: AUS (Standard für de-DE)
- Endpoint port: 5056; Public base URL: deine verifizierte HTTPS-Domain
- Amazon-Kontodaten nur lokal in den Provider-Dialog eingeben. TOTP-Secret ist ein besonders sensibler dauerhafter Schlüssel – nicht in Chat, GitHub oder die Compose-Datei eingeben. Keine Sicherheitsfunktionen des Kontos abschalten.

Dann:
1. Check the endpoint – HTTPS, DNS, HTTP-POST und Proxy prüfen.
2. Connect to Amazon – offizieller Developer-Consent im Browser. Nur bei korrektem sichtbaren Amazon-Anmeldeziel fortsetzen.
3. Set up Music Assistant – privater Development-Skill, Katalog erzeugen, hochladen und freischalten. Damit werden Bibliotheksmetadaten an Amazon übertragen. Keine öffentlichen Skills veröffentlichen.
4. Ggf. im Amazon Developer-Portal Development/Testing und Kontoverknüpfung prüfen, dann in der Alexa-App den eigenen Test-Skill prüfen.
5. Auf dem Echo testen: „Alexa, spiele [Testplaylist] auf Hausmusik“. Alternative Kandidaten: „Alexa, frage Hausmusik, spiele die Playlist [Testplaylist]“; mit Gruppe am Ende „auf Ganzes Haus“. Erst nutzen, wenn Sprachrouting und tatsächliche Ausgabe stimmen.
6. In MA prüfen, ob Echo-Geräte und Gruppen als Player verfügbar sind. Erst einen einzelnen Echo, danach zwei Geräte in einer Gruppe testen (Start, Stopp, Lautstärke, Synchronität).

Falls Amazon die Locale, den Katalog oder den privaten Skill verweigert, ist der de-DE/AT-Weg nicht nutzbar. Es ist keine Umgehung von Amazon-Beschränkungen vorgesehen. Der native Ö3-Radio-Weg läuft unabhängig davon weiter.

## 6. Fork zum Weiterentwickeln

Original: https://github.com/312-dev/ma-alexa-music-skill
Fork: https://github.com/312-dev/ma-alexa-music-skill/fork

Der Fork wurde unter https://github.com/AndreasWalder/ma-alexa-music-skill-deAT angelegt. Angepasstes Projekt separat von IPSAlexaHaussteuerung halten. Der folgende manuelle Patch-Weg ist nur für eine erneute Übernahme aus dem gepinnten Upstream-Basisstand gedacht; nicht nochmals anwenden, wenn du den angepassten Testbranch verwendest.

Wenn du den Fork erstellt hast, klone ihn und wende `de-at.patch` aus dem ZIP auf den dokumentierten Basiscommit an; der Patch enthält auch diese Anleitung, die Compose-Datei und die Symcon-Integration. Beispiel:

    git clone https://github.com/DEIN-GITHUB-NAME/ma-alexa-music-skill.git
    cd ma-alexa-music-skill
    git remote add upstream https://github.com/312-dev/ma-alexa-music-skill.git
    git fetch upstream
    git switch -c de-at-test bd2c41399b690ced4e0c7e6f99b3ab660b610eca
    git apply --check /PFAD/ZUM/de-at.patch
    git apply /PFAD/ZUM/de-at.patch
    git add .
    git commit -m "Experimental German private music skill and native Oe3 routines"
    git push -u origin de-at-test

Falls du beim Fork einen anderen Namen wählst, die Clone-URL anpassen. Nur die Quellcode-Dateien einchecken. Niemals Datenordner, eigene Musik, Zugangsdaten, Capture-Dateien oder echte Caddy-Konfiguration mit privaten Angaben einchecken. MIT-Lizenz und Original-Attribution bleiben erhalten.

## 7. Teststand dieser Version

- Python-Quellcode kompiliert (3.12).
- Drei Offline-Testfälle: de-DE, en-US sowie Ablehnung einer ungültigen Locale. Prüfen u. a. Manifest, Katalogsprache/-länder, Beispielbefehle, Playlist-Erkennung, strikte Endpoint-Setup-Prüfung.
- Compose YAML statisch geprüft; Patch gegen exakt den ursprünglichen Snapshot getestet.
- Nicht getestet: Docker-Start, MA-Integration im echten 2.9.10-Container, Anmeldung bei Amazon, Skill-Registrierung, echte Audiowiedergabe, Multiroom in AT, PHP-Lint / Ausführung in IP-Symcon. Keine Zugangsdaten erhoben, keine Geräte geschaltet.
- Für die vollständigen Upstream-Tests siehe README. Zusätzlicher lokaler Test nach Installation der Python-Abhängigkeiten: `python3 tools/test_regional.py`.
- Zur Deinstallation nur die Testcontainer stoppen: `docker compose -f compose.de-at.yaml down`. Dies löscht keine eingebundenen Daten. Datenordner separat und bewusst behandeln.

## 8. Referenzen

- ORF Ö3 – Empfangs- und Alexa-Hilfe: https://oe3.orf.at/
- Originalprojekt und Dokumentation: https://github.com/312-dev/ma-alexa-music-skill
- Amazon Alexa Music-Skills: https://developer.amazon.com/en-US/docs/alexa/music-skills/understand-the-music-skill-api.html
- Alexa – Music Catalog: https://developer.amazon.com/en-US/docs/alexa/music-skills/music-catalog.html
- Music Assistant: https://www.music-assistant.io/
- Navidrome: https://www.navidrome.org/docs/installation/docker/
- Docker host networking: https://docs.docker.com/engine/network/drivers/host/
- Docker Desktop Windows: https://docs.docker.com/desktop/setup/install/windows-install/
- Echo Remote 2 Quellcode: https://github.com/roastedelectrons/IPSymconEchoRemote
- IP-Symcon KI-Agenten-Dokumentation: https://www.symcon.de/de/llms.txt
