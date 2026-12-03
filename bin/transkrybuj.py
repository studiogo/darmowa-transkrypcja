#!/usr/bin/env python3
"""Zamienia nagranie (audio albo wideo) na tekst, napisy SRT i słowa z czasami za darmo przez Cloudflare Workers AI (Whisper large-v3 turbo).

Użycie:
  transkrybuj.py nagranie.mp4                     # obok pliku: nagranie.txt, nagranie.srt, nagranie.slowa.json
  transkrybuj.py nagranie.mp3 --jezyk pl --wyjscie folder/
  transkrybuj.py nagranie.mp3 --env ~/sciezka/.env

Dane dostępu (konto Cloudflare, darmowe 10 000 jednostek na dobę, około 3,5 h nagrań):
  CF_ACCOUNT_ID i CF_TOKEN ze zmiennych środowiska albo z pliku .env
  (domyślnie ~/.config/darmowa-transkrypcja/.env). Token: panel Cloudflare → Workers AI → REST API
  → Create a Workers AI API Token.
Wymaga: python3 (bez dodatkowych bibliotek) i ffmpeg.
"""
import argparse, base64, json, os, subprocess, sys, tempfile, time, urllib.error, urllib.request

MODEL = '@cf/openai/whisper-large-v3-turbo'
DOMYSLNY_ENV = os.path.expanduser('~/.config/darmowa-transkrypcja/.env')


def dane_dostepu(plik_env):
    """Konto i token: najpierw zmienne środowiska, potem plik .env."""
    konto, token = os.environ.get('CF_ACCOUNT_ID'), os.environ.get('CF_TOKEN')
    if (not konto or not token) and plik_env and os.path.exists(plik_env):
        for linia in open(plik_env, encoding='utf-8'):
            k, _, v = linia.strip().partition('=')
            if k == 'CF_ACCOUNT_ID' and not konto:
                konto = v.strip().strip('"\'')
            if k in ('CF_TOKEN', 'CF_API_TOKEN') and not token:
                token = v.strip().strip('"\'')
    if not konto or not token:
        sys.exit(f'Brak danych Cloudflare (plik {plik_env}). Najpierw: transkrybuj.py --konfiguruj')
    return konto, token


def sprawdz(konto, token):
    """Krótka próba: 1 s ciszy do Whispera. Zwraca (True, '') albo (False, opis błędu)."""
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, 'cisza.mp3')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=16000:cl=mono',
                        '-t', '1', p], check=True)
        cialo = json.dumps({'audio': base64.b64encode(open(p, 'rb').read()).decode()}).encode()
    req = urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{konto}/ai/run/{MODEL}',
                                 data=cialo, headers={'Authorization': 'Bearer ' + token,
                                                      'Content-Type': 'application/json'})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=60))
        return (True, '') if d.get('success') else (False, str(d.get('errors')))
    except urllib.error.HTTPError as e:
        return False, f'HTTP {e.code}: {e.read()[:200]!r}'
    except Exception as e:
        return False, str(e)


def konfiguruj(plik_env, konto='', token=''):
    """Pyta o Account ID i token, sprawdza je próbą i zapisuje do pliku .env (tylko dla właściciela)."""
    import getpass
    print('Account ID: panel Cloudflare → Workers AI → REST API → pole „Account ID”.')
    konto = konto or input('Wklej Account ID: ').strip()
    print('Token: na tej samej stronie „Create a Workers AI API Token” → „Create API Token” → skopiuj.')
    token = token or getpass.getpass('Wklej token (nie będzie widoczny): ').strip()
    ok, blad = sprawdz(konto, token)
    if not ok:
        sys.exit(f'Cloudflare nie przyjął tych danych: {blad}\nSprawdź, czy Account ID i token są z tego samego konta.')
    os.makedirs(os.path.dirname(plik_env), exist_ok=True)
    with open(plik_env, 'w', encoding='utf-8') as f:
        f.write(f'CF_ACCOUNT_ID={konto}\nCF_TOKEN={token}\n')
    os.chmod(plik_env, 0o600)
    print(f'Gotowe: dane zapisane w {plik_env}, próba z Cloudflare przeszła.')


def dlugosc(plik):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', plik],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def kawalki(plik, dl, co_ile, katalog):
    """Tnie nagranie na kawałki MP3 16 kHz mono; każdy kodowany osobno (dobra długość w nagłówku)."""
    wynik, start, n = [], 0.0, 0
    while start < dl:
        cel = os.path.join(katalog, f'k{n:03d}.mp3')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(start), '-t', str(co_ile), '-i', plik,
                        '-vn', '-ac', '1', '-ar', '16000', '-b:a', '48k', cel], check=True)
        wynik.append((start, cel))
        start += co_ile
        n += 1
    return wynik


