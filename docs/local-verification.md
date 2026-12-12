# Local verification

Run `node tools/verify/verify.mjs` from the repository root. Install Chromium once
with `cd frontend && npx playwright install chromium`. Set `E2E_PORT` to a free
pair's first port if 4300 or 4301 is occupied. The verifier starts its own servers
so a different checkout cannot answer for this build.

## What runs

- Prettier uses its content cache. Angular lint, the e2e type check, frontend unit
  tests, production and marketing builds with budgets, the gzip check, and the
  development build run every time. Playwright serves both Ride builds directly.
- One .NET restore feeds parallel format verification and Release build with all
  backend tests. These include the critical API paths.
- Playwright runs every `@critical` test on every invocation. After a successful
  browser run it can reuse unchanged noncritical results. A changed top-level
  spec runs in full. Changes to served files in either build, shared fixtures,
  page objects, nested specs, server scripts, security headers, verifier,
  Playwright config, TypeScript config or dependency lock invalidate the shared
  result. The generated service worker timestamp is ignored. The offline and
  update tests remain critical. The cache also distinguishes Node, OS, CPU
  architecture, browser installation path setting and port setting.
- The verifier removes `frontend/node_modules/.verify-behaviour.json` before
  starting the browser tests and writes it only after success with matching
  inputs. Use `node tools/verify/verify.mjs --fresh` for a complete browser run,
  including after manually changing browser binaries or installed packages.
  Direct `npm run e2e` and the CI workflow keep their own build and selection
  rules. No retries or opt-in sweeps are added.

## Course iterations

The original verifier at `b0d832b67` was stopped after 374.9 seconds with
512 tests passed, two interrupted and 716 still to run. That is a lower bound.

Each row records one course migration and its separate passing Playwright run.
The change replaces an independent race per listed landmark with a single race
for that course. Map Select, Race Setup, the remembered bike and real WebGL 2
renderer still run. Each named step sets the pinned renderer's distance, checks
the reported location, requires a changing numeric pose, pauses, verifies the
pose after three animation frames and checks for motion again after resuming.
A failed step stops that course. Other courses keep separate browser contexts.

For comparison, both batches ran against the same local static builds with
four Chromium Metal workers on this 18-core Mac. The original 301 tests passed
in 2.8 minutes and the revised 101 passed in 1.1 minutes. Both include Rome's
separate circuit test. The 300 landmark checks now use 100 races. The table
excludes the circuit test. Before and after sum Playwright's rounded test
durations per course, so they include concurrent work. The last column reports
the separate per-file run with one worker, with up to four such runs in
parallel. All measurements are single observations under variable local load.

