import asyncio


async def dohvati(kamera_id, trajanje, brzina):
    await asyncio.sleep(trajanje)
    if brzina is None:
        raise ConnectionError
    return brzina


async def ocitaj(kamera_id, trajanje, brzina):
    try:
        b = await asyncio.wait_for(dohvati(kamera_id, trajanje, brzina), timeout=1)
        print(f"Kamera {kamera_id}: {b} km/h")
        return b
    except asyncio.TimeoutError:
        print(f"Kamera {kamera_id}: neuspjeh (istek vremena)")
        return None
    except ConnectionError:
        print(f"Kamera {kamera_id}: neuspjeh (greska veze)")
        return None


async def main():
    rezultati = await asyncio.gather(
        ocitaj(1, 0.2, 48),
        ocitaj(2, 2, 65),
        ocitaj(3, 0.1, None),
        ocitaj(4, 0.4, 52),
    )

    uspjesne = [b for b in rezultati if b is not None]
    if uspjesne:
        prosjek = sum(uspjesne) / len(uspjesne)
        print(f"\nProsjecna brzina: {prosjek} km/h")
    else:
        print("\nNema uspjesnih ocitanja.")


asyncio.run(main())
