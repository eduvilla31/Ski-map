# Ski-map

`index.html` opens on the map and has four pages: **Plan** suggests ski tours, or a ski station for pistes and off-piste, from your level, time, avalanche level, gear and the weather. **Map** is the 3D winter map with GPS (`map.html`, kept open in a frame). **Friends** can send your spot as a link or a plain SMS (no data needed) and lists people whose links you opened, where they are and what they did. **Me** tracks your day with GPS and lists your days, pistes and routes. It all stays on your phone unless you send a link or switch on live sharing. The button at the top changes between English and Spanish. Areas:

- **Serre Chevalier:** pistes, lifts, off-piste routes, ski tours, and cliff and avalanche warnings.
- **Verbier & 4 Vallées:** the same as Zermatt. All off-piste lines come from OpenStreetMap, and six are the resort's marked yellow itineraries.
- **Zermatt & Cervinia** and **Engelberg, Andermatt & Grindelwald:** pistes, lifts, off-piste routes, official ski touring lines, slope angles and cliffs. No snow depth. The Titlis off-piste lines were drawn from published descriptions, not from a mapped source. Galtiberg is listed without a line.
- **Formigal:** pistes, lifts, freeride runs and ski tours from OpenStreetMap, slope angles and cliffs. The tour grades are estimates, not official ones. No snow depth.

