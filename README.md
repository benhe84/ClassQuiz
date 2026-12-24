<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<div align="center">
    <img src="logo.png" alt="ClassQuiz-Logo: ein Q, dessen Strich ein Haken ist" height="100" width="100">
    <h1>ClassQuiz</h1>
    <p>Quiz erstellen, PIN am Beamer zeigen, live mit der Klasse spielen.</p>
</div>

ClassQuiz ist eine quelloffene Quizplattform für den Unterricht, die du selbst betreiben kannst. Die Lernenden brauchen kein Konto: Sie geben am Handy den PIN ein und spielen mit.

> **Eigenständige Weiterentwicklung.** Dieses Repository baut auf [ClassQuiz von Mawoka](https://github.com/mawoka-myblock/ClassQuiz) auf und wird unabhängig davon gepflegt. Oberfläche, Icon und viele Funktionen weichen vom Original ab. Das Original läuft unter [classquiz.de](https://classquiz.de).
>
> *This is an independently maintained version of ClassQuiz with a German README. For the original project, see [mawoka-myblock/ClassQuiz](https://github.com/mawoka-myblock/ClassQuiz).*

| Frage am Beamer | Auswertung |
| --- | --- |
| ![Frage mit vier farbigen Antworten, jede mit eigener Form](docs/bilder/beamer-frage.webp) | ![Verteilung der Antworten und Bestenliste](docs/bilder/beamer-auswertung.webp) |

| Quizübersicht | Handy |
| --- | --- |
| ![Liste der eigenen Quiz mit Kategorien und Filtern](docs/bilder/quizuebersicht.webp) | <img src="docs/bilder/handy.webp" alt="Vier große Antwortflächen auf dem Handy" width="200"> |

## Funktionen

**Quiz erstellen**

- Fragetypen: Multiple-Choice, Mehrfachauswahl, Zahlenbereich, Reihenfolge, Texteingabe, Zuordnen, Lückentext und Abstimmung, dazu Folien ohne Frage
- Formeln mit Brüchen, Wurzeln und Einheiten, Programmcode mit Einrückungen und Farben
- Bilder und Videos hochladen oder Bilder bei Pixabay suchen
- Kategorien: vorgeschlagene Fächer oder eigene Namen wie „Lernfeld 4“
- Import aus Kahoot! und Excel, Export als Excel- oder ClassQuiz-Datei
- Quiz duplizieren oder als Arbeitsblatt mit Lösungsblatt drucken
- Quiz mit anderen Konten teilen: nur nutzen oder zusammenarbeiten
- Bildquellen von Pixabay erscheinen automatisch mit Titel, Urheberschaft und Lizenz

**Spielen**

- Beitritt per PIN oder QR-Code, ohne Konto
- Jede Antwort hat Farbe und Form, damit sie auch ohne Farbsehen erkennbar ist
- Bestenliste, Fernbedienung vom Handy, Ergebnisse zum Herunterladen
- Teammodus mit zwei bis vier Teams und gemeinsamer Wertung
- Schwere Fragen nach dem Spiel als neues Quiz übernehmen
- Übungsmodus zum Lernen ohne laufendes Spiel

**Allgemein**

- Hell und dunkel, für Beamer, Computer und Handy
- Kontenverwaltung: Konten anlegen, sperren und löschen, auch bei ausgeschalteter Registrierung
- Anmeldung mit Passwort, auf Wunsch mit zweitem Faktor, Google, GitHub oder eigenem OpenID-Dienst

## Was ist anders als im Original?

- Neue Gestaltung aller Seiten und neues Icon
- Zuordnen, Lückentext, Formeln und Programmcode
- Kontenverwaltung für das Kollegium
- Teammodus, Freigaben, Arbeitsblätter, Duplizieren und Wiederholungsquiz
- Spitznamen in gespeicherten Ergebnissen verschwinden nach 14 Tagen
- Kategorien mit Filter in der Quizübersicht und unter „Erkunden“
- Quizübersicht mit Suche, Sortierung und Anzeige des letzten Spiels
- Pixabay-Suche auf Deutsch und mit verständlichen Fehlermeldungen
- E-Mails auf Deutsch oder Englisch, je nach Browser
- Behobene Fehler bei Kahoot-Import, Videoupload, Captcha, API-Schlüsseln und Zugriffsrechten

## Installation

Du brauchst [Docker mit Compose](https://docs.docker.com/compose/install/), Git und eine Adresse mit HTTPS. Vor ClassQuiz gehört also ein Reverse Proxy, der die Verschlüsselung übernimmt und an Port 8000 weiterleitet.

**1. Herunterladen**

```bash
git clone https://github.com/benhe84/ClassQuiz.git
cd ClassQuiz
```

**2. Einstellungen anlegen**

Erzeuge zuerst einen geheimen Schlüssel:

```bash
openssl rand -hex 32
```

Lege dann neben der `docker-compose.yml` eine Datei `docker-compose.override.yml` an. Docker liest sie automatisch mit. Git ignoriert sie, deshalb landen deine Passwörter nicht im Repository, und Aktualisierungen überschreiben sie nicht.

```yaml
services:
  api:
    environment: &einstellungen
      SECRET_KEY: "hier den erzeugten Schlüssel einsetzen"
      ROOT_ADDRESS: "https://quiz.example.de" # ohne / am Ende

      MAIL_SERVER: "smtp.example.de"
      MAIL_PORT: "587"
      MAIL_ADDRESS: "quiz@example.de"
      MAIL_USERNAME: "quiz@example.de"
      MAIL_PASSWORD: "Passwort"
      SKIP_EMAIL_VERIFICATION: "False" # "True": Konten gelten ohne Bestätigungsmail

      # PIXABAY_API_KEY: "" # für die Bildersuche, siehe unten
  worker:
    environment: *einstellungen
```

> **Wichtig:** Übernimm den voreingestellten `SECRET_KEY` nicht. Er steht öffentlich im Repository, und wer ihn kennt, kann sich in jedem Konto anmelden.

**3. Starten**

```bash
docker compose up -d --build
```

Der erste Start dauert einige Minuten. Danach läuft ClassQuiz auf Port 8000. Die Datenbank wird automatisch eingerichtet.

### Weitere Einstellungen

Diese Werte kommen ebenfalls in die `docker-compose.override.yml`:

| Variable | Zweck |
| --- | --- |
| `PIXABAY_API_KEY` | Bildersuche. Den kostenlosen Schlüssel zeigt Pixabay nach der Anmeldung in der [API-Dokumentation](https://pixabay.com/api/docs/) an. |
| `REGISTRATION_DISABLED` | `"True"` schaltet die offene Registrierung aus. Neue Konten legst du dann in der Kontenverwaltung an. |
| `ADMINS` | Konten, die alle anderen verwalten, zum Beispiel `'["ben"]'`. Ohne diese Angabe ist es das älteste Konto. |
| `MODS` | Konten, die gemeldete Inhalte prüfen dürfen, zum Beispiel `'["anna", "ben"]'` |
| `FREE_STORAGE_LIMIT` | Speicherplatz je Konto in Byte, voreingestellt ist rund 1 GB |
| `ANONYMIZE_RESULTS_AFTER_DAYS` | Nach so vielen Tagen ersetzt ClassQuiz die Spitznamen in Ergebnissen durch Nummern, voreingestellt sind 14. Mit `0` bleiben sie erhalten. |
| `HCAPTCHA_KEY` oder `RECAPTCHA_KEY` | Geheimer Schlüssel für das Captcha beim Beitritt |
| `STORAGE_BACKEND` | `local` für den Ordner `uploads/` oder `s3` für einen S3-Speicher |

Einige Schalter der Oberfläche werden beim Bauen festgelegt und stehen in `frontend/Dockerfile`:

- `VITE_REGISTRATION_DISABLED` blendet die Registrierung aus. Setze es zusammen mit `REGISTRATION_DISABLED`.
- `VITE_CAPTCHA_ENABLED` schaltet das Captcha ein. Dazu gehört dein eigener Websiteschlüssel in `VITE_HCAPTCHA` oder `VITE_RECAPTCHA`.
- `VITE_GOOGLE_AUTH_ENABLED` und `VITE_GITHUB_AUTH_ENABLED` zeigen die Anmeldung über diese Dienste. Die Zugangsdaten dafür sind in der `docker-compose.yml` beschrieben.

### Konten verwalten

Registriere dich nach dem ersten Start sofort selbst: Das älteste Konto verwaltet alle anderen. Unter „Einstellungen“ findest du dann „Konten verwalten“.

- **Anlegen:** Du bekommst einen Link, mit dem die Person ihr Passwort selbst festlegt. Er gilt 7 Tage und funktioniert einmal. Gib ihn nur an diese Person weiter.
- **Sperren:** Das Konto wird sofort überall abgemeldet, auch API-Schlüssel funktionieren nicht mehr. Quiz und Ergebnisse bleiben erhalten.
- **Löschen:** Das Konto verschwindet mit allen Quiz, Ergebnissen und Dateien.

Soll ein anderes Konto diese Aufgabe übernehmen oder sollen es mehrere sein, trage die Anmeldenamen unter `ADMINS` ein. Diese Konten müssen schon bestehen, sonst könnte sich jemand unter einem der Namen registrieren.

### Formeln schreiben

Formeln stehen in LaTeX-Schreibweise zwischen zwei Dollarzeichen, zum Beispiel `$\frac{1}{2}$` oder `$9{,}81\,\mathrm{\frac{m}{s^2}}$`. Im Editor gibt es dafür Vorlagen und eine Vorschau. Die Darstellung übernimmt [KaTeX](https://katex.org/) auf deinem eigenen Server.

## Aktualisieren

Sichere zuerst die Datenbank und die hochgeladenen Dateien:

```bash
docker compose exec -T db pg_dump -U postgres classquiz > sicherung.sql
tar czf uploads.tar.gz uploads
```

Hole dann den neuen Stand und baue alles neu:

```bash
git pull
docker compose up -d --build
```

Änderungen an der Datenbank werden beim Start automatisch übernommen. Lade die Seite danach im Browser mit Strg+F5 neu.

Bewahre die Sicherung außerhalb des Repositorys auf, denn sie enthält personenbezogene Daten.

## Datenschutz in der Schule

Quiz, Ergebnisse und Dateien liegen auf deinem eigenen Server. Verbindungen zu anderen Diensten entstehen durch diese Funktionen:

- **Pixabay:** Dein Server schickt den Suchbegriff. Die Vorschaubilder lädt der Browser der Lehrkraft direkt von Pixabay.
- **Kahoot!-Import:** Dein Server ruft das Quiz bei Kahoot! ab.
- **Captcha:** Die Geräte der Lernenden verbinden sich mit hCaptcha oder Google, aber nur in Spielen mit eingeschaltetem Captcha.
- **Anmeldung über Google oder GitHub:** nur, wenn du sie einrichtest.

Im Spiel reicht ein Spitzname. In gespeicherten Ergebnissen ersetzt ClassQuiz ihn nach 14 Tagen durch „Person 1“, „Person 2“ und so weiter, und das Zusatzfeld wird geleert. Das lässt sich nicht rückgängig machen. Bereits heruntergeladene Excel-Dateien ändern sich dadurch nicht.

Passe die Datenschutzerklärung unter `frontend/src/routes/docs/privacy-policy` an deine Schule an, denn sie stammt aus dem Originalprojekt.

## Entwicklung

| Ordner | Inhalt |
| --- | --- |
| `frontend/` | Oberfläche mit [SvelteKit](https://svelte.dev/docs/kit) und [Tailwind CSS](https://tailwindcss.com/) |
| `classquiz/` | Backend mit [FastAPI](https://fastapi.tiangolo.com/), [ormar](https://github.com/collerek/ormar/) und [python-socketio](https://python-socketio.readthedocs.io/) |
| `classquiz/worker/` | Hintergrundaufgaben mit [arq](https://arq-docs.helpmanual.io/) |
| `migrations/` | Änderungen an der Datenbank mit Alembic |

Dazu kommen [PostgreSQL](https://www.postgresql.org/), [Redis](https://redis.io/), [Meilisearch](https://www.meilisearch.com/) für die Suche und [Caddy](https://caddyserver.com/) als Proxy.

Wie du die Entwicklungsumgebung einrichtest, beschreibt die [Anleitung des Originalprojekts](https://classquiz.de/docs/develop). Verwende dabei die Adresse dieses Repositorys.

**Tests:** Die Backend-Tests brauchen PostgreSQL, Redis und Meilisearch sowie eine leere Datenbank. Alle nötigen Einstellungen stehen in [`.github/workflows/pytest.yml`](.github/workflows/pytest.yml).

```bash
python -m pytest classquiz/tests
```

**Oberfläche bauen:**

```bash
cd frontend
pnpm install
pnpm build
```

## Dank und Lizenz

ClassQuiz stammt von [Mawoka](https://github.com/mawoka-myblock) und vielen Mitwirkenden. Wenn dir das Programm hilft, kannst du das Originalprojekt über [Ko-fi](https://ko-fi.com/K3K3CK3ES) oder [Liberapay](https://liberapay.com/Mawoka/donate) unterstützen.

Der Quelltext steht unter der [Mozilla Public License 2.0](LICENSE). Wer eine veränderte Fassung weitergibt, muss den Quelltext der geänderten Dateien unter derselben Lizenz bereitstellen.

*Kahoot! und das K!-Logo sind Marken von Kahoot! AS. ClassQuiz steht in keiner Verbindung zu Kahoot!*