| # | Course spec | Race starts | Landmarks checked together | Before (s) | After (s) | Individual run (s) |
|---:|---|---:|---|---:|---:|---:|
| 1 | [jaipur](../frontend/e2e/race-world-jaipur.spec.ts) | 3 → 1 | Holi dancer (4580 m), bazaar rickshaw (6210 m), gulal cloud (4580 m) | 7.6 | 2.9 | 2.9 |
| 2 | [joshuatree](../frontend/e2e/race-world-joshuatree.spec.ts) | 2 → 1 | Hidden Valley climber (4250 m), Jumbo Rocks belayer (12370 m) | 4.6 | 2.5 | 3.8 |
| 3 | [junkanoo](../frontend/e2e/race-world-junkanoo.spec.ts) | 3 → 1 | Valley Boys lead costume (2310 m), Bay Street goatskin drummer (4760 m), Roots cowbell player (9480 m) | 6.2 | 2.9 | 3.9 |
| 4 | [kilauea](../frontend/e2e/race-world-kilauea.spec.ts) | 3 → 1 | Wahinekapu vent (1540 m), Sulphur Banks fumarole (2620 m), Halemaʻumaʻu lava lake (5680 m) | 6.1 | 2.9 | 3.4 |
| 5 | [kona](../frontend/e2e/race-world-kona.spec.ts) | 3 → 1 | Queen K time-trial rider (3240 m), Mumuku fountain grass (1530 m), Queen K heat shimmer (4920 m) | 6.3 | 2.4 | 4.3 |
| 6 | [koppenberg](../frontend/e2e/race-world-koppenberg.spec.ts) | 3 → 1 | Flanders lion flag (3740 m), Koppenberg barrier spectator (3740 m), Melden valley mist (5320 m) | 6.0 | 2.3 | 3.2 |
| 7 | [kwaremont](../frontend/e2e/race-world-kwaremont.spec.ts) | 3 → 1 | Kwaremont lion flag (14650 m), beer-tent spectator (14120 m), village club banner (13560 m) | 5.9 | 2.3 | 3.2 |
| 8 | [kyoto](../frontend/e2e/race-world-kyoto.spec.ts) | 3 → 1 | Kyoto falling blossom (5420 m), Lake Biwa floating petal (3280 m), hanami visitor (5420 m) | 7.6 | 2.2 | 2.9 |
| 9 | [lakefront](../frontend/e2e/race-world-lakefront.spec.ts) | 3 → 1 | Divvy rider on the Lakefront Trail (7840 m), Lake Michigan breaker (5680 m), Chicago harbour sailboat (1780 m) | 6.2 | 2.4 | 3.3 |
| 10 | [lakelouise](../frontend/e2e/race-world-lakelouise.spec.ts) | 3 → 1 | Lake Louise canoe paddle (1220 m), lakeshore hiker with poles (2680 m), Bow Valley road cyclist (4140 m) | 6.2 | 2.3 | 2.8 |
| 11 | [letras](../frontend/e2e/race-world-letras.spec.ts) | 4 → 1 | Fresno chiva (3620 m), Padua freight lorry (11840 m), Colombian road cyclist (7680 m), Ruta 50 cloud bank (16920 m) | 8.4 | 3.0 | 3.8 |
| 12 | [lisbon](../frontend/e2e/race-world-lisbon.spec.ts) | 3 → 1 | Alfama Remodelado tram (80 m), Alfama laundry line (2180 m), Santa Luzia pedestrian (3360 m) | 6.0 | 2.3 | 3.3 |
| 13 | [loire](../frontend/e2e/race-world-loire.spec.ts) | 3 → 1 | Loire à Vélo touring cyclist (80 m), Chenonceau arch reflection (6580 m), Amboise riverboat (8920 m) | 6.2 | 2.4 | 3.1 |
| 14 | [machupicchu](../frontend/e2e/race-world-machupicchu.spec.ts) | 3 → 1 | Consettur shuttle on the Hiram Bingham road (3880 m), Urubamba current (1740 m), cloud on the ridge (6220 m) | 7.5 | 2.3 | 2.9 |
| 15 | [mardigras](../frontend/e2e/race-world-mardigras.spec.ts) | 3 → 1 | St. Charles streetcar (80 m), brass band drum major (3180 m), masked rider bead throw (4740 m) | 6.0 | 2.3 | 3.0 |
| 16 | [marinabay](../frontend/e2e/race-world-marinabay.spec.ts) | 3 → 1 | promenade jogger (80 m), Supertree crown lighting (7580 m), Singapore Flyer capsule (10120 m) | 6.0 | 2.3 | 2.7 |
| 17 | [marrakech](../frontend/e2e/race-world-marrakech.spec.ts) | 3 → 1 | grill smoke (2160 m), Semmarine scooter (6680 m), square musician (9240 m) | 6.2 | 2.4 | 2.7 |
| 18 | [maunakea](../frontend/e2e/race-world-maunakea.spec.ts) | 3 → 1 | māmane cloud bank (4420 m), summit road service vehicle (14740 m), Gemini enclosure (25240 m) | 6.0 | 2.4 | 3.9 |
| 19 | [merce](../frontend/e2e/race-world-merce.spec.ts) | 3 → 1 | gegant procession (2240 m), correfoc spark shower (4580 m), Montjuïc fireworks (12260 m) | 6.0 | 2.4 | 3.5 |
| 20 | [miami](../frontend/e2e/race-world-miami.spec.ts) | 3 → 1 | Ocean Drive convertible (2880 m), Lummus Park surf (4360 m), Breakwater kerb steam (6040 m) | 6.0 | 2.3 | 3.3 |
| 21 | [moab](../frontend/e2e/race-world-moab.spec.ts) | 3 → 1 | Colorado River current (80 m), slickrock mountain biker (2180 m), trailhead dust (2210 m) | 6.3 | 2.4 | 3.3 |
| 22 | [monaco](../frontend/e2e/race-world-monaco.spec.ts) | 3 → 1 | Port Hercule yacht (80 m), Casino Square fountain (3220 m), pit lane safety car (6540 m) | 6.1 | 2.3 | 3.5 |
| 23 | [montmartre](../frontend/e2e/race-world-montmartre.spec.ts) | 3 → 1 | Le Consulat terrace waiter (80 m), Place du Tertre painter (4380 m), Wallace fountain (6020 m) | 5.9 | 2.4 | 2.9 |
| 24 | [montreal](../frontend/e2e/race-world-montreal.spec.ts) | 3 → 1 | Place des Festivals band (1760 m), festival crowd (1760 m), Place des Arts jets (3310 m) | 6.1 | 2.3 | 3.0 |
| 25 | [montroyal](../frontend/e2e/race-world-montroyal.spec.ts) | 3 → 1 | Camillien-Houde club cyclists (80 m), Olmsted Road runner (8190 m), Beaver Lake water (13030 m) | 6.1 | 2.4 | 3.5 |
| 26 | [mountwashington](../frontend/e2e/race-world-mountwashington.spec.ts) | 3 → 1 | Cog Railway locomotive (8490 m), summit cloud bank (10320 m), summit spectator cowbell (12310 m) | 6.0 | 2.4 | 3.3 |
| 27 | [muertos](../frontend/e2e/race-world-muertos.spec.ts) | 3 → 1 | giant catrina puppet (1440 m), monarch dancer (2680 m), alebrije parade float (5520 m) | 6.0 | 2.4 | 2.8 |
| 28 | [mulholland](../frontend/e2e/race-world-mulholland.spec.ts) | 3 → 1 | ridge roadster (80 m), canyon sage (5190 m), overlook visitor (16420 m) | 5.9 | 2.3 | 2.7 |
| 29 | [murdehuy](../frontend/e2e/race-world-murdehuy.spec.ts) | 3 → 1 | climbing cyclist (2340 m), Belgian flag (4810 m), summit spectator (10820 m) | 6.1 | 2.3 | 2.8 |
| 30 | [napa](../frontend/e2e/race-world-napa.spec.ts) | 3 → 1 | wine country convertible (6180 m), roadside mustard (1460 m), shoulder cyclist (7840 m) | 6.0 | 2.3 | 3.0 |
| 31 | [northshore](../frontend/e2e/race-world-northshore.spec.ts) | 3 → 1 | Waimea breaker (2860 m), Pipeline surfer (4490 m), shrimp truck customer (8490 m) | 6.0 | 2.3 | 3.3 |
| 32 | [nottinghill](../frontend/e2e/race-world-nottinghill.spec.ts) | 3 → 1 | feathered masquerader (1040 m), steel pan float (3090 m), jerk grill smoke (5610 m) | 6.0 | 2.2 | 2.8 |
| 33 | [nuevedejulio](../frontend/e2e/race-world-nuevedejulio.spec.ts) | 3 → 1 | Buenos Aires taxi (80 m), Metrobus colectivo (3210 m), island pedestrian (13620 m) | 6.0 | 2.2 | 2.8 |
| 34 | [okinawa](../frontend/e2e/race-world-okinawa.spec.ts) | 3 → 1 | village cycad (2760 m), coral beach swimmer (11830 m), Manzamo surf (16190 m) | 6.0 | 2.3 | 3.7 |
| 35 | [oktoberfest](../frontend/e2e/race-world-oktoberfest.spec.ts) | 3 → 1 | brass musician (1860 m), brewery dray (3410 m), Ferris wheel (10190 m) | 6.2 | 2.3 | 2.9 |
| 36 | [oregon](../frontend/e2e/race-world-oregon.spec.ts) | 3 → 1 | wind-bent spruce (80 m), Heceta lantern (14340 m), Boardman breaker (18860 m) | 6.0 | 2.2 | 3.5 |
| 37 | [outback](../frontend/e2e/race-world-outback.spec.ts) | 3 → 1 | approaching road train (1710 m), road-train dust plume (1710 m), wedge-tailed eagle (5410 m) | 6.0 | 2.3 | 2.7 |
| 38 | [overseas](../frontend/e2e/race-world-overseas.spec.ts) | 3 → 1 | Marathon coconut palm (80 m), Moser Channel fishing boat (4420 m), historic-span pelican (6310 m) | 5.9 | 2.3 | 3.5 |
| 39 | [paine](../frontend/e2e/race-world-paine.spec.ts) | 3 → 1 | windblown coirón (80 m), grazing guanaco (4570 m), Salto Grande spray (7220 m) | 6.0 | 4.5 | 2.8 |
| 40 | [palouse](../frontend/e2e/race-world-palouse.spec.ts) | 3 → 1 | wheat heads (80 m), combine reel (5480 m), Colfax grain hopper (8250 m) | 6.0 | 2.3 | 2.7 |
| 41 | [pikeplace](../frontend/e2e/race-world-pikeplace.spec.ts) | 3 → 1 | fish counter salmon (1790 m), Post Alley coffee steam (5220 m), Elliott Bay ferry (7690 m) | 5.9 | 2.3 | 2.8 |
| 42 | [poggio](../frontend/e2e/race-world-poggio.spec.ts) | 3 → 1 | Aurelia whitewash (1840 m), summit tricolore (7150 m), Via Roma pennant (11410 m) | 6.4 | 2.3 | 3.7 |
| 43 | [prague](../frontend/e2e/race-world-prague.spec.ts) | 3 → 1 | Old Town Square bubbles (3640 m), Vltava excursion boat (10840 m), Charles Bridge swans (10840 m) | 7.9 | 2.3 | 2.9 |
| 44 | [provence](../frontend/e2e/race-world-provence.spec.ts) | 3 → 1 | lavender spikes (80 m), hive bees (6440 m), harvest reel (9630 m) | 6.7 | 2.4 | 3.3 |
| 45 | [pueblos](../frontend/e2e/race-world-pueblos.spec.ts) | 3 → 1 | Zahara reservoir boat (6210 m), El Tajo griffon (15470 m), Olvera church bell (20910 m) | 6.4 | 2.3 | 3.3 |
| 46 | [redoute](../frontend/e2e/race-world-redoute.spec.ts) | 3 → 1 | Belgian roadside flag (12570 m), Amblève pasture cow (5430 m), E25 team car (13390 m) | 6.3 | 2.4 | 3.2 |
| 47 | [rome](../frontend/e2e/race-world-rome.spec.ts) | 3 → 1 | Forum guide on lap three (11150 m), Palatine Vespa (2210 m), San Gregorio taxi (2210 m) | 6.1 | 2.3 | 3.5 |
| 48 | [route66](../frontend/e2e/race-world-route66.spec.ts) | 3 → 1 | highway tumbleweed (80 m), Oatman burro (7260 m), Kingman classic car (5130 m) | 6.5 | 2.3 | 3.0 |
| 49 | [saguaro](../frontend/e2e/race-world-saguaro.spec.ts) | 3 → 1 | wash roadrunner (2680 m), ramada quail (7320 m), dawn hawk (1210 m) | 8.1 | 2.3 | 3.5 |
| 50 | [santamonica](../frontend/e2e/race-world-santamonica.spec.ts) | 3 → 1 | Palisades skater (5060 m), Pacific Wheel gondola (8490 m), West Coaster train (8490 m) | 6.3 | 2.3 | 2.7 |
| 51 | [seapoint](../frontend/e2e/race-world-seapoint.spec.ts) | 3 → 1 | promenade runner (80 m), Saunders breaker (690 m), Pavilion swimmer (1130 m) | 6.3 | 2.4 | 3.0 |
| 52 | [sella](../frontend/e2e/race-world-sella.spec.ts) | 3 → 1 | hairpin motorbike (2460 m), meadow cow (4920 m), Sassolungo cyclist (7290 m) | 6.7 | 2.8 | 3.6 |
| 53 | [sellaronda](../frontend/e2e/race-world-sellaronda.spec.ts) | 3 → 1 | Corvara cycling bunch (200 m), Passo Sella motorbike (7700 m), Gardena refuge flag (10100 m) | 7.5 | 3.5 | 3.1 |
| 54 | [serpentine](../frontend/e2e/race-world-serpentine.spec.ts) | 3 → 1 | Serpentine jogger (620 m), Serpentine rowing boat (4510 m), Serpentine swan (3040 m) | 6.3 | 2.3 | 3.3 |
| 55 | [sevensisters](../frontend/e2e/race-world-sevensisters.spec.ts) | 3 → 1 | Cuckmere sheep (930 m), chalk brow gull (2550 m), Birling Gap breaker (5450 m) | 6.2 | 2.3 | 3.5 |
| 56 | [sfhills](../frontend/e2e/race-world-sfhills.spec.ts) | 3 → 1 | Powell cable car (1380 m), Lombard car (6720 m), bay fog bank (8360 m) | 6.9 | 2.4 | 3.8 |
| 57 | [shibuya](../frontend/e2e/race-world-shibuya.spec.ts) | 3 → 1 | scramble pedestrian (720 m), QFRONT screen (810 m), JR train (4790 m) | 6.2 | 2.4 | 3.0 |
| 58 | [silverstone](../frontend/e2e/race-world-silverstone.spec.ts) | 3 → 1 | Stowe sports car (4850 m), pit trolley (1420 m), Club marshal (5480 m) | 6.5 | 2.3 | 3.8 |
| 59 | [skye](../frontend/e2e/race-world-skye.spec.ts) | 3 → 1 | Highland cow (3980 m), Fairy Pools waterfall (6320 m), Cuillin fog bank (8840 m) | 6.5 | 2.4 | 3.5 |
| 60 | [songkran](../frontend/e2e/race-world-songkran.spec.ts) | 3 → 1 | Songkran bucket (480 m), Khao San water jet (480 m), Bangkok tuk-tuk (1420 m) | 7.1 | 2.3 | 3.5 |
| 61 | [southbeach](../frontend/e2e/race-world-southbeach.spec.ts) | 3 → 1 | Ocean Drive cleaner (1340 m), Breakwater neon (2640 m), Lummus Park skater (4010 m) | 6.4 | 2.3 | 2.8 |
| 62 | [stampede](../frontend/e2e/race-world-stampede.spec.ts) | 3 → 1 | Stampede parade float (2230 m), Stampede chuckwagon team (4540 m), Stampede midway wheel (12650 m) | 6.4 | 2.4 | 2.7 |
| 63 | [stanleypark](../frontend/e2e/race-world-stanleypark.spec.ts) | 3 → 1 | Brockton sailboat (2040 m), Inlet freighter (3220 m), Siwash tidal wash (4480 m) | 6.5 | 4.7 | 3.1 |
| 64 | [stbernard](../frontend/e2e/race-world-stbernard.spec.ts) | 3 → 1 | St Bernard summit lake (12750 m), Hospice kennel dog (15510 m), Swiss border flag (17090 m) | 6.2 | 2.3 | 3.8 |
| 65 | [steppe](../frontend/e2e/race-world-steppe.spec.ts) | 3 → 1 | Steppe horse herd (6550 m), Ovoo khadag (9740 m), Mounted steppe herder (13420 m) | 6.3 | 2.3 | 3.4 |
| 66 | [stpatricks](../frontend/e2e/race-world-stpatricks.spec.ts) | 3 → 1 | Dublin pipe band (6580 m), Dublin parade puppet (8710 m), Dublin tricolour (120 m) | 6.7 | 2.3 | 3.8 |
| 67 | [strade](../frontend/e2e/race-world-strade.spec.ts) | 3 → 1 | Strade gravel bunch (4590 m), Strade tyre dust (4590 m), Strade tifosi (6370 m) | 6.4 | 2.4 | 3.6 |
| 68 | [strasbourg](../frontend/e2e/race-world-strasbourg.spec.ts) | 3 → 1 | Strasbourg vin chaud steam (3570 m), Strasbourg tree lights (7210 m), Strasbourg canal reflection (9870 m) | 6.5 | 2.4 | 3.0 |
| 69 | [suburbia](../frontend/e2e/race-world-suburbia.spec.ts) | 3 → 1 | Suburban lawn sprinkler (2460 m), Suburban newspaper delivery (3730 m), Suburban porch neighbour (4910 m) | 6.8 | 2.3 | 3.4 |
| 70 | [surfers](../frontend/e2e/race-world-surfers.spec.ts) | 3 → 1 | Gold Coast breaker (4420 m), Gold Coast patrol flag (9050 m), Gold Coast tram (12880 m) | 6.5 | 2.3 | 3.7 |
| 71 | [sydneyharbour](../frontend/e2e/race-world-sydneyharbour.spec.ts) | 3 → 1 | Sydney harbour ferry (120 m), Sydney midnight burst (6770 m), Sydney bridge cascade (9230 m) | 6.6 | 2.3 | 3.4 |
| 72 | [tahoe](../frontend/e2e/race-world-tahoe.spec.ts) | 3 → 1 | Sand Harbor ripples (3820 m), Zephyr Cove paddle (7180 m), Tahoe City mooring (15630 m) | 6.5 | 2.4 | 3.5 |
| 73 | [tamalpais](../frontend/e2e/race-world-tamalpais.spec.ts) | 3 → 1 | Marin club cyclist (2310 m), Marin inversion (4770 m), Stinson breaker (9420 m) | 8.2 | 3.4 | 4.0 |
| 74 | [teide](../frontend/e2e/race-world-teide.spec.ts) | 3 → 1 | Teide training cyclist (5310 m), Teide cloud sea (2780 m), Teide cable car (10480 m) | 7.5 | 2.5 | 5.1 |
| 75 | [telaviv](../frontend/e2e/race-world-telaviv.spec.ts) | 3 → 1 | Frishman volleyball (4250 m), Gordon marina hull (2080 m), Banana Beach wave (8360 m) | 7.3 | 2.8 | 3.0 |
| 76 | [tempelhof](../frontend/e2e/race-world-tempelhof.spec.ts) | 3 → 1 | Tempelhof kite canopy (4910 m), Allmende park runner (7160 m), Tempelhof windsock (12640 m) | 7.1 | 2.3 | 3.8 |
| 77 | [teotihuacan](../frontend/e2e/race-world-teotihuacan.spec.ts) | 3 → 1 | Teotihuacán balloon basket (12780 m), Teotihuacán stair visitor (8480 m), Teotihuacán hat vendor (17450 m) | 7.0 | 2.3 | 3.5 |
| 78 | [timessquare](../frontend/e2e/race-world-timessquare.spec.ts) | 3 → 1 | Times Square countdown (7220 m), Broadway confetti (8520 m), Duffy Square crowd breath (5190 m) | 8.1 | 3.9 | 5.3 |
| 79 | [toronto](../frontend/e2e/race-world-toronto.spec.ts) | 3 → 1 | Queens Quay streetcar (2630 m), Toronto Island ferry (9880 m), Waterfront trail jogger (140 m) | 6.5 | 2.3 | 4.0 |
| 80 | [tourmalet](../frontend/e2e/race-world-tourmalet.spec.ts) | 3 → 1 | Tourmalet devil (2170 m), Basque roadside flag (8640 m), La Mongie lift chair (140 m) | 6.6 | 2.4 | 3.4 |
| 81 | [tremola](../frontend/e2e/race-world-tremola.spec.ts) | 3 → 1 | Tremola PostAuto (8460 m), Tremola classic car (8360 m), Gotthard climbing cyclist (140 m) | 7.7 | 2.4 | 4.8 |
| 82 | [trollstigen](../frontend/e2e/race-world-trollstigen.spec.ts) | 3 → 1 | Trollstigen camper (7280 m), Stigfossen waterfall (4980 m), Trollstigen summit cloud (9450 m) | 7.0 | 2.3 | 3.6 |
| 83 | [tulips](../frontend/e2e/race-world-tulips.spec.ts) | 3 → 1 | Keukenhof sails (4170 m), Bollenstreek tulips (5890 m), Bollenstreek cyclist (7640 m) | 6.5 | 2.4 | 3.3 |
| 84 | [utrecht](../frontend/e2e/race-world-utrecht.spec.ts) | 3 → 1 | Utrecht cargo bicycle (12320 m), Utrecht tour boat (16780 m), Nieuwegracht paddler (16800 m) | 6.7 | 2.3 | 3.3 |
| 85 | [valais](../frontend/e2e/race-world-valais.spec.ts) | 3 → 1 | Valais PostBus (8920 m), Hérens grazing cow (6730 m), Hérens cowbell (6730 m) | 7.2 | 2.4 | 3.8 |
| 86 | [valparaiso](../frontend/e2e/race-world-valparaiso.spec.ts) | 3 → 1 | El Peral ascensor (10350 m), Valparaíso trolleybus (20140 m), Cerro Alegre dog (14820 m) | 6.6 | 2.4 | 3.6 |
| 87 | [vegas](../frontend/e2e/race-world-vegas.spec.ts) | 3 → 1 | Bellagio fountain jet (3840 m), Strip limousine (1860 m), High Roller pod (8810 m) | 6.7 | 2.4 | 3.9 |
| 88 | [veleta](../frontend/e2e/race-world-veleta.spec.ts) | 3 → 1 | Pradollano lift cabin (140 m), Veleta radio dish (15260 m), Veleta climbing cyclist (24980 m) | 7.1 | 2.4 | 4.0 |
| 89 | [velodrome](../frontend/e2e/race-world-velodrome.spec.ts) | 3 → 1 | pursuit rider (1580 m), infield roller (3140 m), lap bell (8510 m) | 7.6 | 2.8 | 3.2 |
| 90 | [venice](../frontend/e2e/race-world-venice.spec.ts) | 3 → 1 | Venice bowl skater (2640 m), boardwalk guitarist (3810 m), Pacific Park gondola (6770 m) | 6.6 | 2.4 | 3.6 |
| 91 | [ventoux](../frontend/e2e/race-world-ventoux.spec.ts) | 3 → 1 | Ventoux climber (140 m), mistral flag (4940 m), Ventoux summit supporter (8220 m) | 6.9 | 2.7 | 3.9 |
| 92 | [verona](../frontend/e2e/race-world-verona.spec.ts) | 3 → 1 | Torricelle lead rider (140 m), Adige current (11430 m), arena finish scarf (23970 m) | 7.9 | 2.8 | 4.0 |
| 93 | [victoria](../frontend/e2e/race-world-victoria.spec.ts) | 3 → 1 | Star Ferry (1720 m), red-sailed junk (5160 m), Symphony beam (9180 m) | 6.8 | 2.3 | 3.0 |
| 94 | [vienna](../frontend/e2e/race-world-vienna.spec.ts) | 3 → 1 | Vienna Ring tram (140 m), Athena fountain (2020 m), Stadtpark cyclist (4710 m) | 7.8 | 2.7 | 3.8 |
| 95 | [westminster](../frontend/e2e/race-world-westminster.spec.ts) | 3 → 1 | red double-decker (140 m), black London cab (2380 m), London Eye (4620 m) | 7.2 | 2.3 | 3.0 |
| 96 | [wicklow](../frontend/e2e/race-world-wicklow.spec.ts) | 3 → 1 | blackface sheep (6240 m), gap tricolour (10150 m), low cloud (8680 m) | 6.7 | 2.4 | 2.8 |
| 97 | [winnats](../frontend/e2e/race-world-winnats.spec.ts) | 3 → 1 | gorge sheep (6380 m), climbing cyclist (7060 m), moorland walker (9860 m) | 8.2 | 2.8 | 3.7 |
| 98 | [winterlude](../frontend/e2e/race-world-winterlude.spec.ts) | 3 → 1 | canal skater (140 m), festival pennant (4120 m), ice gallery lights (11340 m) | 6.4 | 2.3 | 2.9 |
| 99 | [yosemite](../frontend/e2e/race-world-yosemite.spec.ts) | 3 → 1 | park shuttle (140 m), Bridalveil ribbon (4820 m), Yosemite Falls (9640 m) | 6.3 | 2.4 | 2.7 |
| 100 | [zoncolan](../frontend/e2e/race-world-zoncolan.spec.ts) | 3 → 1 | Zoncolan climber (4910 m), pasture cow (10910 m), summit tricolour (12180 m) | 7.2 | 2.3 | 2.7 |
