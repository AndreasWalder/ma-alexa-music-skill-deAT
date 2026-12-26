# Hausmusik DE/AT V0.3 – zusätzlicher Synology-Schutz-Proxy

## Ziel

Das bestehende Docker-Projekt erhält einen dritten Container (Caddy). DSM beendet TLS, Caddy filtert die erlaubten HTTP-Pfade und Weiterleitungsmethoden, der eigentliche Music-Skill lauscht nur auf Loopback. Die Standard-Weboberflächen bleiben intern. Keine neue Router-Regel oder Firewall-Regel wird automatisch erstellt.

    Amazon HTTPS:443
        → DSM Reverse Proxy (443 oder interner 8443, siehe unten)
        → HTTP 127.0.0.1:5080 (Caddy)
        → HTTP 127.0.0.1:5056 (Alexa Music-Skill)

V0.3 setzt auf dem getesteten V0.2-Quellcode auf, ändert keine Bibliotheksdaten und verwendet weiterhin das vorhandene Music-Assistant-Image. Für `MA_ALEXA_SYNOLOGY_PROXY=1` werden die Diagnose-/Queue-/MA-Echtzeitstream-Routen gar nicht erst registriert; ohne strikte Signaturprüfung startet die Schnittstelle nicht. Caddy hat keine Admin-API und akzeptiert keine Verbindungen aus dem LAN. Das ist zusätzliche Absicherung, keine vollständige Sicherheitsprüfung des Community-Projekts.

## 1. Vorhandenes V0.2-Projekt aktualisieren (DSM)

1. Dialog für eine öffentliche DSM-Regel vorläufig abbrechen. Wenn Port 443 belegt ist, bestehenden Dienst unverändert lassen.
2. V0.3 aus dem GitHub-Testbranch herunterladen. Im Container Manager **nur** das Projekt hausmusik stoppen, nicht löschen.
3. Bestehende Datenordner und die aktuelle `docker-compose.yml` sichern. Sicherung ausschließlich privat auf dem NAS.
4. Folgende drei Dateien aus V0.3 in den bereits vorhandenen Projektordner kopieren/ersetzen:
   - `ma_provider/provider.py`
   - `ma_provider/webserver.py`
   - `Caddyfile.synology` (neu, im Wurzelordner neben docker-compose.yml)
5. Im Container Manager → Projekt hausmusik → YAML-Konfigurationen die **aktuelle** Compose-Datei bearbeiten. Unter der vorhandenen Umgebung von music-assistant ergänzen:

       MA_ALEXA_SYNOLOGY_PROXY: "1"

   `VERIFY_REQUESTS: "on"` unverändert lassen. **ND_ADDRESS nicht zurücksetzen!** Die bereits funktionierende lokale NAS-IP in der Navidrome-Konfiguration behalten.
6. Unter `services:` auf gleicher Einrückungsebene wie `navidrome:` folgenden dritten Dienst ergänzen:

       alexa-proxy:
         image: caddy:2.11.9-alpine
         network_mode: host
         restart: unless-stopped
         volumes:
           - ./Caddyfile.synology:/etc/caddy/Caddyfile:ro

   Die neue vollständige `compose.synology.yaml` ist ebenfalls beigefügt, aber nicht blind über die lokal angepasste `docker-compose.yml` kopieren. Der Caddyfile-Mount muss eine echte Datei sein, kein versehentlich als Verzeichnis angelegter Pfad.
7. Speichern/neu bereitstellen und starten. In Container Manager prüfen, dass alle drei Container laufen. Bei einem Konflikt auf Port 5080 oder 5056 abbrechen, nicht andere Dienste stoppen.

## 2. Music Assistant vorbereiten

Im eigenen Alexa-Provider die dedizierte HTTPS-Adresse eintragen, z. B. `https://hausmusik.DEINNAME.synology.me` (DEINNAME ersetzen). Public base URL enthält weder internen Port 5080/5056 noch einen Pfad. `Serve the Alexa endpoint from Music Assistant` bleibt aktiviert, Endpoint port 5056, externe MA-Quellen bleiben deaktiviert. Speichern; die Logmeldung muss den Listener auf Port 5056 bestätigen. Wenn die Provider-Konfiguration fehlt, kann Caddy bereits laufen, liefert für erlaubte Routen aber 502, bis MA den Listener gestartet hat.

## 3. Lokale Schutzprüfung vor externem Zugriff

Falls im Container Manager ein Terminal des Caddy-Containers verfügbar ist, dort ohne zusätzliche externe Berechtigungen prüfen:

    caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
    wget -S -O- http://127.0.0.1:5080/healthz
    wget -S -O- http://127.0.0.1:5080/diag
    wget -S -O- http://127.0.0.1:5080/captures
    wget -S -O- http://127.0.0.1:5080/queue

Erwartet: healthz HTTP 200 mit {"ok":true}; die übrigen Anfragen HTTP 404. Erst nach bestandener Schutzprüfung fortsetzen. Vom PC im Heimnetz darf ein direkter Aufruf der NAS-IP auf 5080 oder 5056 nicht funktionieren. Die Anmeldungen auf MA 8095 und Navidrome 4533 bleiben intern erreichbar.

