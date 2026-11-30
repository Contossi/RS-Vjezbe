import asyncio
import time

aktivni = 0
maks = 0


async def obradi_zahtjev(broj_zahtjeva, semafor):
    global aktivni, maks
    async with semafor:
        aktivni += 1
        maks = max(maks, aktivni)
        print(f"Zahtjev {broj_zahtjeva} u obradi (aktivnih: {aktivni})")
        await asyncio.sleep(1)
        aktivni -= 1


async def main():
    global aktivni, maks
    for ogranicenje in (3, 4):
        aktivni = 0
        maks = 0
        semafor = asyncio.Semaphore(ogranicenje)
        pocetak = time.perf_counter()
        await asyncio.gather(*(obradi_zahtjev(i, semafor) for i in range(1, 9)))
        trajanje = time.perf_counter() - pocetak
        print(f"\nOgranicenje {ogranicenje}: max aktivnih {maks}, trajanje {trajanje:.2f} s\n")


asyncio.run(main())
