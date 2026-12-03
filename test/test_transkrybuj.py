"""Testy bez sieci i bez konta Cloudflare: format czasu SRT, odczyt danych dostępu, komunikat przy ich braku."""
import importlib.util, os, pathlib, subprocess, sys

SKRYPT = pathlib.Path(__file__).resolve().parent.parent / 'bin' / 'transkrybuj.py'
spec = importlib.util.spec_from_file_location('transkrybuj', SKRYPT)
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)


def test_czas_srt():
    assert t.czas_srt(0) == '00:00:00,000'
    assert t.czas_srt(6.58) == '00:00:06,580'
    assert t.czas_srt(3725.5) == '01:02:05,500'


def test_dane_z_pliku(tmp_path, monkeypatch):
    monkeypatch.delenv('CF_ACCOUNT_ID', raising=False)
    monkeypatch.delenv('CF_TOKEN', raising=False)
    env = tmp_path / '.env'
    env.write_text('CF_ACCOUNT_ID=abc123\nCF_TOKEN="tok-xyz"\n')
    assert t.dane_dostepu(str(env)) == ('abc123', 'tok-xyz')


def test_zmienne_wygrywaja_z_plikiem(tmp_path, monkeypatch):
    monkeypatch.setenv('CF_ACCOUNT_ID', 'z-env')
    monkeypatch.setenv('CF_TOKEN', 't-env')
    env = tmp_path / '.env'
    env.write_text('CF_ACCOUNT_ID=z-pliku\nCF_TOKEN=t-pliku\n')
    assert t.dane_dostepu(str(env)) == ('z-env', 't-env')


def test_brak_danych_podpowiada_konfiguracje(tmp_path):
    srodowisko = {k: v for k, v in os.environ.items() if k not in ('CF_ACCOUNT_ID', 'CF_TOKEN')}
    r = subprocess.run([sys.executable, str(SKRYPT), '--sprawdz', '--env', str(tmp_path / 'brak.env')],
                       capture_output=True, text=True, env=srodowisko)
    assert r.returncode == 1
    assert '--konfiguruj' in r.stderr


def test_pomoc():
    r = subprocess.run([sys.executable, str(SKRYPT), '--help'], capture_output=True, text=True)
    assert r.returncode == 0 and '--konfiguruj' in r.stdout