## 4. DSM-Reverse-Proxy-Regel

Systemsteuerung → Anmeldeportal → Erweitert → Reverse Proxy → Erstellen. Nur eine eigene Regel anlegen, keine bestehende verändern:

| Feld | Wert |
|---|---|
| Name | Hausmusik-Alexa |
| Quelle Protokoll | HTTPS |
| Quelle Hostname | hausmusik.DEINNAME.synology.me |
| Quelle Port | 443, falls verfügbar; bei Konflikt zunächst freier interner Port 8443 |
| Ziel Protokoll | HTTP |
| Ziel Hostname | 127.0.0.1 |
| Ziel Port | 5080 |

Kein Wildcard-Quellhostname (*), kein Ziel 5056, 8095 oder 4533. Stelle unter DSM → Sicherheit → Zertifikat sicher, dass der Regel ein gültiges öffentlich vertrauenswürdiges Zertifikat für den exakten Hostnamen oder passenden Wildcard-Namen zugeordnet ist. Ein Zertifikat allein macht den Dienst nicht erreichbar. Kein Zertifikat ersetzen, das andere Dienste verwenden.

## 5. Port-443-Konflikt

Amazon dokumentiert für HTTPS-Custom-Skills Port 443; beim experimentellen Music-Skill verlassen wir uns nicht auf Nichtstandard-Ports. Daher planen wir öffentliche HTTPS-Erreichbarkeit auf **443**. Wenn DSM Port 443 bereits für eine andere Anwendung verwendet, kann die neue Regel intern auf 8443 lauschen, sofern dieser frei ist. Eine externe 443→NAS:8443-Weiterleitung ist nur dann sinnvoll, wenn der öffentliche Port 443 nicht bereits einem vorhandenen Dienst zugeordnet ist. Zuerst Router-Regeln, öffentlichen Anschluss (CGNAT/IPv6), Firewall, Zertifikat und DNS prüfen. Keine bestehende Portfreigabe überschreiben und keine pauschale NAS-Freigabe anlegen. Wenn 443 bereits öffentlich belegt ist, muss der vorhandene öffentliche Reverse Proxy ggf. anhand des Hostnamens routen; alternativ muss ein eigener öffentlich erreichbarer HTTPS-Zugang geplant werden. Wenn der Anschluss keinen eingehenden Zugriff unterstützt, kann DDNS das nicht allein beheben.

Vor jeder neuen externen Freigabe Schutzprüfung aus Schritt 3 abschließen und ausdrücklich festlegen, dass ausschließlich der richtige Reverse-Proxy-Hostname erreichbar sein soll. Andere Dienste und Router-Einstellungen bleiben unverändert.

## 6. Erst nach der kontrollierten Freigabe

Aus einem externen Netz (Mobilfunk statt WLAN) mit gültigem HTTPS prüfen:
- `https://hausmusik.DEINNAME.synology.me/healthz`: 200.
- `/diag`, `/captures`, `/queue`: 404.
- Keine NAS-Administrationsseite unter dem neuen Hostnamen.
- Der unsignierte Music-POST muss vom Backend mit 403 zurückgewiesen werden. Der integrierte Check the endpoint kennt diesen erwarteten Status. Niemals Signaturprüfung deaktivieren.

Danach in MA Check the endpoint und erst danach Amazon Developer-Consent/Skill-Einrichtung. Die Akzeptanz eines privaten de-DE-Music-Skills durch Amazon ist weiterhin nicht bestätigt. Keine Tokens, Passwörter oder private IP-/Domain-Konfigurationen in öffentlichen Fork übernehmen.

## Rückbau

Neue öffentliche Regel bzw. ausschließlich die neu eingerichtete Weiterleitung deaktivieren; Caddy-Container stoppen. Bei einem Code-Rollback zuerst den öffentlichen Zugang entfernen, bevor V0.2 wieder gestartet wird. Gesicherte YAML und zwei Provider-Dateien zurückspielen, die Datenordner behalten. Kein Projekt und keine Datenbank löschen.

## Tests und Quellen

Lokale HTTP-Tests prüfen die Loopback-Bindung, abgelehnte Admin-Pfade, Health-Route und strikten 403 bei unsigniertem POST. Caddy-Konfiguration und DSM sind auf dem konkreten NAS noch zu validieren. Keine externe Freigabe oder reale Wiedergabe automatisch ausgeführt.

- Caddy bind: https://caddyserver.com/docs/caddyfile/directives/bind
- Caddy handle: https://caddyserver.com/docs/caddyfile/directives/handle
- Caddy-Image: https://hub.docker.com/_/caddy/
- DSM Reverse Proxy: https://kb.synology.com/de-de/DSM/help/DSM/AdminCenter/system_login_portal_advanced
- Amazon HTTPS: https://developer.amazon.com/en-US/docs/alexa/custom-skills/host-a-custom-skill-as-a-web-service.html
