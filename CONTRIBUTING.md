# Współpraca

## Zanim wyślesz zmianę

Uruchom testy. Nie potrzebują konta Cloudflare ani internetu:

```bash
python3 -m pytest test/ -q
```

Zmianę, która dotyka wywołania Cloudflare, sprawdź na prawdziwym, krótkim nagraniu
własnym kontem i w opisie zmiany podaj: długość nagrania, czas transkrypcji
i zużycie z darmowej puli (skrypt wypisuje je na końcu).

## Czego nie wysyłać

Tokenów, Account ID ani plików `.env` — ani w kodzie, ani w zgłoszeniu.
Nagrań z cudzym głosem bez zgody tej osoby.

## Zasada skryptu

`bin/transkrybuj.py` korzysta wyłącznie z biblioteki standardowej Pythona i ffmpeg.
Zmiana, która dokłada zależność do zainstalowania, wymaga mocnego powodu,
bo użytkownicy skilla nie są programistami.
