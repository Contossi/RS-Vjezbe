import asyncio
import aiohttp

SIMULACIJA = True


class GreskaPosluzitelja(Exception):
    pass


class TrajniNeuspjeh(Exception):
    pass


async def dohvati_cinjenicu(klijent, broj_zahtjeva):
    async with klijent.get("https://catfact.ninja/fact") as odgovor:
        if odgovor.status == 200:
            podaci = await odgovor.json()
            return podaci["fact"]
        if odgovor.status == 503:
            raise GreskaPosluzitelja
        raise TrajniNeuspjeh


async def dohvati_simulacija(broj_zahtjeva, pokusaj):
    if broj_zahtjeva == 2 and pokusaj == 1:
        await asyncio.sleep(3)
    if broj_zahtjeva == 5:
        await asyncio.sleep(0.1)
        raise GreskaPosluzitelja
    await asyncio.sleep(0.1)
    return f"Cinjenica broj {broj_zahtjeva}"


async def dohvati_s_ponavljanjem(klijent, broj_zahtjeva, semafor):
    odgode = [0.5, 1]
    razlog = ""
    for pokusaj in range(1, 4):
        try:
            async with semafor:
                if SIMULACIJA:
                    cinjenica = await asyncio.wait_for(dohvati_simulacija(broj_zahtjeva, pokusaj), timeout=2)
                else:
                    cinjenica = await asyncio.wait_for(dohvati_cinjenicu(klijent, broj_zahtjeva), timeout=2)
        except (asyncio.TimeoutError, GreskaPosluzitelja) as e:
            razlog = "istek vremena" if isinstance(e, asyncio.TimeoutError) else "503"
            if pokusaj < 3:
                await asyncio.sleep(odgode[pokusaj - 1])
        except TrajniNeuspjeh:
            print(f"Zahtjev {broj_zahtjeva}: {pokusaj} pokusaja -> neuspjeh (HTTP greska)")
            return False, pokusaj
        else:
            print(f"Zahtjev {broj_zahtjeva}: {pokusaj} pokusaja -> {cinjenica}")
            return True, pokusaj

    print(f"Zahtjev {broj_zahtjeva}: 3 pokusaja -> neuspjeh ({razlog})")
    return False, 3


async def main():
    async with aiohttp.ClientSession() as klijent:
        semafor = asyncio.Semaphore(3)
        rezultati = await asyncio.gather(
            *(dohvati_s_ponavljanjem(klijent, i, semafor) for i in range(1, 9))
        )

    dohvaceno = sum(1 for uspjeh, _ in rezultati if uspjeh)
    neuspjeli = sum(1 for uspjeh, _ in rezultati if not uspjeh)
    ukupno_pokusaja = sum(pokusaji for _, pokusaji in rezultati)

    print(f"\nDohvaceno cinjenica: {dohvaceno}")
    print(f"Neuspjesnih zahtjeva: {neuspjeli}")
    print(f"Ukupno pokusaja: {ukupno_pokusaja}")


asyncio.run(main())

# Provjera (simulacija) daje 7 dohvacenih cinjenica, 1 neuspjesan zahtjev i 11 pokusaja.
# 6 zahtjeva uspije odmah, zahtjev 2 prvi put istekne pa uspije iz drugog, zahtjev 5 tri puta vrati 503 
# Mjesto na semaforu se oslobodi prije cekanja (sleep je izvan async with) pa drugi zahtjev moze krenuti za to vrijeme.
