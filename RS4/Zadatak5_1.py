import asyncio
import time


async def posalji_zahtjev(kamera_id, trajanje):
    print(f"Slanje zahtjeva -> kamera {kamera_id}")
    await asyncio.sleep(trajanje)
    print(f"Primljen odgovor <- kamera {kamera_id}")
    return kamera_id


async def main():
    print("Sekvencijalno:")
    pocetak = time.perf_counter()
    r1 = await posalji_zahtjev(1, 3)
    r2 = await posalji_zahtjev(2, 1)
    r3 = await posalji_zahtjev(3, 2)
    trajanje_sekv = time.perf_counter() - pocetak
    print(f"Rezultati: {[r1, r2, r3]}")
    print(f"Vrijeme: {trajanje_sekv:.2f} s\n")

    print("Konkurentno:")
    pocetak = time.perf_counter()
    rezultati = await asyncio.gather(
        posalji_zahtjev(1, 3),
        posalji_zahtjev(2, 1),
        posalji_zahtjev(3, 2),
    )
    trajanje_konk = time.perf_counter() - pocetak
    print(f"Rezultati: {rezultati}")
    print(f"Vrijeme: {trajanje_konk:.2f} s")


if __name__ == "__main__":
    asyncio.run(main())


#  Odgovori se ispisuju redom kako kamere završavaju (u našem slučaju 2, 3, 1), 
#  gather vraća listu redom kako su korutine pozvane (1, 2, 3).