def zapytaj(konto, token, plik, jezyk, prob=4):
    """Jedno wywołanie Whispera w Cloudflare; ponawia przy błędzie sieci i przeciążeniu."""
    cialo = {'audio': base64.b64encode(open(plik, 'rb').read()).decode(), 'vad_filter': True,
             'condition_on_previous_text': False}
    if jezyk:
        cialo['language'] = jezyk
    url = f'https://api.cloudflare.com/client/v4/accounts/{konto}/ai/run/{MODEL}'
    for proba in range(prob):
        req = urllib.request.Request(url, data=json.dumps(cialo).encode(),
                                     headers={'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'})
        try:
            d = json.load(urllib.request.urlopen(req, timeout=300))
            if d.get('success'):
                return d['result']
            blad = d.get('errors')
        except urllib.error.HTTPError as e:
            blad = f'HTTP {e.code}: {e.read()[:300]!r}'
            if e.code in (401, 403):
                sys.exit(f'Cloudflare odrzucił token: {blad}')
            if e.code == 429 and 'daily' in str(blad).lower():
                sys.exit('Wyczerpana darmowa pula na dziś (10 000 jednostek). Spróbuj jutro.')
        except Exception as e:
            blad = str(e)
        czekaj = 10 * (proba + 1)
        print(f'  błąd ({blad}), ponawiam za {czekaj} s', file=sys.stderr)
        time.sleep(czekaj)
    sys.exit(f'Nie udało się przepisać {plik}.')


def czas_srt(s):
    ms = int(round(s * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def main():
    for strumien in (sys.stdout, sys.stderr):  # Windows: polskie znaki w przekierowanym wyjściu
        strumien.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description='Darmowa transkrypcja przez Cloudflare Workers AI')
    ap.add_argument('plik', nargs='?')
    ap.add_argument('--konfiguruj', action='store_true', help='zapisz Account ID i token (pyta, sprawdza próbą)')
    ap.add_argument('--konto', default='', help='Account ID przy --konfiguruj (bez pytania)')
    ap.add_argument('--token', default='', help='token przy --konfiguruj (bez pytania)')
    ap.add_argument('--sprawdz', action='store_true', help='sprawdź, czy zapisane dane działają')
    ap.add_argument('--jezyk', default='pl', help='kod języka nagrania, np. pl, en; puste = wykryj')
    ap.add_argument('--wyjscie', default='', help='folder na wyniki (domyślnie obok nagrania)')
    ap.add_argument('--env', default=DOMYSLNY_ENV, help='plik z CF_ACCOUNT_ID i CF_TOKEN')
    ap.add_argument('--kawalek', type=int, default=600, help='długość kawałka w sekundach (domyślnie 600)')
    a = ap.parse_args()

    if a.konfiguruj:
        return konfiguruj(a.env, a.konto, a.token)
    konto, token = dane_dostepu(a.env)
    if a.sprawdz:
        ok, blad = sprawdz(konto, token)
        if not ok:
            sys.exit(f'Nie działa: {blad}')
        print('Dane działają, Cloudflare odpowiada.')
        return
    if not a.plik:
        ap.error('podaj plik nagrania albo --konfiguruj / --sprawdz')
    dl = dlugosc(a.plik)
    baza = os.path.splitext(os.path.basename(a.plik))[0]
    folder = a.wyjscie or os.path.dirname(os.path.abspath(a.plik))
    os.makedirs(folder, exist_ok=True)
    segmenty, slowa = [], []
    with tempfile.TemporaryDirectory() as tmp:
        lista = kawalki(a.plik, dl, a.kawalek, tmp)
        for i, (przes, k) in enumerate(lista, 1):
            print(f'kawałek {i}/{len(lista)} od {przes:.0f} s', file=sys.stderr)
            r = zapytaj(konto, token, k, a.jezyk or None)
            for s in r.get('segments') or []:
                segmenty.append({'start': s['start'] + przes, 'end': s['end'] + przes, 'text': s['text'].strip()})
                for w in s.get('words') or []:
                    slowa.append({'word': w['word'].strip(), 'start': round(w['start'] + przes, 3),
                                  'end': round(w['end'] + przes, 3)})
    tekst = ' '.join(s['text'] for s in segmenty).strip()
    open(os.path.join(folder, baza + '.txt'), 'w', encoding='utf-8').write(tekst + '\n')
    with open(os.path.join(folder, baza + '.srt'), 'w', encoding='utf-8') as f:
        for n, s in enumerate(segmenty, 1):
            f.write(f"{n}\n{czas_srt(s['start'])} --> {czas_srt(s['end'])}\n{s['text']}\n\n")
    json.dump({'segments': segmenty, 'words': slowa}, open(os.path.join(folder, baza + '.slowa.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    minuty = dl / 60
    print(f'gotowe: {folder}/{baza}.txt|.srt|.slowa.json — {minuty:.1f} min nagrania, '
          f'{len(slowa)} słów, zużyte około {minuty * 46.63:.0f} z 10 000 darmowych jednostek dziennie')


if __name__ == '__main__':
    main()
