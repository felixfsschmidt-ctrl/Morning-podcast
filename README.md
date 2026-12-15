# Morgenpodcast

Kerstin und Thorsten sprechen ein vorbereitetes deutsches Dialogskript. Piper läuft lokal auf dem Runner. FFmpeg normalisiert die Lautheit und erzeugt eine Mono-MP3 mit 96 kbit/s. Es werden keine kostenpflichtigen Sprach- oder Textdienste verwendet. Drive-Speicher und Actions-Kontingente beachten.

## Sofort testen

Unter Actions → Morning Podcast → Run workflow auf main beide Haken auslassen. Nach erfolgreichem Lauf steht die neutrale Demo drei Tage als öffentliches Artefakt bereit. Keine privaten Daten in demo.txt eintragen.

Für den lokalen Test Python 3.11, FFmpeg mit libmp3lame, curl, Bash und shasum installieren. Unter Ubuntu mit vorhandenem Python 3.11 etwa mit `sudo apt install ffmpeg curl libdigest-sha-perl python3.11-venv`. Auf macOS mit Homebrew `brew install python@3.11 ffmpeg`. Im Projektordner ausführen

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt defusedxml==0.7.1
python -m pip check
bash models.sh
python -m unittest
python podcast.py
ffmpeg -v error -xerror -i outputs/demo.mp3 -f null -
```

Der Download umfasst rund 126 MB. Bei Prüfsummenfehlern die Modelle vor einer Änderung der Hashes prüfen. Vor Weiterverwendung die Modellkarten für [Kerstin](https://huggingface.co/rhasspy/piper-voices/tree/main/de/de_DE/kerstin/low) und [Thorsten](https://huggingface.co/rhasspy/piper-voices/tree/main/de/de_DE/thorsten/low) beachten.

## Google Drive einmal einrichten

1. Ein separates Google-Konto verwenden, da die folgende OAuth-Freigabe das gesamte Drive dieses Kontos umfasst. In „Meine Ablage“ zwei private Ordner für Eingang und Ausgabe erstellen. Jeweils die ID hinter /folders/ ohne URL-Parameter kopieren.
2. In der [Google Cloud Console](https://console.cloud.google.com/) ein Projekt erstellen und unter APIs und Dienste die Google Drive API aktivieren. In Google Auth Platform unter Branding App-Name und Kontakt hinterlegen. Unter Audience extern wählen und das eigene Konto als Testnutzer hinzufügen. Unter Data Access den Scope `https://www.googleapis.com/auth/drive` eintragen. Für den Dauerbetrieb die App vor der Tokenausstellung auf In production setzen, da externe Test-Tokens üblicherweise nach sieben Tagen ablaufen. Nur die eigene App autorisieren.
3. Unter Clients eine OAuth-Client-ID vom Typ Webanwendung erstellen. Als autorisierten Weiterleitungs-URI exakt `https://developers.google.com/oauthplayground` eintragen.
4. Im [OAuth Playground](https://developers.google.com/oauthplayground/) über das Zahnrad „Use your own OAuth credentials“ aktivieren, Client-ID und Client-Secret eintragen, Offline-Zugriff und erneute Zustimmung wählen. Den obigen Drive-Scope autorisieren und mit „Exchange authorization code for tokens“ ein Refresh-Token abrufen.
5. In GitHub unter Settings → Secrets and variables → Actions → New repository secret fünf Secrets speichern. CLIENT_ID und CLIENT_SECRET stammen vom Webclient, REFRESH_TOKEN aus dem Playground, INPUT_FOLDER und OUTPUT_FOLDER sind die jeweiligen Ordner-IDs. Keine Werte ins Repository, in Issues oder in Workflow-Eingaben schreiben. Änderungen an Workflows und Python-Code vor der Übernahme prüfen.

## Betrieb

GitHub Actions startet täglich um 05:08 Uhr in Europe/Berlin. Ein zweiter Lauf um 05:42 Uhr prüft den Ausgabeordner und produziert die Folge nur, wenn die Tages-MP3 fehlt. Das Ziel ist 06:20 Uhr einschließlich Wochenende und Zeitumstellung. Ein ausgeschalteter Mac hat keinen Einfluss. GitHub kann Läufe verzögern oder auslassen und Zeitpläne öffentlicher Repositories nach längerer Inaktivität deaktivieren. Actions muss aktiviert sein.

### Automatische Folge

Für den vollständigen manuellen Test nur „Cloud-Test“ markieren. Dieser Modus nutzt die fünf Secrets und schreibt Dateien mit dem Präfix Cloud-Test-, damit die reguläre Ausgabe erhalten bleibt. Der zeitgesteuerte Ablauf braucht keine Eingabe. In Drive liegen anschließend YYYY-MM-DD.txt und YYYY-MM-DD-Quellen.txt im Eingang sowie YYYY-MM-DD.mp3 in der Ausgabe. Reserviere diese Namen für die Automatik. Beim Wiederholen des Tests werden vorhandene gleichnamige Testdateien aktualisiert. Der Runner lädt alle drei Dateien zur Kontrolle erneut und vergleicht die Bytes.

Die Redaktion läuft eigenständig auf einem Ubuntu-Runner. Sie wählt fünf Themen aus bis zu sieben Tage alten RSS- und Atom-Beiträgen von The Decoder, Heise, t3n, Bimmer Today, electrive und Elektroauto News. Neuere Meldungen, verschiedene Quellen und Themen zu KI-Agenten, BMW und Elektromobilität haben Vorrang. Der kurze Ladehinweis bezieht sich nur auf diese Feeds. Fehlende Treffer sagen nichts über die tatsächliche Zahl der Kundenprobleme aus. Die Auswahl kann vom separaten Chat-Briefing abweichen.

Das quantisierte [Qwen-Modell](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF) schreibt den Dialog auf der CPU über einen temporären, nur lokal erreichbaren llama.cpp-Server. Es gibt keinen externen KI-Aufruf. Die Modellgewichte werden nach Prüfung der SHA-256-Summe zwischengespeichert. Auf dem Runner sind dafür etwa 2,1 GB Download beim ersten Start nötig. Die Recherche erhält keine Drive-Secrets. Nur öffentliche Feeds und Gewichte werden geladen. Automatische Zusammenfassungen können Fehler enthalten. Für wichtige Aussagen die Quellenliste prüfen.

Bei zu wenigen Beiträgen, unbrauchbarem Dialog, fehlgeschlagenem Download oder zu großer Abweichung von der Ziellänge bricht der Lauf ab. In Actions die fehlgeschlagene Stufe prüfen. Zur manuellen Wiederholung eines geplanten Laufs „Re-run all jobs“ wählen.

### Eigenes Skript

Für eine manuelle Folge nur den Drive-Haken setzen. Vor dem Lauf eine UTF-8-Textdatei mit Berliner Tagesdatum im Format YYYY-MM-DD.txt hochladen, beispielsweise 2026-12-15.txt. Keine Google-Docs-Datei verwenden. Pro Zeile einen Beitrag schreiben, beide Rollen verwenden und etwa 850 bis 1100 Wörter anstreben. Beispiel für das Format

```text
A: Guten Morgen und willkommen zum Spaziergang.
B: Heute hören wir uns auf dem Marktplatz um.
```

Zum ersten vollständigen Test demo.txt mit Tagesdatum in Drive hochladen und den manuellen Lauf mit Drive-Haken starten. Die Datei YYYY-MM-DD.mp3 erscheint im Ausgabeordner. Wiederholungen ersetzen die gleichnamige Datei. Drive-Audio wird ausschließlich in Drive veröffentlicht. Es gibt keinen automatischen Ersatz für fehlende Skripte.

Bei fehlenden oder doppelten Namen die Ordner prüfen. Bei HTTP 400 oder 401 OAuth-Freigabe und Refresh-Token erneuern, bei 403 Rechte und Kontingent prüfen. Bei zu kurzen oder langen Folgen Textmenge anpassen. Die Tempoanpassung ist auf den Faktor 0,8 bis 1,2 begrenzt. Nur fertige Dateien zwischen 300 und 480 Sekunden werden hochgeladen.


## Datenschutz

Morning Podcast ist eine private Anwendung für das eigene Google-Konto. Die OAuth-Berechtigung umfasst das gesamte Drive einschließlich Schreib- und Löschrechten. Der Workflow sucht im konfigurierten Eingang nach dem datierten Text, liest ihn und erstellt oder aktualisiert die Tagesdatei im Ausgabeordner. Die App löscht keine Drive-Dateien. Die Sprachsynthese erfolgt auf einem temporären GitHub-Actions-Runner. Google Drive speichert Skript und Audio bis zur manuellen Löschung. Die OAuth-Zugangsdaten liegen als GitHub Actions Secrets vor. Der Workflow veröffentlicht nur die neutrale Demo als Artefakt. Technische Laufdaten sind in den öffentlichen Actions-Protokollen sichtbar. Keine vertraulichen Inhalte oder Zugangsdaten in Skripte schreiben.

Die Daten dienen nur der Podcast-Erzeugung. Der Zugriff lässt sich unter [Google-Kontoverbindungen](https://myaccount.google.com/connections) widerrufen. Zum Entfernen der gespeicherten Daten die Dateien in Drive und die Secrets im Repository löschen. Kontakt über die Supportadresse auf dem Google-Zustimmungsbildschirm.

## Nutzung

Für den privaten Eigengebrauch mit eigenen oder zur Verarbeitung freigegebenen Texten. Der Betrieb setzt ein eigenes Google-Konto und ein kontrolliertes GitHub-Repository voraus. Die Bereitstellungszeit hängt von den beteiligten Diensten ab.
