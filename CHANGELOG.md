# Historia zmian

## 1.0.1 (2026-12-03)

- Windows: polskie znaki nie wywracają już skryptu, gdy agent przechwytuje jego wyjście,
  a pliki `.txt`, `.srt` i `.slowa.json` zapisują się zawsze w UTF-8

## 1.0.0 (2026-12-03)

- Pierwsze wydanie: transkrypcja nagrań audio i wideo przez Cloudflare Workers AI
  (Whisper large-v3 turbo) na darmowym koncie
- Wynik: tekst (`.txt`), napisy (`.srt`) i słowa z czasami (`.slowa.json`)
- Długie nagrania cięte na kawałki po 10 minut, czasy sklejane bez przesunięć
- `--konfiguruj` zapisuje Account ID i token dopiero po udanej próbie w Cloudflare,
  `--sprawdz` sprawdza zapisane dane
- `SKILL.md` prowadzi użytkownika krok po kroku przez założenie konta Cloudflare
