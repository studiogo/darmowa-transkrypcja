# Darmowa transkrypcja

[![testy](https://github.com/studiogo/darmowa-transkrypcja/actions/workflows/testy.yml/badge.svg)](https://github.com/studiogo/darmowa-transkrypcja/actions/workflows/testy.yml)
[![Licencja: MIT](https://img.shields.io/badge/licencja-MIT-b4f03c.svg)](LICENSE)

Skill dla agenta AI, który za darmo zamienia nagranie audio albo wideo na tekst, napisy SRT
i słowa z czasami. Liczy na Cloudflare Workers AI (model Whisper large-v3 turbo): około
3,5 godziny nagrań dziennie na jedno darmowe konto, bez karty płatniczej.

## Instalacja

Najprościej: daj agentowi (np. Claude Code) adres tego repozytorium albo paczkę ZIP
z [Releases](https://github.com/studiogo/darmowa-transkrypcja/releases) i napisz:

> Zainstaluj skill z tej paczki. Najpierw sprawdź pliki i powiedz mi, co robią.

Ręcznie w Claude Code (Mac i Linux):

```bash
git clone https://github.com/studiogo/darmowa-transkrypcja ~/.claude/skills/darmowa-transkrypcja
```

Na Windowsie folder ląduje w `C:\Users\<Ty>\.claude\skills\darmowa-transkrypcja`.
Nowa rozmowa z Claude Code zobaczy skill sama. Skill sprawdziliśmy w Claude Code;
w innych agentach, które czytają pliki `SKILL.md`, nie był sprawdzany.

Skrypt potrzebuje dwóch darmowych programów: Pythona 3 i ffmpeg.

| System | Python | ffmpeg |
|---|---|---|
| Mac | `brew install python` | `brew install ffmpeg` |
| Windows | `winget install Python.Python.3.12` | `winget install ffmpeg` |
| Linux | `sudo apt install python3` | `sudo apt install ffmpeg` |

## Pierwsze uruchomienie: konto Cloudflare (około 5 minut)

Napisz agentowi „przepisz nagranie <plik>”. Agent zobaczy, że nie masz jeszcze konta,
i przeprowadzi Cię krok po kroku:

1. Konto na https://dash.cloudflare.com/sign-up (e-mail i hasło albo konto Google).
2. Potwierdzenie adresu linkiem z maila od Cloudflare.
3. W panelu: **AI → Workers AI** → przycisk **REST API** w prawym górnym rogu.
4. **Create a Workers AI API Token** → **Create API Token**.
5. Skopiowanie tokena od razu (Cloudflare pokazuje go tylko raz).
6. Skopiowanie **Account ID** z tej samej strony.
7. Agent zapisuje oba w `~/.config/darmowa-transkrypcja/.env`, ale dopiero gdy próba w Cloudflare przejdzie.

Ręcznie: `python3 bin/transkrybuj.py --konfiguruj` (zapyta o oba), potem `python3 bin/transkrybuj.py --sprawdz`.

## Użycie

Do agenta: „Przepisz nagranie spotkanie.mp4” albo „Zrób napisy do film.mov”.

Ręcznie:

```bash
python3 bin/transkrybuj.py nagranie.mp3                 # wynik obok pliku
python3 bin/transkrybuj.py film.mp4 --jezyk en          # nagranie po angielsku
python3 bin/transkrybuj.py wywiad.m4a --wyjscie wyniki/
```

Wynik: `nagranie.txt`, `nagranie.srt`, `nagranie.slowa.json`. Przyjmuje każdy plik,
który otworzy ffmpeg (mp3, m4a, wav, mp4, mov, webm). Długie nagranie tnie na kawałki
po 10 minut i skleja wynik z poprawnymi czasami.

## Co jest w repozytorium

| Plik | Do czego |
|---|---|
| `SKILL.md` | Instrukcja dla agenta: kiedy użyć skilla i jak poprowadzić użytkownika przez konto Cloudflare |
| `bin/transkrybuj.py` | Skrypt transkrypcji: tylko biblioteka standardowa Pythona i ffmpeg |
| `test/` | Testy bez sieci i bez konta (`python3 -m pytest test/ -q`) |

## Limity i jakość

- 10 000 darmowych jednostek dziennie; minuta nagrania to około 47 jednostek, czyli około
  3,5 godziny. Pula odnawia się codziennie. Na planie darmowym nic nie jest naliczane.
- Próba: 8 minut podcastu po polsku przepisane w 49 sekund.
- Liczby wychodzą cyframi (40, nie czterdzieści). Nazwiska i nazwy własne bywają
  przekręcone: sprawdź je przed publikacją.
- Token daje dostęp tylko do Workers AI. Szczegóły w [SECURITY.md](SECURITY.md).

## Licencja

[MIT](LICENSE). Autor: Łukasz Hodorowicz, [lukaszhodorowicz.pl](https://lukaszhodorowicz.pl).
