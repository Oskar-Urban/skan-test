"""Sprawdza samą klasyfikację klatki (funkcja classify na stronie) na przygotowanych układach kodów.

Ramka ma 268×188 px; na całym ekranie zaczyna się w punkcie (33, 223). Wynik: numer przyjętego kodu,
MULTI (blokada: dwa kody), OUT (kod nie w całości w ramce) albo None (brak głosu w tej klatce).
Użycie: python3 testy/klasyfikacja.py
"""
import asyncio, os
from playwright.async_api import async_playwright

ADRES = os.environ.get('ADRES', 'http://localhost:8765/index.html')
JS = r"""()=>{
 const g={crop:{width:268,height:188},fr:{x:33,y:223,w:267,h:187}};
 const R=(text,format,x0,y0,x1,y1)=>({text,format,pts:[{x:x0,y:y0},{x:x1,y:y0},{x:x1,y:y1},{x:x0,y:y1}]});
 const F=(text,format,x0,y0,x1,y1)=>R(text,format,x0+33,y0+223,x1+33,y1+223); // współrzędne ramki → cały ekran
 const K='5901234123457',M='0987233123457',O='5900690100019',Q='https://rog.pl/K7M2QX9A';
 return [
  ['ramka K + ekran: przekłamanie M w tym samym miejscu',classify([R(K,'EAN13',40,80,220,110)],[F(M,'EAN13',42,82,218,108)],g),K],
  ['ramka K + ekran: K i inny produkt poza ramką',classify([R(K,'EAN13',40,80,220,110)],[F(K,'EAN13',40,80,220,110),R(O,'EAN13',30,600,240,630)],g),'MULTI'],
  ['tylko ekran: K w ramce',classify([],[F(K,'EAN13',40,80,220,110)],g),K],
  ['tylko ekran: przekłamanie M w ramce',classify([],[F(M,'EAN13',40,80,220,110)],g),null],
  ['ramka K przy krawędzi + ekran K w ramce',classify([R(K,'EAN13',2,80,220,110)],[F(K,'EAN13',2,80,220,110)],g),K],
  ['ramka K przy krawędzi + ekran: K wystaje z ramki',classify([R(K,'EAN13',2,80,220,110)],[F(K,'EAN13',-60,80,220,110)],g),'OUT'],
  ['ramka: przecięty kod odczytany jako M + ekran: K wystaje',classify([R(M,'EAN13',2,80,150,110)],[F(K,'EAN13',-60,80,200,110)],g),'OUT'],
  ['QR przy krawędzi ramki',classify([R(Q,'QRCode',70,70,190,187)],[],g),Q],
  ['K i QR w ramce',classify([R(K,'EAN13',40,120,220,150),R(Q,'QRCode',90,10,150,70)],[],g),K],
  ['ramka: K i przekłamanie M z innych linii tego samego kodu',classify([R(K,'EAN13',40,60,220,80),R(M,'EAN13',44,100,218,120)],[],g),K],
  ['ekran: K i drugi produkt tej samej wielkości obok (arkusz)',classify([R(K,'EAN13',40,80,220,110)],[F(K,'EAN13',40,80,220,110),F(O,'EAN13',40,330,220,360)],g),'MULTI'],
  ['tylko ekran: dwa przekłamania tego samego kodu w ramce',classify([],[F(M,'EAN13',40,80,220,100),F('7907234123457','EAN13',40,105,220,125)],g),null],
  ['dwa różne produkty w ramce',classify([R(K,'EAN13',40,20,220,50),R(O,'EAN13',40,120,220,150)],[],g),'MULTI'],
 ];
}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        pg = await b.new_page()
        await pg.goto(ADRES); await pg.wait_for_timeout(800)
        zle = 0
        for opis, wynik, oczek in await pg.evaluate(JS):
            ok = wynik == oczek; zle += not ok
            print(f"{'OK ' if ok else 'ŹLE'} {opis}: {wynik}" + ('' if ok else f' (oczekiwane {oczek})'))
        print('wszystko zgodne' if not zle else f'niezgodnych: {zle}')
        await b.close()

asyncio.run(main())
