# Morgenpodcast

Serena und Ryan sprechen den deutschen Dialog mit Qwen3-TTS auf der CPU des GitHub-Runners. FFmpeg normalisiert die Lautheit und erzeugt eine Mono-MP3 mit 128 kbit/s. Es werden keine kostenpflichtigen Sprach- oder Textdienste verwendet. Drive-Speicher und Actions-Kontingente beachten.

## Sofort testen

Unter Actions → Morning Podcast → Run workflow auf main beide Haken auslassen. Nach erfolgreichem Lauf steht die neutrale Demo drei Tage als öffentliches Artefakt bereit. Keine privaten Daten in demo.txt eintragen.

Für den lokalen Test Python 3.11, FFmpeg mit libmp3lame, curl, Bash, shasum, Make und einen C-Compiler installieren. Unter Ubuntu mit vorhandenem Python 3.11 etwa mit `sudo apt install ffmpeg curl libdigest-sha-perl build-essential libopenblas-dev python3.11-venv`. Auf macOS die Xcode Command Line Tools installieren und mit Homebrew `brew install python@3.11 ffmpeg`. Im Projektordner ausführen

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
bash models.sh
python -m unittest
python podcast.py
ffmpeg -v error -xerror -i outputs/demo.mp3 -f null -
```

Der erste Download umfasst etwa 2,5 GB. Modelle und Build-Dateien gehören nicht ins Repository. Das Skript models.sh lädt eine festgelegte Revision des [Qwen3-TTS 0.6B CustomVoice](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice) und baut die [C-Implementierung](https://github.com/gabriele-mastrapasqua/qwen3-tts/tree/ef339be58a778b062e1c14382347964552eae007). Beide Gewichtedateien werden gegen voices.sha256 geprüft. Unter Linux wird OpenBLAS verwendet, auf macOS Accelerate. Auf GitHub wird nur der Modellordner zwischengespeichert. Die Testfolge kann auf einer CPU mehrere Minuten Rechenzeit benötigen.

## Google Drive einmal einrichten

1. Ein separates Google-Konto verwenden, da die folgende OAuth-Freigabe das gesamte Drive dieses Kontos umfasst. In „Meine Ablage“ zwei private Ordner für Eingang und Ausgabe erstellen. Jeweils die ID hinter /folders/ ohne URL-Parameter kopieren.
2. In der [Google Cloud Console](https://console.cloud.google.com/) ein Projekt erstellen und unter APIs und Dienste die Google Drive API aktivieren. In Google Auth Platform unter Branding App-Name und Kontakt hinterlegen. Unter Audience extern wählen und das eigene Konto als Testnutzer hinzufügen. Unter Data Access den Scope `https://www.googleapis.com/auth/drive` eintragen. Für den Dauerbetrieb die App vor der Tokenausstellung auf In production setzen, da externe Test-Tokens üblicherweise nach sieben Tagen ablaufen. Nur die eigene App autorisieren.
3. Unter Clients eine OAuth-Client-ID vom Typ Webanwendung erstellen. Als autorisierten Weiterleitungs-URI exakt `https://developers.google.com/oauthplayground` eintragen.
4. Im [OAuth Playground](https://developers.google.com/oauthplayground/) über das Zahnrad „Use your own OAuth credentials“ aktivieren, Client-ID und Client-Secret eintragen, Offline-Zugriff und erneute Zustimmung wählen. Den obigen Drive-Scope autorisieren und mit „Exchange authorization code for tokens“ ein Refresh-Token abrufen.
5. In GitHub unter Settings → Secrets and variables → Actions → New repository secret fünf Secrets speichern. CLIENT_ID und CLIENT_SECRET stammen vom Webclient, REFRESH_TOKEN aus dem Playground, INPUT_FOLDER und OUTPUT_FOLDER sind die jeweiligen Ordner-IDs. Keine Werte ins Repository, in Issues oder in Workflow-Eingaben schreiben. Änderungen an Workflows und Python-Code vor der Übernahme prüfen.

## Betrieb

### Vom ChatGPT Daily Brief zur MP3

Im privaten Eingangsordner ein natives Google-Dokument namens „Daily Brief – Podcast“ anlegen. Dieses Dokument enthält ausschließlich fertige Dialoge. Zusätzlich im selben privaten Ordner „Daily Brief – Recherche“ als Google-Dokument anlegen. Beide Links nur in der privaten Aufgabe hinterlegen. Im ChatGPT-Konto mit verbundenem Google Drive die bestehende Briefing-Aufgabe täglich stündlich von 00:45 bis einschließlich 05:45 Uhr Europe/Berlin ausführen. Die Aufgabe benötigt Schreibzugriff auf das Dokument. Folgenden Auftrag mit dem privaten Dokumentlink in der Aufgabe ergänzen. Den Link nicht ins Repository schreiben. Die Freigabe für geplante Schreibzugriffe muss im ChatGPT-Konto aktiv sein. Meldet ChatGPT eine erforderliche Nutzeraktion, in der ursprünglichen Aufgabe die Freigabe überprüfen und den Status kontrollieren. Bei einer fehlenden Übergabe kann der vollständige Hördialog aus dem Chat mitsamt Datum und Quellen in das Dokument kopiert werden.

> Prüfe den ersten Eintrag im Podcast-Dokument. Bei vollständiger Tagesfolge still beenden. Fehlt im Recherche-Dokument ein heutiger Eintrag, dort zuerst das Berliner Tagesdatum, fünf Meldungen mit Fakten und je einem HTTPS-Originalartikel sowie ---ENDE--- voranstellen. Vor 04 Uhr diesen Lauf nach dem Sichern der neuen Recherche beenden. Liegt die heutige Recherche schon vor, direkt daraus den Dialog erstellen. Ab 04 Uhr bei fehlender Recherche beide Schritte im selben Lauf versuchen. Erstelle einen individuellen deutschen Hördialog zu denselben fünf Meldungen mit identischen Quellen in derselben Reihenfolge. Keine Standardfragen, Textbausteine oder erfundenen Details. Insgesamt 850 bis 1050 Wörter je nach Informationsgehalt, zwei Stimmen, wechselnd A: und B: am Zeilenanfang. Am Ende nur ein Satz mit höchstens 25 Wörtern zu digitalen BMW-Ladeproblemen. Füge den neuen Beitrag per Google Docs insertText am Anfang des privaten Dokuments ein. Frühere Beiträge erhalten. Erste Zeile ist das heutige Berliner Datum YYYY-MM-DD. Danach folgen ausschließlich die Sprecherzeilen, dann eine eigene Zeile mit ---QUELLEN--- und genau fünf Zeilen mit je einer vollständigen Quell-URL. Schließe mit der eigenen Zeile ---ENDE--- und zwei Zeilenumbrüchen ab. GitHub verwendet nur den ersten Eintrag. Bei wachsendem Archiv regelmäßig die ältesten Einträge archivieren.

GitHub Actions prüft täglich um 02:17, 03:17, 04:15, 04:37, 04:55, 05:15, 05:37 und 05:55 Uhr in Europe/Berlin die Ausgabe. Eine vorhandene Tages-MP3 beendet den jeweiligen Lauf. Die Verarbeitung akzeptiert nur ein aktuelles Dokument mit fünf Quellen. Bei veraltetem oder unvollständigem Inhalt prüft der geplante Lauf bis zu 15 Minuten lang jede Minute erneut. Fehlt das Dokument, greift der nächste geplante Lauf. Die ChatGPT-Aufgabe soll bei vollständigem Tageseintrag nichts ändern und für unerreichbare Quellen andere verlässliche Artikel auswählen. Das Ziel ist 06:20 Uhr. Verzögerungen oder Ausfälle bei ChatGPT, Drive oder GitHub können die Bereitstellung verhindern. GitHub kann Zeitpläne öffentlicher Repositories nach längerer Inaktivität deaktivieren.

Nur „Cloud-Test“ markieren, um das aktuelle Dokument mit dem Präfix Brief-Test- und der GitHub-Lauf-ID zu verarbeiten. Optional einen ISO-Zeitpunkt mit Zeitzone eingeben. Dann wartet der Runner bis zu zehn Minuten auf eine neuere Dokumentversion. Die tägliche Ausgabe bleibt dabei erhalten. In Drive liegen anschließend YYYY-MM-DD.txt und YYYY-MM-DD-Quellen.txt im Eingang sowie YYYY-MM-DD.mp3 in der Ausgabe. Der Runner lädt alle drei Dateien zur Kontrolle erneut und vergleicht die Bytes. Qwen3-TTS erzeugt Mono-Audio mit 24 kHz. Die MP3 wird nach Sprachfilterung und Lautheitsnormalisierung mit 44,1 kHz kodiert.

### Eigenes Skript

Für eine manuelle Folge nur den Drive-Haken setzen. Vor dem Lauf eine UTF-8-Textdatei mit Berliner Tagesdatum im Format YYYY-MM-DD.txt hochladen, beispielsweise 2026-12-15.txt. Keine Google-Docs-Datei verwenden. Pro Zeile einen Beitrag schreiben, beide Rollen verwenden und etwa 850 bis 1100 Wörter anstreben. Beispiel für das Format

```text
A: Guten Morgen und willkommen zum Spaziergang.
B: Heute hören wir uns auf dem Marktplatz um.
```

Zum ersten vollständigen Test demo.txt mit Tagesdatum in Drive hochladen und den manuellen Lauf mit Drive-Haken starten. Die Datei YYYY-MM-DD.mp3 erscheint im Ausgabeordner. Wiederholungen ersetzen die gleichnamige Datei. Drive-Audio wird ausschließlich in Drive veröffentlicht. Es gibt keinen automatischen Ersatz für fehlende Skripte.

Bei fehlenden oder doppelten Namen die Ordner prüfen. Bei HTTP 400 oder 401 OAuth-Freigabe und Refresh-Token erneuern, bei 403 Rechte und Kontingent prüfen. Bei zu kurzen oder langen Folgen Textmenge anpassen. Von 315 bis 595 Sekunden bleibt das Sprechtempo unverändert. Die Tempoanpassung ist auf den Faktor 0,8 bis 1,32 begrenzt. Nur fertige Dateien zwischen 300 und 600 Sekunden werden hochgeladen.


## Datenschutz

Morning Podcast ist eine private Anwendung für das eigene Google-Konto. Die OAuth-Berechtigung umfasst das gesamte Drive einschließlich Schreib- und Löschrechten. Der Workflow sucht im konfigurierten Eingang nach dem datierten Text, liest ihn und erstellt oder aktualisiert die Tagesdatei im Ausgabeordner. Die App löscht keine Drive-Dateien. Die Sprachsynthese erfolgt auf einem temporären GitHub-Actions-Runner. Google Drive speichert Skript und Audio bis zur manuellen Löschung. Die OAuth-Zugangsdaten liegen als GitHub Actions Secrets vor. Der Workflow veröffentlicht nur die neutrale Demo als Artefakt. Technische Laufdaten sind in den öffentlichen Actions-Protokollen sichtbar. Keine vertraulichen Inhalte oder Zugangsdaten in Skripte schreiben.

Die Daten dienen nur der Podcast-Erzeugung. Der Zugriff lässt sich unter [Google-Kontoverbindungen](https://myaccount.google.com/connections) widerrufen. Zum Entfernen der gespeicherten Daten die Dateien in Drive und die Secrets im Repository löschen. Kontakt über die Supportadresse auf dem Google-Zustimmungsbildschirm.

## Nutzung

Für den privaten Eigengebrauch mit eigenen oder zur Verarbeitung freigegebenen Texten. Der Betrieb setzt ein eigenes Google-Konto und ein kontrolliertes GitHub-Repository voraus. Die Bereitstellungszeit hängt von den beteiligten Diensten ab.
