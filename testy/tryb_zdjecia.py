"""Test trybu zdjęcia: strona odczytuje kody ze zdjęć prawdziwych opakowań z testy/zdjecia/.

Użycie: python3 testy/tryb_zdjecia.py
Oczekiwane (silnik wasm): Lay's 5900259143914, Tarallucci z etykiety 2230112968693, Ketone-IQ 0850632006686,
książka 9788366671898, Tarallucci z kodu producenta 8076809572828. Silnik js nie czyta wytartej etykiety.
Zmienne środowiska jak w skaner_na_zywo.py.
"""
import asyncio, os
from playwright.async_api import async_playwright

ADRES = os.environ.get('ADRES', 'http://localhost:8765/index.html')
ZDJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zdjecia')

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--no-sandbox'])
        pg = await (await b.new_context(viewport={'width': 400, 'height': 860})).new_page()
        await pg.goto(ADRES); await pg.wait_for_timeout(4000)
        await pg.evaluate("document.getElementById('photo').style.display='block'")
        await pg.click('summary')
        for e in ['wasm', 'js']:
            await pg.select_option('#eng', e)
            for i in range(5):
                await pg.set_input_files('#shot', os.path.join(ZDJ, f'real{i}.jpg')); await pg.wait_for_timeout(1500)
                print(e, f'real{i}.jpg', '|', await pg.inner_text('#lText'))
        await pg.evaluate('localStorage.clear()'); await b.close()

asyncio.run(main())
