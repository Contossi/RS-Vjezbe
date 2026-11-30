import asyncio
import aiohttp


async def dohvati_cinjenicu(klijent, broj_zahtjeva):
    async with klijent.get("https://catfact.ninja/fact") as odgovor:
        if odgovor.status == 200:
            podaci = await odgovor.json()
            print(f"Primljen odgovor na zahtjev {broj_zahtjeva}")
            return broj_zahtjeva, podaci["fact"], podaci["length"]


async def main():
    async with aiohttp.ClientSession() as klijent:
        rezultati = await asyncio.gather(
            *(dohvati_cinjenicu(klijent, i) for i in range(1, 6))
        )

    broj, tekst, duljina = max(rezultati, key=lambda r: r[2])
    print(f"\nNajdulja cinjenica (zahtjev {broj}, duljina {duljina}):")
    print(tekst)


asyncio.run(main())
