# Hausmusik DE/AT – Synology-Installation V0.3 (Test)

Repository: https://github.com/AndreasWalder/ma-alexa-music-skill-deAT
Testbranch: de-at-test. Das Hauptprojekt bleibt auf dem Upstream-Stand. Das lokale ZIP kann sofort verwendet werden.

## Voraussetzungen

- Synology DS718+ (Intel x86-64, vier Kerne); vorhandener Docker bzw. Container Manager.
- Music Assistant empfiehlt 2 GB Minimum, 4 GB+ bei weiteren Diensten; die Synology muss außerdem DSM und andere Container betreiben. Der DS718+ hat ab Werk 2 GB RAM und ist vom Hersteller offiziell für bis zu 6 GB spezifiziert. Vorhandene RAM-Ausstattung und freie Ressourcen prüfen. Der Prozessor ist älter, daher zunächst klein testen; CPU/RAM im Ressourcenmonitor beobachten.
- NAS und Echo im gleichen Heimnetz, freie Ports 4533, 8095, 5056 (zusätzlich ggf. MA-eigene Netzwerkports), keine WAN-Portfreigaben. Nicht parallel zu bestehenden MA-/Navidrome-Instanzen auf diesen Ports starten.
- DSM-Benutzer mit Berechtigung für Container Manager und den neuen Projektordner. Kein privilegierter Container, kein Docker-Socket, keine Freigabe sämtlicher NAS-Daten nötig.

## Schritt 1 – Projektdateien

Öffne den Testbranch auf GitHub:
https://github.com/AndreasWalder/ma-alexa-music-skill-deAT/tree/de-at-test

Code → Download ZIP. Für bestehende V0.2-Installationen stattdessen [V0.3-Update und Proxy-Anleitung](ANLEITUNG_SYNOLOGY_PROXY.md) befolgen. Entpacke den Inhalt des Repository-Ordners (nicht nur die YAML-Datei) z. B. in den neuen Ordner `/volume1/docker/hausmusik`. Bei anderem Volume bzw. Freigabepfad entsprechend anpassen.

In File Station diese Struktur erzeugen:

    hausmusik/
      compose.synology.yaml
      Caddyfile.synology
      ma_provider/         (vollständiger Provider aus GitHub)
      data/
        ma/
        navidrome/
      music/               (eigene, zur Nutzung berechtigte Testdateien)

Der Ordner music kann später auf einen eigenen Musikordner auf dem NAS gemappt werden; der Container erhält ihn nur lesend. Der Docker-Prozess muss die beiden Datenordner schreiben und den Quellcode sowie die Musikdateien lesen können. Bei ACL-Fehlern gezielt Berechtigungen prüfen; nicht pauschal chmod 777.

## Schritt 2 – Compose vor dem Start prüfen

Die beigefügte `compose.synology.yaml` enthält die drei Services (inklusive des rein lokalen Caddy-Filters). Sie verwendet relative Pfade, damit sie auch auf einem anderen Synology-Volume funktioniert.

Navidrome bindet zunächst sicher nur an `127.0.0.1` (NAS selbst). Für den normalen Zugriff aus dem vertrauenswürdigen Heimnetz ersetze im Compose-Dokument:

    ND_ADDRESS: "127.0.0.1"

durch die aktuelle, stabile **LAN-IP-Adresse deiner Synology**. Keine IP hier vorgegeben, da sie unbekannt ist. MA greift dann über diese IP zu. Prüfe, dass die DSM-Firewall nur das gewünschte Heimnetz auf den Verwaltungsports zulässt und am Router kein Portforwarding eingerichtet ist. Nicht an eine öffentliche IP binden. Alternativ Loopback beibehalten, wenn bereits ein zugelassener lokaler SSH-Tunnel benutzt wird.

Music Assistant benötigt Host-Netzwerk für lokale Geräte. Daher gelten die Ports direkt auf dem NAS. Es gibt keine zusätzlichen Port-Mappings. Musikserver und MA bleiben intern; öffentliches HTTPS für den Music-Skill ist eine spätere, separat zu prüfende Phase.

## Schritt 3 – Container Manager (DSM 7.2 mit Projektfunktion)

1. Container Manager → Projekt → Erstellen.
2. Projektname `hausmusik` auswählen.
3. Pfad zum eben angelegten Projektordner auswählen.
4. Quelle: Compose-Datei hochladen, `compose.synology.yaml` auswählen; alternativ den Inhalt in den Editor kopieren.
5. Keine Web-Station-Veröffentlichung anlegen. Zusammenfassung prüfen, Projekt erstellen/starten.
6. Unter Container bzw. Projekt → Protokoll und Statistik prüfen, ob alle drei Dienste laufen. Der erste Image-Download dauert abhängig von der Internetleitung.

