# Ontwerpregels

Maten en marges voor elk ontwerp in PLA met nozzle 0,4 mm. Een eis in `PROJECT.md` gaat voor. Printinstellingen staan in `gedeeld/instellingen.py`, controles in [CONTROLEREN.md](CONTROLEREN.md).

Status: **geprint**, **gesliced**, **berekend** of **aanname**. Er is nog niets geprint, dus geen enkele waarde is bewezen. Pas een waarde aan na een proefstuk en zet de meting erbij.

## Eerst doordenken

- Loop het gebruik stap voor stap na: erin doen, vasthouden, eruit halen, ook met alle buren op hun plek.
- Leg de hoogte vast met en zonder voetje. Tel beide vooraf op.
- Reken na schalen elke speling en dunste maat opnieuw uit. Schaal passingen zelf niet mee.
- Leg een snelle schets naast de tekening voordat je details bouwt.

## Speling

| Passing | Per zijde | Status |
| --- | --- | --- |
| Pen in gat, met de hand erop drukken (DK, pen 4,4 mm) | 0,15 mm | aanname |
| Dekseltje dat je vastlijmt (steur) | 0,1 mm, dus 0,2 mm op de diameter | aanname |
| Scharnier dat in elkaar wordt geprint (steur) | ontwerp 0,4 mm, minstens 0,35 mm | aanname |

Schrijf er altijd bij of een speling per zijde of op de diameter geldt. Print bij een nieuwe passing eerst een klein proefstuk.

## Dikte en breedte

| Onderdeel | Minimum | Status |
| --- | --- | --- |
| Detail, breed en diep | 0,8 mm (twee lijnen) | aanname |
| Verdieping in een bovenvlak | twee lagen diep | aanname |
| Vrij uitstekend deel | 2 mm; reken dit per deel na | aanname |

- **Meetfout:** de controle trekt zijn meetfout af. Teken dus minstens 0,05 mm dikker dan het minimum, bijvoorbeeld 2,05 mm.
- **Hele lijnen:** bij lijn 0,45 mm en laag 0,2 mm is de afstand naast elke buitenlijn 0,45 mm en tussen binnenlijnen ongeveer 0,41 mm. Acht lijnen zijn dus ongeveer 3,40 mm breed, geen 3,60 mm. Status: afstand gesliced, breedte berekend.
- **Massief:** met vier wanden was de vinger van de pettenklip massief tot ongeveer 4 mm dik. Waar hij breder werd, kwam er losse infill in. Status: gesliced. Kijk belaste delen altijd na in de laagweergave.

## Vormen samenvoegen

- Laat delen overlappen. Precies raken geeft holtes, randen met vier vlakken en een kapotte mesh.
- Laat een groef niet precies op een rand eindigen.
- Gebruik zo min mogelijk punten per kromme en controleer de afwijking. Een meting staat in [SNEL-EN-ZUINIG.md](SNEL-EN-ZUINIG.md).

## Overhang en steun

- Zonder steun: houd schuine vlakken minstens 40° boven het bed. Status: aanname.
- Met boomsteun: bedenk vooraf of je de steun bij dunne delen nog kunt weghalen.
- In een scharnier of gat dat in elkaar wordt geprint mag geen steun komen.

## Veren en klemmen

- Rek in PLA hoogstens 0,5% bij de dikste maat die erin moet. Status: grens is een aanname, de rek is berekend.
- Reken met E = 3000 MPa en wrijving 0,3. Status: aanname.
- Neem minstens twee keer de benodigde klemkracht. PLA verslapt als het lang gebogen blijft.
