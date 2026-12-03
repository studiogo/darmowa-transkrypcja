---
name: darmowa-transkrypcja
description: Zamienia nagranie audio albo wideo na tekst, napisy SRT i słowa z czasami za darmo przez Cloudflare Workers AI (Whisper), do około 3,5 godziny nagrań dziennie. Przy pierwszym użyciu prowadzi krok po kroku przez założenie darmowego konta Cloudflare i tokena. Use when użytkownik mówi „przepisz nagranie”, „transkrypcja”, „zrób napisy do filmu”, „zamień audio na tekst”, „spisz podcast”, „transkrybuj”, „darmowa transkrypcja”.
---

# Darmowa transkrypcja (Cloudflare Workers AI)

Narzędzie: `bin/transkrybuj.py` w folderze tego skilla. Wymaga `python3` i `ffmpeg`, nic więcej.
Wyniki trafiają obok nagrania: `nazwa.txt` (czysty tekst), `nazwa.srt` (napisy), `nazwa.slowa.json`
(każde słowo z czasem początku i końca).

## Krok 0. Sprawdź, czy wszystko jest gotowe

```bash
python3 <folder skilla>/bin/transkrybuj.py --sprawdz
```

- „Dane działają” → przejdź do „Transkrypcja”.
- „Brak danych Cloudflare” → pierwsze uruchomienie, przeprowadź użytkownika przez „Pierwsza konfiguracja”.
- `python3: command not found` (albo na Windowsie Python otwiera Microsoft Store) → pomóż zainstalować
  Pythona 3 (Mac: `brew install python`, Windows: `winget install Python.Python.3.12`,
  Linux: `sudo apt install python3`), potem wróć do kroku 0.
- `ffmpeg: command not found` → pomóż zainstalować ffmpeg (Mac: `brew install ffmpeg`,
  Windows: `winget install ffmpeg`, Linux: `sudo apt install ffmpeg`), potem wróć do kroku 0.

## Pierwsza konfiguracja (jednorazowo, około 5 minut)

Prowadź użytkownika po JEDNYM kroku naraz. Po każdym kroku poczekaj, aż napisze, że zrobione,
albo opisze, co widzi na ekranie. Pisz prosto, bez żargonu. Konto jest darmowe i nie wymaga karty.

1. **Załóż konto.** Otwórz https://dash.cloudflare.com/sign-up. Wpisz e-mail i hasło (albo
   „Continue with Google”). Zaznacz kratkę „Verify you are human” i kliknij przycisk zakładania konta.
2. **Potwierdź e-mail.** W skrzynce jest mail od Cloudflare „Verify your email address”. Kliknij
   link w mailu. Bez tego Cloudflare nie pozwoli utworzyć tokena (przycisk w kroku 4 nic nie robi).
3. **Wejdź do Workers AI.** W panelu Cloudflare, w menu po lewej: **AI → Workers AI**. Kliknij przycisk
   **REST API** w prawym górnym rogu strony.
4. **Utwórz token.** Kliknij **Create a Workers AI API Token**. Okno ma już wszystko ustawione
   (uprawnienia „Workers AI” do odczytu i edycji). Kliknij **Create API Token** na dole okna.
5. **Skopiuj token od razu.** Cloudflare pokazuje go TYLKO RAZ („this will not be shown again”).
   Kliknij **Copy** obok tokena. Nie zamykaj okna, dopóki nie wkleisz tokena w kroku 7.
6. **Skopiuj Account ID.** Na tej samej stronie, w sekcji **Get Account ID**, pole „Account ID”
   (ciąg 32 znaków) i ikonka kopiowania obok.
7. **Zapisz dane.** Poproś użytkownika, żeby wkleił Account ID i token, i uruchom:
   ```bash
   python3 <folder skilla>/bin/transkrybuj.py --konfiguruj --konto <ACCOUNT_ID> --token <TOKEN>
   ```
   Skrypt robi krótką próbę w Cloudflare i dopiero wtedy zapisuje dane w
   `~/.config/darmowa-transkrypcja/.env` (plik widoczny tylko dla właściciela komputera).
   Tokena nie powtarzaj w odpowiedziach i nie zapisuj nigdzie indziej.

Kiedy coś nie wychodzi:
- „Authentication error” przy `--konfiguruj` → token albo Account ID z innego konta, albo token
  skopiowany niecały. Wróć do kroku 4 i utwórz nowy token (stary można usunąć w profilu: My Profile →
  API Tokens).
- Kliknięcie „Create API Token” nic nie robi → e-mail niepotwierdzony, wróć do kroku 2.
- Użytkownik zamknął okno z tokenem przed skopiowaniem → utwórz nowy token (krok 4).

## Transkrypcja

```bash
python3 <folder skilla>/bin/transkrybuj.py "<ścieżka do nagrania>" [--jezyk pl] [--wyjscie <folder>]
```

- Przyjmuje dowolny plik, który otworzy ffmpeg: mp3, m4a, wav, mp4, mov, webm.
- `--jezyk` domyślnie `pl`; nagranie po angielsku: `--jezyk en`; puste `--jezyk ""` = wykryj sam.
- Długie nagranie skrypt tnie na kawałki po 10 minut i skleja wynik z poprawnymi czasami.
- Na koniec pisze, ile minut przepisał i ile z darmowej dziennej puli zużył.

Po transkrypcji pokaż użytkownikowi początek tekstu i ścieżki do trzech plików.

## Limity i jakość

- Darmowa pula: 10 000 jednostek dziennie na konto, minuta nagrania kosztuje około 47, czyli około
  3,5 godziny nagrań na dobę. Pula odnawia się codziennie. Po wyczerpaniu Cloudflare odrzuca kolejne
  zapytania, a skrypt zgłasza błąd: spróbuj następnego dnia. Na planie darmowym nic nie jest naliczane
  (płaci się dopiero po przejściu na plan Workers Paid).
- Model: Whisper large-v3 turbo. Liczby zapisuje cyframi („40”, nie „czterdzieści”). Nazwy własne
  i nazwiska bywają przekręcone, więc przed publikacją sprawdź je w tekście.
