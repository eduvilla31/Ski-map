# Ski-map

A 3D winter map of the Serre Chevalier area, with off-piste routes, ski tours, cliff and avalanche warnings, and live GPS.

**This is a personal planning tool, not a safety forecast.** Route lines can be tens of metres off, and the snow and avalanche information goes out of date. Always check the official [Météo-France avalanche bulletin](https://meteofrance.com/meteo-montagne/alpes-du-sud/risques-avalanche) and the conditions on the ground before you go.

## Install on iPhone

1. Open the map's link in Safari.
2. Tap Share, then **Add to Home Screen**.
3. Open it once from the new icon while online, and leave it open until the map has loaded. The offline copy is about 10 MB, so use Wi-Fi if you can.

Offline, the map, routes, slope angles, cliffs and saved conditions still work. Live weather and the Summer (satellite) view need a connection.

## Run it locally

It is a static site with no build step:

```sh
python3 -m http.server 8000
```

Then open <http://localhost:8000>.

If you change any file, raise the cache version (`sc-3`) at the top of `sw.js` so installed copies update.

## Credits

- Map data: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors
- Slope maps and imagery: [IGN](https://www.ign.fr/)
- Terrain elevation: [Mapzen](https://www.mapzen.com/) terrain tiles
- Route information and recorded GPS tracks: [Camptocamp](https://www.camptocamp.org/) contributors, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
- Weather: [Open-Meteo](https://open-meteo.com/)
