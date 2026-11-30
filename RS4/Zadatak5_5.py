import asyncio

trajanja = [0.8, 0.6, 0.1]


async def dohvati_brzinu(pokusaj):
    await asyncio.sleep(trajanja[pokusaj - 1])
    return 54


async def dohvati_s_ponavljanjem():
    odgoda = 0.5
    for pokusaj in range(1, 4):
        try:
            brzina = await asyncio.wait_for(dohvati_brzinu(pokusaj), timeout=0.3)
            print(f"Pokusaj {pokusaj}: uspjeh, {brzina} km/h")
            return brzina
        except asyncio.TimeoutError:
            print(f"Pokusaj {pokusaj}: istek vremena")
            if pokusaj < 3:
                await asyncio.sleep(odgoda)
                odgoda *= 2
    print("Neuspjeh nakon 3 pokusaja")
    return None


async def main():
    global trajanja

    print("Slucaj 1:")
    trajanja = [0.8, 0.6, 0.1]
    await dohvati_s_ponavljanjem()

    print("\nSlucaj 2:")
    trajanja = [0.8, 0.6, 0.8]
    await dohvati_s_ponavljanjem()


asyncio.run(main())
