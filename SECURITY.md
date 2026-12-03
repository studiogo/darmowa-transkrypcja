# Bezpieczeństwo

## Gdzie trafia nagranie

Skrypt wysyła nagranie (w kawałkach MP3) do Cloudflare Workers AI na Twoim koncie
i odbiera tekst. Nagranie nie trafia nigdzie indziej. Zasady przetwarzania danych
przez Cloudflare opisuje polityka prywatności Cloudflare; nagrań z danymi
wrażliwymi nie przepisuj tą drogą bez sprawdzenia, czy możesz je tam wysłać.

## Token

Token z szablonu „Workers AI” daje dostęp wyłącznie do Workers AI na Twoim koncie.
Skrypt zapisuje go w `~/.config/darmowa-transkrypcja/.env` z prawami 600
(tylko właściciel konta na komputerze). Nie wklejaj tokena publicznie. Po wycieku
usuń go w panelu Cloudflare (My Profile → API Tokens) i utwórz nowy.

## Zgłaszanie problemów

Lukę bezpieczeństwa zgłoś prywatnie przez zakładkę Security w tym repozytorium.
Zwykły błąd — przez Issues, bez tokena i bez Account ID w treści.
