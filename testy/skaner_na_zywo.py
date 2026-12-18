"""Test skanera na żywo: Chrome z udawaną kamerą odtwarza nagranie .y4m, a skrypt czyta raport strony.

Użycie:
  python3 testy/skaner_na_zywo.py NAGRANIE SILNIK SEKUNDY SZEROKOŚĆ [STREFA]
  np. python3 testy/skaner_na_zywo.py testy/nagrania/seq.y4m wasm 12.5 400

SILNIK: wasm, js albo native. SZEROKOŚĆ: szerokość okna w px (wysokość 860).
STREFA: screen (drugi kod blokuje na całym ekranie, domyślnie) albo frame (tylko w ramce).
Zmienne środowiska: ADRES (domyślnie http://localhost:8765/index.html), CHROME (ścieżka do Chrome;
domyślnie Chromium z Playwright).
"""
import asyncio, os, sys
from playwright.async_api import async_playwright

vid, eng, secs, vw = os.path.abspath(sys.argv[1]), sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
zone = sys.argv[5] if len(sys.argv) > 5 else 'screen'
ADRES = os.environ.get('ADRES', 'http://localhost:8765/index.html')
POLA = ('Wersja', 'Skaner', 'Rozpoznanie', 'Odrzucone', 'Kody widoczne', 'Nieznane', 'Klatka')

async def main():
    async with async_playwright() as p:
        args = ['--no-sandbox', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
                f'--use-file-for-fake-video-capture={vid}']
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=args)
        ctx = await b.new_context(viewport={'width': vw, 'height': 860}, permissions=['clipboard-read', 'clipboard-write'])
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append('BŁĄD STRONY ' + str(e)))
        await pg.goto(ADRES); await pg.wait_for_timeout(5000)
        await pg.click('summary')
        await pg.select_option('#eng', eng); await pg.select_option('#res', '1280'); await pg.select_option('#zone', zone)
        await pg.click('#open')
        hints, t = set(), 0
        while t < secs * 1000:
            await pg.wait_for_timeout(250); t += 250
            hints.add(await pg.inner_text('#hint'))
        await pg.click('#close'); await pg.wait_for_timeout(300)
        await pg.click('#copy'); rep = await pg.evaluate('navigator.clipboard.readText()')
        print(f'== {os.path.basename(vid)} {eng} {vw}px')
        print('podpowiedzi:', ', '.join(sorted(hints)))
        print('\n'.join(l for l in rep.splitlines() if l.startswith(POLA) or l[:3].strip().rstrip('.').isdigit()))
        await pg.evaluate('localStorage.clear()')
        print('\n'.join(errs) or 'bez błędów strony')
        await b.close()

asyncio.run(main())