**This is a personal planning tool, not a safety forecast.** Everyone has to accept the disclaimer in `index.html` before the app opens; raise `TV` there when its text changes. Route lines can be tens of metres off, and the snow and avalanche information goes out of date. Always check the official [Météo-France avalanche bulletin](https://meteofrance.com/meteo-montagne/alpes-du-sud/risques-avalanche) and the conditions on the ground before you go. For Switzerland, use the [SLF bulletin](https://www.slf.ch/en/avalanche-bulletin-and-snow-situation/). For the Spanish Pyrenees, use [AEMET](https://www.aemet.es/).

Tap an empty part of the map, or ⤢, for full screen. Tap again to bring the panel back.

## How suggestions work

You enter the avalanche level yourself from the official bulletin. Level 2 leaves out routes touching ground of 40° or more, level 3 leaves out 35° or more, level 4 leaves out 30° or more and routes below steep slopes, and level 5 leaves out everything. Zermatt's marked yellow runs are allowed up to level 3, only when the resort has opened them. Routes without a mapped line, two or more steps above your level, on glaciers without gear, over 10 hours, or too windy, cloudy or late are left out too.

Pistes and off-piste give a list of stations, not single runs. A station is listed for off-piste only when at least one of its routes passes the rules above. Ski tours give specific routes, up to five. When fewer match fully, close matches fill the list and say what does not fit: longer, one step harder, a hut start or another area. The avalanche, gear and weather rules are never relaxed. If they leave fewer than five tours, stations for piste skiing are added. A suggestion is never a statement that a route is safe.

## Friends

This is off until `live-config.js` holds the settings of a Firebase project:

1. Create a project at <https://console.firebase.google.com>, then a Firestore database in a European location, in production mode.
2. Paste `tools/firestore.rules` into the database's **Rules** tab and publish it.
3. In **Authentication**, **Sign-in method**, switch on **Anonymous**.
4. Add a Web app in **Project settings** and put its `projectId` and `apiKey` in `live-config.js`: `const LIVE={projectId:'…',apiKey:'…'};`. These two are not secret. Never add a service account file.

**Adding a friend** works with a QR code or a link. It holds a public key, so it is safe to forward: whoever opens it can only ask, and the owner decides. After that the two phones share a small box that only they can open, which tells each where the other's private box is.

**What friends see** is chosen by each person: where they are today, single routes from **Me**, and their season totals. Plans and a meeting point are sent when someone taps **Send to my friends**. The last spot is sent while the app is open; a locked phone cannot be followed. What arrived last stays on the phone, and changes made without signal are sent later.

**Privacy.** Everything is encrypted on the phone and only friends have the keys. A location expires after 12 hours, and turning the switch off deletes it. Removing a friend moves the private box to a new place with a new key. A removed friend may still keep what they already received. An iPhone's Home Screen app and Safari keep separate lists of friends. Do not rely on this for rescue.

**Security.** Each phone signs in with an anonymous account, and the database rules let only that account write or delete under its name. Friend requests can be read only by the receiver and always show the sender's real account. Both pages carry a security policy: only the app's own files and the exact scripts in the pages can run, and they can only contact the services listed there. `tools/refs.py` writes `refs.json`, the OpenStreetMap original of each piste and lift. After editing a script inside `index.html` or `map.html`, run `python3 tools/csp.py`, or the page will not start. No system is impossible to break into: someone holding an unlocked phone, or the GitHub or Google account behind the app, can get past all of this.

`qr-make.js` is [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator) (MIT) and `qr-read.js` is [jsQR](https://github.com/cozmo/jsQR) (Apache-2.0). The font is [Overpass](https://github.com/RedHatOfficial/Overpass) (SIL Open Font License).

## Avalanche bulletins

Every area loads the official bulletin for its regions and keeps it on the phone until it expires. A route takes the worst level of all the regions it crosses (`regions.json`). Without a valid bulletin for all of them it is judged as level 3. Always read the full bulletin.

## Open lifts and pistes

`tools/status.mjs` reads the resorts' own public pages (Zermatt, Cervinia, Verbier 4 Vallées, Engelberg, Andermatt–Sedrun–Disentis, Grindelwald–Wengen, Melchsee-Frutt, Formigal-Panticosa) and writes `status.json`. `.github/workflows/status.yml` runs it every 2 hours from about 9:20 to 15:20, November to April, and keeps only the latest file on the `status` branch, where the app reads it. The app shows it only on the same day. `tools/status-names.json` links names that differ between a resort and this map. Serre Chevalier's live map asks automated readers to stay out, so the app only links to it. Open or closed says nothing about avalanche danger off the pistes.

## Legend

Pistes are green, blue, red or black by grade, off-piste is orange, ski tours are purple and lifts are grey. An open route is coloured by concern instead. Tap the legend to hide it.

## Roads and car parks

Off-piste, ski tours, pistes and lifts can be shown together: tap each one on or off above the list.

The **Roads** button shows roads (cream for main roads, white for smaller ones, dashed inside car-free Zermatt) and car parks (P, when zoomed in). On **Ski tours**, green labels mark where the tours start, and each tour says where to park and links to directions. `tools/roads.py` makes `roads.json` from Overture Maps (OpenStreetMap). Tours that start at a lift, a hut or a road that snow can block use a car park set by hand in that script. The data does not say which roads are open in winter.

## Getting to the off-piste routes and back

Each off-piste route lists the steps from the closest lift to its start, and from its end back to a lift or village. The map shows both as dotted lines: dark blue to the start, brown on the way back. `tools/access.py` works them out from the mapped pistes, lifts and terrain, and writes `access.json`. Gaps without a piste are only drawn where the terrain grid stays at 30° or less; otherwise the app says that no line is drawn. They are computed, not checked on the ground. Paths and roads to the valley come from Overture Maps (OpenStreetMap).

## Where you are, and recording

The blue dot is your position. It moves by itself while the map is the open page, needs no recording, and stays on this phone. It turns grey, with its age, when GPS is silent for a minute. **Record** is separate: it saves a track, and any recorded day or single run can be saved as your own route, which stays on the map.

**Me** records GPS points in the browser (IndexedDB), splits them into lifts, climbs and descents using the map's terrain, and matches descents to pistes and off-piste routes, and climbs to ski tours. A piste counts when at least half of it, or 600 m, was skied within 35 m of its line. Distances are estimates, usually a little high because of GPS noise.

An iPhone stops GPS in a web app when the screen locks. Gaps are marked and never counted. **Put in my pocket** shows a dark screen that ignores touches while recording goes on. For a full day, record with a watch or another app and import the GPX file. A day sent to a friend is packed into the link itself, simplified, and only the part inside the ski area is included.

Each saved day has a timeline of its runs, lifts and climbs, the time spent on each, and a 3D replay. **My records** lists the best of all days. Top speed is the straight distance covered in at least 10 seconds, so one bad GPS point does not count; it is still an estimate. Days saved by older versions get their timeline from the saved track.

## Spanish

`lang.js` swaps the English text for the Spanish in `es.js` as it appears. If you change an English text, change its line in `es.js` too, or it shows in English.

## Install on iPhone

1. Open the map's link in Safari.
2. Tap Share, then **Add to Home Screen**.
3. Open it once from the new icon while online, and leave it open until the map has loaded. The map of Europe itself is about 3 MB.

Each area with routes is saved when you go there, about 10 to 20 MB each. Go to each one online and wait for "Saved for offline use". Around Engelberg, Andermatt and Grindelwald, the close-up squares are saved when you look at them, or all at once with **Save all of this area** (about 90 MB). Summer photos are not saved.

Offline, the map, routes, slope angles, cliffs and saved conditions still work. Live weather and the Summer (satellite) view need a connection.

## Run it locally

It is a static site with no build step:

```sh
python3 -m http.server 8000
```

Then open <http://localhost:8000>.

If you change any file, raise the cache version (`sc-35`) at the top of `sw.js` so installed copies update. If you change files in `areas/`, raise that area's `area-N-` in `V` too, and run `python3 tools/catalog.py` to rebuild `catalog.json`, the route list the start page searches. `tools/` holds the scripts that built those areas, with the Formigal ones in `tools/formigal/`.

### One map of Europe

Everything is on one map. `map.html` draws it in one frame (Web Mercator, true to scale at 44.9° north) from coarse to fine:

1. **Ground of Europe** (`base/`, made by `tools/base.py` from Mapzen terrain and ESA WorldCover 2021): one overview file, then squares of level 7 for all land and level 9 for mountains. It is a drawing. It does not show today's snow.
2. **Areas** (`AREAS` in `map.html`): Serre Chevalier in the main folder, the others in `areas/<name>/`. Each keeps its own files and coordinates and is moved into place when it loads. The Engelberg area has 13 close-up squares, the first in the folder itself and the others in folders named by column and row.
3. **Places** (`places.json`, made by `tools/places.py`): areas, villages, towns, mountain ranges and about 1,100 other ski resorts from OpenStreetMap, which have no pistes or routes here yet. The search box uses this list.

To add an area: make its files with the scripts in `tools/`, add it to `AREAS`, and run `tools/catalog.py` and `tools/places.py`. Links look like `./?area=zermatt#route-id`.

## Credits

- Map data: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors
- Slope maps and imagery: [IGN](https://www.ign.fr/)
- Terrain elevation: [Mapzen](https://www.mapzen.com/) terrain tiles
- Forest and water on the ground of Europe: © ESA WorldCover project 2021, contains modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium ([CC BY 4.0](https://esa-worldcover.org/))
- Names and places of ski resorts: OpenStreetMap, through [Overture Maps Foundation](https://overturemaps.org/) (ODbL)
- Route information and recorded GPS tracks: [Camptocamp](https://www.camptocamp.org/) contributors, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
- Zermatt, Engelberg, Verbier and Formigal pistes, lifts and names, and Formigal ski tours: [Overture Maps Foundation](https://overturemaps.org/), from OpenStreetMap data (ODbL)
- Zermatt, Engelberg and Verbier terrain and imagery: © [swisstopo](https://www.swisstopo.admin.ch/)
- Zermatt, Engelberg and Verbier ski touring lines and grades: © swisstopo and the [Swiss Alpine Club SAC](https://www.sac-cas.ch/en/huts-and-tours/sac-route-portal/)
- Formigal terrain and summer photos: MDT05 and PNOA, [IGN España](https://www.ign.es/) (CC BY 4.0). French side: Copernicus DEM GLO-30 and Sentinel-2 imagery (contains modified Copernicus data 2024)
- Avalanche bulletins: [SLF](https://www.slf.ch/) (Switzerland), [Météo-France](https://meteofrance.com/meteo-montagne), [Aludes Aragón](https://aludes.aragon.es/) and [AINEVA](https://bollettini.aineva.it/), the last three through the shared feed of [avalanche.report](https://avalanche.report/). Region borders: [EAWS](https://gitlab.com/eaws/eaws-regions)
- Weather in the Swiss areas: [MeteoSwiss](https://www.meteoswiss.admin.ch/) local forecast, open data. The phone reads it straight from data.geo.admin.ch
- Weather everywhere else, plus wind, sun and freezing level: [Open-Meteo](https://open-meteo.com/) (CC BY 4.0). `wx.js` turns its numbers into a short text and links to the [bergfex](https://www.bergfex.com/) forecast. No bergfex content is copied
