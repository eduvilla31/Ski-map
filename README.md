# Ski-map

A 3D winter ski map with GPS. Choose the ski area at the top of the panel:

- **Serre Chevalier:** pistes, lifts, off-piste routes, ski tours, and cliff and avalanche warnings.
- **Zermatt & Cervinia** and **Engelberg Titlis:** pistes, lifts, off-piste routes, official ski touring lines, slope angles and cliffs. No avalanche bulletin or snow depth, so every route is judged as if the avalanche level were 3 of 5. The Titlis off-piste lines were drawn from published descriptions, not from a mapped source. Galtiberg is listed without a line.

**This is a personal planning tool, not a safety forecast.** Route lines can be tens of metres off, and the snow and avalanche information goes out of date. Always check the official [Météo-France avalanche bulletin](https://meteofrance.com/meteo-montagne/alpes-du-sud/risques-avalanche) and the conditions on the ground before you go. For Switzerland, use the [SLF bulletin](https://www.slf.ch/en/avalanche-bulletin-and-snow-situation/).

Tap an empty part of the map, or ⤢, for full screen. Tap again to bring the panel back.

## Install on iPhone

1. Open the map's link in Safari.
2. Tap Share, then **Add to Home Screen**.
3. Open it once from the new icon while online, and leave it open until the map has loaded. The offline copy is about 10 MB, so use Wi-Fi if you can.

Zermatt and Engelberg are saved separately, about 10 MB each. Open each one online and wait for "Saved for offline use".

Offline, the map, routes, slope angles, cliffs and saved conditions still work. Live weather and the Summer (satellite) view need a connection.

## Run it locally

It is a static site with no build step:

```sh
python3 -m http.server 8000
```

Then open <http://localhost:8000>.

If you change any file, raise the cache version (`sc-7`) at the top of `sw.js` so installed copies update. If you change files in `areas/`, raise `area-3-` too. `tools/` holds the scripts that built those areas.

## Credits

- Map data: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors
- Slope maps and imagery: [IGN](https://www.ign.fr/)
- Terrain elevation: [Mapzen](https://www.mapzen.com/) terrain tiles
- Route information and recorded GPS tracks: [Camptocamp](https://www.camptocamp.org/) contributors, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
- Zermatt and Engelberg pistes, lifts and names: [Overture Maps Foundation](https://overturemaps.org/), from OpenStreetMap data (ODbL)
- Zermatt and Engelberg terrain and imagery: © [swisstopo](https://www.swisstopo.admin.ch/)
- Zermatt and Engelberg ski touring lines and grades: © swisstopo and the [Swiss Alpine Club SAC](https://www.sac-cas.ch/en/huts-and-tours/sac-route-portal/)
- Weather: [Open-Meteo](https://open-meteo.com/)
