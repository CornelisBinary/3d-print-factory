# Projectblad: pettenklip

## Doel en gebruik

- Onderdeel: ??n vlakke klip aan een kledingstang, met vijf klemmen naast elkaar. De voorrand van elke klep gaat van onderen in een klem.
- Belasting: vijf petten van ongeveer 100 g.
- Maakmethode: PLA, plat geprint zonder steun op de Centauri Carbon 2 met nozzle 0,4 mm.
- Niet in scope: tekst, versiering, andere kleuren.

## Eisen en aannames

| Onderwerp | Afspraak of waarde | Soort |
| --- | --- | --- |
| Stang | tot 30 mm rond, haak open aan de zijkant, minstens 10 mm optillen voor hij eraf kan | eis, 10 mm is aanname |
| Klemmen | vijf gelijke, 50 mm uit elkaar, open naar onderen | eis |
| Klep | 2,5 tot 4,5 mm dik | aanname, niet gemeten |
| Rek in de vinger | hoogstens 0,5% bij 4,5 mm | eis |
| Grip | minstens 2 keer het petgewicht bij 2,5 mm; wrijving 0,3 en E = 3000 MPa | eis, waarden aangenomen |
| Pet voor de scheefstand | klep 70 mm en 30 g, bol 70 g en 120 mm diep | aanname |
| Grootte | binnen 240 x 240 mm | eis |

## Ontwerpkeuzes

- Dikte 12 mm in plaats van 8 mm. Dat geeft meer grip bij dezelfde rek. Een klep met een bocht van R60 wijkt over 12 mm maar 0,3 mm af.
- De vinger is 55 mm lang, omdat een korte vinger niet tegelijk soepel en sterk genoeg is. Een aanslag stopt de klep na 14 mm.
- De stijve kant zit aan de kant van de bol. Het gewicht trekt de klep daar tegenaan.
- De balk is 12 mm hoog, zodat hij over de lange linkerkant stijf genoeg blijft.
- De haak zit rechts van het midden, zodat de volle klip bijna recht hangt.

## Beperkingen

- De bollen vallen ongeveer 70 mm in elkaar (bij een bol van 120 mm diep). De linker pet komt vrij. Een middelste pet moet je langs zijn buren wringen, of je haalt eerst de petten links ervan weg. Bij slappe of ingeduwde bollen gaat dat makkelijker.
- PLA verslapt als het lang gebogen blijft, dus de grip neemt af. Test daarom eerst het proefstuk op een echte pet.
- Houd de klip vast als je een pet omhoog in een klem duwt.

## Acceptatie

`check.py` meet de STL: rek, grip, openingen, klemafstand, stang van 30 mm, optilhoogte en grootte. Ook leest het STEP en 3MF terug. Een klip met een dichte middelste klem moet worden afgekeurd. Of hij echt klemt, blijkt pas met een geprint proefstuk.

## Bouwen

    .venv\Scripts\python.exe -B gedeeld\reken.py pettenklip\build.py --slice

Uitvoer in `build/run-.../`: STL, STEP en ElegooSlicer-3MF van klip en proefstuk, en `pettenklip.png`. Instellingen: laag 0,2 mm, vier wanden, infill 25%, geen steun. Versies staan in `requirements.txt` in de hoofdmap.
