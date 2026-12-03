import asyncio
import json
import sys
import time
from pathlib import Path

import aiohttp

sys.stdout.reconfigure(encoding="utf-8")

BASE_URL = "http://10.111.1.161:8000"
LOZINKA = Path(__file__).parent / "lozinka.json"
KAMERE = Path(__file__).parent / "kamera.json"

INTERVAL = "jutro"
SCENARIJ = "normalno"
MAX_POKUSAJA = 5


def ucitaj_token():
    with open(LOZINKA, encoding="utf-8") as f:
        return json.load(f)["access_token"]


def ucitaj_kamere():
    with open(KAMERE, encoding="utf-8") as f:
        return [k["kamera_id"] for k in json.load(f)]


async def jedno_ocitanje(session: aiohttp.ClientSession, kamera_id: str) -> dict | None:
    for pokusaj in range(1, MAX_POKUSAJA + 1):
        params = {"interval": INTERVAL, "scenarij": SCENARIJ, "pokusaj": pokusaj}
        async with session.get(f"/kamere/{kamera_id}/ocitanje", params=params) as r:
            if r.status in (429, 503):
                cekaj = int(r.headers.get("Retry-After", 2))
                print(f"  [{kamera_id}] {r.status}, čekam {cekaj}s (pokušaj {pokusaj})")
                await asyncio.sleep(cekaj)
                continue
            r.raise_for_status()
            return await r.json()
    print(f"  [{kamera_id}] odustajem nakon {MAX_POKUSAJA} pokušaja")
    return None


async def sekvencijalno(session, kamere):
    rezultati = []
    for kamera_id in kamere:
        rezultati.append(await jedno_ocitanje(session, kamera_id))
    return rezultati


async def konkurentno(session, kamere, limit):
    semafor = asyncio.Semaphore(limit)

    async def ograniceno(kamera_id):
        async with semafor:
            return await jedno_ocitanje(session, kamera_id)

    return await asyncio.gather(*(ograniceno(k) for k in kamere))


async def izmjeri(naziv, coro_factory):
    t0 = time.perf_counter()
    rezultati = await coro_factory()
    trajanje = time.perf_counter() - t0

    uspjesni = [r for r in rezultati if r is not None]
    zbroj = sum(r["broj_vozila"] for r in uspjesni)
    print(f"{naziv}: {trajanje:.2f}s, {len(uspjesni)} očitanja, ukupno vozila {zbroj}")
    return trajanje, len(uspjesni)


async def otvori_sesiju(token):
    return aiohttp.ClientSession(
        base_url=BASE_URL,
        headers={"accept": "*/*", "Authorization": f"Bearer {token}"},
        timeout=aiohttp.ClientTimeout(total=30),
    )


async def cmd_seq(session, kamere):
    await izmjeri("Sekvencijalno", lambda: sekvencijalno(session, kamere))


async def cmd_k2(session, kamere):
    await izmjeri("Konkurentno (max 2)", lambda: konkurentno(session, kamere, limit=2))


async def cmd_k6(session, kamere):
    await izmjeri("Konkurentno (max 6)", lambda: konkurentno(session, kamere, limit=6))


async def cmd_sve(session, kamere):
    t_seq, n_seq = await izmjeri("Sekvencijalno", lambda: sekvencijalno(session, kamere))
    t_2, n_2 = await izmjeri("Konkurentno (max 2)", lambda: konkurentno(session, kamere, limit=2))
    t_6, n_6 = await izmjeri("Konkurentno (max 6)", lambda: konkurentno(session, kamere, limit=6))

    print("\n" + "-" * 62)
    print(f"| {'Način dohvata':<34} | {'Trajanje (s)':>12} | {'Očitanja':>8} |")
    print("-" * 62)
    print(f"| {'Sekvencijalno':<34} | {t_seq:>12.2f} | {n_seq:>8} |")
    print(f"| {'Konkurentno, najviše 2 aktivna':<34} | {t_2:>12.2f} | {n_2:>8} |")
    print(f"| {'Konkurentno, najviše 6 aktivnih':<34} | {t_6:>12.2f} | {n_6:>8} |")
    print("-" * 62)

    print(
        "\nObjašnjenje: sekvencijalni dohvat zbraja trajanja svih zahtjeva jer "
        "čeka svaki redom, dok konkurentni šalje zahtjeve usporedno pa je ukupno "
        "trajanje blizu najsporijeg zahtjeva - veći Semaphore (6 vs 2) dopušta "
        "više istovremenih zahtjeva i dodatno skraćuje vrijeme."
    )


NAREDBE = {
    "seq": cmd_seq,
    "k2": cmd_k2,
    "k6": cmd_k6,
    "sve": cmd_sve,
}


async def main(naredba):
    token = ucitaj_token()
    kamere = ucitaj_kamere()
    print(f"Kamere: {kamere}")
    print(f"Interval: {INTERVAL}, scenarij: {SCENARIJ}\n")

    async with await otvori_sesiju(token) as session:
        await NAREDBE[naredba](session, kamere)


if __name__ == "__main__":
    naredba = sys.argv[1] if len(sys.argv) > 1 else "sve"
    if naredba not in NAREDBE:
        print(f"Nepoznata naredba '{naredba}'. Koristi: {', '.join(NAREDBE)}")
        sys.exit(1)
    try:
        asyncio.run(main(naredba))
    except KeyboardInterrupt:
        print("\nPrekinuto.")
