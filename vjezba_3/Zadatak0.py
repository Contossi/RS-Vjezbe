import json
import sys
import time
from pathlib import Path

import requests

sys.stdout.reconfigure(encoding="utf-8")  # da Windows konzola ispiše č, ć, š...

BASE_URL = "http://10.111.1.161:8000"
DATOTEKA = Path(__file__).parent / "lozinka.json"


def ucitaj_podatke():
    with open(DATOTEKA, encoding="utf-8") as f:
        return json.load(f)


def spremi_podatke(podaci):
    with open(DATOTEKA, "w", encoding="utf-8") as f:
        json.dump(podaci, f, indent=2, ensure_ascii=False)


# 1) POST /auth/register -> vraća privremenu lozinku
def registracija(email):
    r = requests.post(
        f"{BASE_URL}/auth/register",
        json={"unipu_email": email},
        timeout=10,
    )
    if r.status_code == 409:
        print("Register: adresa je već registrirana, koristim spremljenu lozinku.")
        return None
    r.raise_for_status()
    lozinka = r.json()["lozinka"]
    print("Register: dobivena lozinka", lozinka)
    return lozinka


# 2) POST /auth/login -> vraća access_token (JWT)
def prijava(email, lozinka):
    r = requests.post(
        f"{BASE_URL}/auth/login",
        json={"unipu_email": email, "lozinka": lozinka},
        timeout=10,
    )
    r.raise_for_status()
    odgovor = r.json()
    print(f"Login: token dobiven, vrijedi {odgovor['expires_in']} s")
    return odgovor["access_token"]


# 3) GET /kamere (treba Bearer token)
def dohvati_kamere(token):
    r = requests.get(
        f"{BASE_URL}/kamere",
        headers={"accept": "*/*", "Authorization": f"Bearer {token}"},
        timeout=10,
    )
    r.raise_for_status()
    return r.json()




def cmd_register(podaci):
    nova_lozinka = registracija(podaci["unipu_email"])
    if nova_lozinka:
        podaci["lozinka"] = nova_lozinka
        spremi_podatke(podaci)


def cmd_login(podaci):
    podaci["access_token"] = prijava(podaci["unipu_email"], podaci["lozinka"])
    spremi_podatke(podaci)


def cmd_kamere(podaci):
    kamere = dohvati_kamere(podaci["access_token"])
    print(json.dumps(kamere, indent=2, ensure_ascii=False))


def cmd_sve(podaci):
    cmd_register(podaci)
    cmd_login(podaci)
    cmd_kamere(podaci)


def sigurno(ime, funkcija, podaci):
    """Pokrene naredbu i uhvati grešku da jedna dretva ne sruši ostale."""
    try:
        funkcija(podaci)
    except Exception as e:
        print(f"[{ime}] greška: {e}")


def cmd_loop(podaci):
    # Beskonačna petlja: u svakom krugu pokreće sve 3 naredbe paralelno.
    # Zaustavi s Ctrl+C.
    import threading

    krug = 0
    while True:
        krug += 1
        print(f"\n===== krug {krug} =====")
        dretve = [
            threading.Thread(target=sigurno, args=(ime, funkcija, podaci))
            for ime, funkcija in (
                ("register", cmd_register),
                ("login", cmd_login),
                ("kamere", cmd_kamere),
            )
        ]
        for d in dretve:
            d.start()
        for d in dretve:
            d.join()
        time.sleep(1)  # pauza između krugova; makni ako želiš bez pauze


NAREDBE = {
    "register": cmd_register,
    "login": cmd_login,
    "kamere": cmd_kamere,
    "sve": cmd_sve,
    "loop": cmd_loop,
}


if __name__ == "__main__":
    # python index.py [register|login|kamere|sve|loop]   (bez argumenta = sve)
    naredba = sys.argv[1] if len(sys.argv) > 1 else "sve"
    if naredba not in NAREDBE:
        print(f"Nepoznata naredba '{naredba}'. Koristi: {', '.join(NAREDBE)}")
        sys.exit(1)
    try:
        NAREDBE[naredba](ucitaj_podatke())
    except KeyboardInterrupt:
        print("\nPrekinuto.")

# ------------------------------------- zadatak 1 -----------------------------------------
# 1

def dohvati_kameru(token, kamera_id):
    r = requests.get(
        f"{BASE_URL}/kamere/{kamera_id}/ocitanje",
        headers={"accept": "*/*", "Authorization": f"Bearer {token}"},
        timeout=10,
    )
    r.raise_for_status()
    return r.json()