Falls die ältere Docker-Oberfläche ohne Projekte installiert ist und ein autorisierter SSH-Zugang sowie Compose schon verfügbar sind, kann die Bereitstellung im Projektordner alternativ über die CLI erfolgen:

    cd /volume1/docker/hausmusik
    docker compose -f compose.synology.yaml config
    docker compose -f compose.synology.yaml up -d
    docker compose -f compose.synology.yaml ps
    docker compose -f compose.synology.yaml logs --tail=100

Bei älteren Docker-Installationen heißt das vorhandene Programm möglicherweise `docker-compose` statt `docker compose`. Nicht blind SSH, Systemzugriff oder zusätzliche Pakete installieren, falls es nicht verfügbar ist; zuerst DSM-Version und Container-Manager-Version prüfen.

## Schritt 4 – lokal testen

Im Browser auf deinem Rechner (im Heimnetz):

- Navidrome: `http://NAS-LAN-IP:4533` (wenn oben LAN-IP konfiguriert). Ersten Benutzer anlegen, danach separaten Musikbenutzer einrichten, kleine Sammlung scannen lassen.
- Music Assistant: `http://NAS-LAN-IP:8095`. MA darf nicht aus dem Internet erreichbar sein.
- Anbieter Navidrome/OpenSubsonic: URL `http://NAS-LAN-IP:4533` bzw. `http://127.0.0.1:4533`, wenn Navidrome nur auf Loopback lauscht. Zugangsdaten des Musikbenutzers lokal eintragen.
- Bibliothek erst mit wenigen eigenen Tracks testen, dann vergrößern. Smart Fades zunächst deaktiviert lassen, keine externen Musikquellen freigeben.
- Provider „Alexa“ (experimental, Domain `ma_alexa`) prüfen. Er wird beim Start aus dem eingebundenen Verzeichnis geladen. Er ist mit einer bestimmten MA-Version (2.9.10) getestet worden; nicht einfach auf eine andere Version umstellen.

Falls Container Manager einen Portkonflikt, OOM, inkompatiblen CPU-Befehl, Rechtefehler oder Importfehler meldet: Projekt stoppen, nur relevante Logzeilen ohne Tokens/Passwörter teilen. Keine produktiven Docker-Projekte löschen.

## Schritt 5 – Alexa / Öffentlicher Endpunkt

Für die geschützte Synology-Endpunkt-Konfiguration die separate [Anleitung V0.3](ANLEITUNG_SYNOLOGY_PROXY.md) befolgen. Der Caddy-Filter und der Music-Skill sind ausschließlich auf Loopback erreichbar. Der optionale öffentliche HTTPS-Zugang muss abschließend geprüft werden; nur dann die eigenen Skill-Schritte gemäß `ANLEITUNG_DE_AT.md`, Kapitel 5, durchführen.

## Radio Ö3 / IP-Symcon

Für Ö3 ist weder der eigene Music-Skill noch die komplette Docker-Installation nötig. Nutze den offiziellen Alexa-Radioweg; für das Ansteuern aus IP-Symcon ist bereits `integrations/Radio_Oe3_IPSymcon.php` (Vorschau-Modus) vorhanden. Radio-Routine zuerst manuell im echten Alexa-Konto testen, dann im Skript die Instanz-ID und exakt den Routinenamen setzen. Kein Radiorelay, keine Speicherung von Radiostreams. Multiroom muss am echten Konto geprüft werden.

## Wartung

- Datenordner `data/ma` und `data/navidrome` sichern, nicht in GitHub einchecken.
- Im Container Manager Projekt → Stoppen hält die Dienste an. Nicht „Löschen“ wählen, wenn Daten erhalten bleiben sollen.
- Neue Provider-Version zunächst separat herunterladen und prüfen. Erst dann Projekt stoppen, Quellcode ersetzen und starten. Keine bestehenden Produktivdaten anderer Projekte überschreiben.
- Bei der ersten Einrichtung weder Router noch DSM-Sicherheitsregeln automatisch verändern.

Stand: 26.12.2026. Statischer Compose-/Code-Test, kein Live-Test auf diesem NAS. Deutscher privater Music-Skill funktioniert nicht garantiert in AT. Originalprojekt MIT; Fork bleibt öffentlich, keine privaten IP-Adressen oder Zugangsdaten committen.

Quellen:
- Synology Container Manager Projekt: https://kb.synology.com/en-global/DSM/help/ContainerManager/docker_project
- Synology CPU-Daten: https://kb.synology.com/en-ca/DSM/tutorial/What_kind_of_CPU_does_my_NAS_have
- Music Assistant Installation: https://www.music-assistant.io/installation/
- Navidrome-Konfiguration: https://navidrome.org/docs/usage/configuration/options/
