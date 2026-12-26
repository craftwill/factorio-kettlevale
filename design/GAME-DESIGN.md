# Kettlevale: game design

You arrive in **Kettlevale**, a valley of abandoned kitchens. Nothing from the normal game is left: no plates, no belts, no circuits, no biters. Everything is grown, milled, churned, boiled or baked.

## What replaces what

| Normal Factorio | Kettlevale |
|---|---|
| Iron and copper plate | Hearth brick and copper sheet |
| Gear wheel | Crank |
| Electronic circuit | Kitchen timer |
| Engine unit | Mixer motor |
| Advanced circuit | Thermostat |
| Steel and concrete for the end | Fine china |
| Coal | Firewood, bran and spent grain |
| Belts, undergrounds, splitters | Canvas conveyor, underfloor conveyor, splitter |
| Inserters | Tongs arm, ladle arm, quick tongs arm |
| Assembling machine | Tinker's bench, then one machine per kitchen craft |
| Boiler and steam engine | Stove engine |
| Power poles | Power posts |
| Lab | Tasting table |
| Rocket silo | The Grand Banquet |

## The valley

- **loam**: Dark tilled earth, a little slower to walk on
- **meadow**: Short green grass
- **clover**: Meadow with clover and wild flowers
- **barley-grass**: Long dry golden grass
- **salt-flat**: Pale cracked salt pans
- **spring-shallows**: Clear knee-deep water
- **spring-deeps**: Deep blue-green water

- No enemies and no pollution. The pressure comes from appetite and waste, not from attacks.
- Trees and fallen timber give firewood.
- It never gets fully dark.

## Reading the production estimates

Each example assumes a steady supply of shared by-products such as bran, compost and skimmed milk. The machine counts cover processing. Add gatherers, pumps, transport and stove engines as needed. Firewood figures estimate fuel use before burning any scraps.

## Phase 1: Hearth and Grain

**Main goal: Country Loaf.** An abandoned valley full of old kitchens. Wild wheat still grows, and dented copper pots lie in the grass. You start with bare hands and end with a bakery that runs by itself.

**The problem to solve:** Two loops to learn: spare bran from the mill can fuel the ovens, and the sourdough starter has to feed itself before it feeds the dough.

### Buildings

| Building | Size | Power | What you see |
|---|---|---|---|
| Gatherer | 3x3 | 90 kW fuel | A wooden reel with copper teeth sweeps the ground in front of a collection bin. |
| Clay kiln | 2x2 | 90 kW fuel | A clay dome with an iron door and a glowing firebox. |
| Millstone | 3x3 | 75 kW fuel | A granite runner stone rolls round a stone bed while a wooden hopper shakes grain under it. |
| Kneading trough | 3x3 | 75 kW fuel | Two geared hooks knead dough in a wooden trough. |
| Brick oven | 3x3 | 120 kW fuel | A domed brick oven with an arched glowing mouth, loaves on the stone and a peel leaning beside it. |
| Tasting table | 3x3 | - | A round table set for one with a silver cloche, a candle and an open notebook. |
| Spring pump | 1x1 | - | A blue hand pump with a long lever, a curved spout and a wooden bucket. |
| Tinker's bench | 3x3 | 75 kW fuel | A workbench with a vice, a small hammer on a cam and shelves of cranks. |
| Market stall | 3x3 | - | A red and cream striped awning over crates of goods, with a swinging brass scale. |
| Brewing kettle | 3x3 | 90 kW fuel | A copper kettle on a brick hearth, with an open hood and a paddle in the wort. |
| Fermenting tub | 3x3 | - | A wide open oak tub, bound in copper, under a slowly heaving cap of cream foam. |
| Canvas conveyor | 1x1 | - | Floured canvas over wooden rollers between copper rails. |
| Underfloor conveyor | 1x1 | - | A wooden hatch that leads the canvas under the floor. |
| Conveyor splitter | 2x1 | - | A copper cover spans two canvas conveyors, with a brass gear on top. |
| Tongs arm | 1x1 | - | A brass arm that ends in a pair of kitchen tongs. |
| Ladle arm | 1x1 | - | A jointed wooden arm with a deep copper ladle reaches two tiles. |
| Produce crate | 1x1 | - | A slatted crate with a cloth lining. |
| Copper pipe | 1x1 | - | Polished copper pipe with brass collars. |
| Underfloor pipe | 1x1 | - | A copper pipe that dives through the floor. |

### Recipes

| Makes | From | Seconds | Where |
|---|---|---|---|
| 2 Plank | 1 Firewood | 0.5 | crafting |
| 1 Hearth brick | 2 Fieldstone | 3.2 | kiln |
| 1 Copper sheet | 1 Old copper pots | 3.2 | kiln |
| 1 Crank | 2 Copper sheet | 0.5 | crafting |
| 1 Kitchen timer | 1 Crank, 1 Copper sheet, 1 Plank | 1 | crafting |
| 4 Flour, 1 Bran | 4 Wheat sheaf | 4 | milling |
| 1 Sourdough starter | 5 Flour | 15 | crafting |
| 2 Sourdough starter | 1 Sourdough starter, 1 Flour, 10 Spring water | 6 | kneading |
| 4 Dough | 4 Flour, 1 Sourdough starter, 1 Rock salt, 20 Spring water | 6 | kneading |
| 1 Country Loaf | 2 Dough | 12 | baking |
| 4 Malt | 4 Wheat sheaf | 8 | baking |
| 60 Wort, 2 Spent grain | 4 Malt, 60 Spring water | 20 | brewing |
| 2 Clay jug | 1 Hearth brick | 3.2 | kiln |
| 6 Valley Ale | 60 Wort, 1 Sourdough starter, 6 Clay jug | 60 | fermenting |

**Country Loaf production at 30 per minute**

- Processing equipment includes 6 × Brick oven, 4 × Kneading trough, 2 × Millstone.
- Raw inputs per minute include 15.0 Rock salt, 450.0 Spring water, 75.0 Wheat sheaf.
- The line draws up to 0.0 MW and uses about 20 firewood per minute across all burners and engines.

## Phase 2: Dairy and Orchard

**Main goal: Orchard Tart.** Line shafts bring turning power. Cows eat the bran you used to burn, their compost feeds the orchard, and the prunings feed the fires.

**The problem to solve:** Fluids that split in two. A churn always gives cream and skimmed milk, but a tart needs twice as much cream. Cheese and the cows have to take what is left.

### Buildings

| Building | Size | Power | What you see |
|---|---|---|---|
| Stove engine | 3x3 | 900 kW output | A black iron kitchen range that boils a copper boiler and turns a spoked flywheel. |
| Powered gatherer | 3x3 | 120 kW | The gatherer in enamel and copper, with a double reel. |
| Dairy barn | 5x5 | 100 kW | Two cows feed in the fenced yard of a red barn. A copper pipe links the barn to a milk tank. |
| Barrel churn | 3x3 | 90 kW | A banded oak barrel turns end over end on an iron stand over a copper tray. |
| Cheese press | 3x3 | 90 kW | Two screw presses squeeze wheels of cheese on an oak board. A pail catches the whey. |
| Orchard plot | 5x5 | 40 kW | Four trees flank a stone water channel inside a square fence. |
| Pastry table | 3x3 | 100 kW | A marble table with a heavy rolling pin on rails, floured and set with tart rings. |
| Import store | 4x4 | 60 kW | A brick warehouse with green doors and a hoist above an open hatch. |
| Fruit press | 3x3 | 100 kW | A screw and handwheel drive a wooden plate into a slatted basket. Juice collects in a stone trough. |
| Barrel cellar | 5x5 | 30 kW | Five oak barrels sit in two rows under a stone arch cut into a grassy bank. |
| Pantry cupboard | 1x1 | - | A wooden cupboard with wire doors, jars and a loaf on top. |
| Copper vat | 3x3 | - | A round hammered copper vat with a sight glass. |
| Power post | 1x1 | - | A wooden post with copper fittings at both ends of its crossbar. |
| Lantern | 1x1 | 5 kW | A warm glass storm lantern on a hook. |
| Orchard samovar | 3x3 | 85 kW | A fluted copper urn, a blue teapot and a tap above a tea glass. |

### Recipes

| Makes | From | Seconds | Where |
|---|---|---|---|
| 1 Mixer motor | 2 Crank, 2 Copper sheet, 1 Kitchen timer | 5 | crafting |
| 60 Milk, 2 Compost | 2 Bran, 1 Wheat sheaf, 20 Spring water | 10 | dairy |
| 60 Milk, 2 Compost | 5 Wheat sheaf, 20 Spring water | 10 | dairy |
| 60 Milk, 2 Compost | 2 Bran, 25 Skimmed milk | 10 | dairy |
| 20 Cream, 20 Skimmed milk | 40 Milk | 4 | churning |
| 2 Butter | 20 Cream | 4 | churning |
| 2 Farm cheese | 20 Skimmed milk, 1 Rock salt | 16 | pressing |
| 8 Apples, 1 Firewood | 1 Compost, 60 Spring water | 30 | orchard |
| 2 Pastry | 3 Flour, 2 Butter | 4 | pastry |
| 2 Unbaked tart | 2 Pastry, 4 Apples, 1 Farm cheese | 8 | pastry |
| 1 Orchard Tart | 1 Unbaked tart | 14 | baking |
| 60 Milk, 2 Compost | 3 Spent grain, 20 Spring water | 10 | dairy |
| 40 Apple must, 1 Pomace | 5 Apples | 12 | fruit-pressing |
| 80 Young cider | 80 Apple must, 1 Sourdough starter | 60 | fermenting |
| 8 Cellar Cider | 80 Young cider, 8 Clay jug | 90 | ageing |
| 4 Rolled tea | 8 Wild tea leaves | 6 | pastry |
| 4 Green tea | 4 Wild tea leaves, 40 Spring water | 6 | steeping |
| 4 Black tea | 4 Rolled tea, 40 Spring water | 8 | steeping |
| 4 Apple tea | 4 Rolled tea, 40 Spring water, 2 Apples | 10 | steeping |
| 4 Milk tea | 4 Rolled tea, 40 Spring water, 20 Milk | 12 | steeping |

**Orchard Tart production at 30 per minute**

- Processing equipment includes 7 × Brick oven, 3 × Pastry table, 4 × Orchard plot, 2 × Cheese press, 1 × Millstone, 2 × Barrel churn, 2 × Dairy barn.
- Raw inputs per minute include 7.5 Rock salt, 650.0 Spring water, 55.0 Wheat sheaf.
- The line draws up to 1.02 MW and uses about 32 firewood per minute across all burners and engines.

**Use the spare skimmed milk.** At 30 tarts per minute, the churn splits 600 milk into 300 cream and 300 skimmed milk. The cheese presses use 150 skimmed milk. Run one of the two dairy barns on the remaining 150 skimmed milk and 12 bran per minute. Its six batches produce 360 milk. Supply the other barn with wheat, bran and water for the remaining 240 milk.

The raw input estimate above assumes both barns use wheat, bran and water. With the return pipe, the line needs 49 wheat, 530 spring water and 7.5 rock salt per minute. The barns still consume 20 bran per minute. Milling the pastry flour supplies 11.25 bran, so send another 8.75 from the bakery.

## Phase 3: The Confectionery

**Main goal: Praline Box.** Sugar beet, glasshouse cocoa and roasted hazelnuts. Copper pans, granite rollers and melted chocolate in pipes.

**The problem to solve:** Moulds that go round. Every four pralines leave one sticky mould to wash and send back. Too few and the table waits, too many and the return lane jams.

### Buildings

| Building | Size | Power | What you see |
|---|---|---|---|
| Sugar boiler | 3x3 | 180 kW | A paddle sweeps through bubbling syrup in a broad copper pan on a brick hearth. |
| Glasshouse | 5x5 | 200 kW | A glass roof shelters trees laden with pods. Hinged vents sit on both slopes. |
| Drum roaster | 3x3 | 180 kW | A perforated steel drum full of beans turns over blue flames, a round cooling tray in front. |
| Chocolate conche | 3x3 | 220 kW | Two granite rollers push glossy waves of chocolate round a copper-rimmed bowl. |
| Chocolatier's table | 3x3 | 150 kW | A curtain of chocolate falls over a row of pralines moving on a wire belt. |
| Copper still | 4x4 | 260 kW | A curved copper neck leads from the pot into a cooling coil. Clear spirit runs into a glass safe. |
| Marble conveyor | 1x1 | - | Pale slats between white rails with brass trim, twice as quick as canvas. |
| Marble underfloor conveyor | 1x1 | - | A mint green hatch with a brass edge and an iron ring. |
| Marble splitter | 2x1 | - | A mint green cover with brass trim and a gear over two lanes. |
| Quick tongs arm | 1x1 | Line power | A red enamel arm ends in a pair of steel tongs. |
| Lever espresso bar | 3x3 | 155 kW | An enamel bar with a bean hopper, pressure gauge and twin brass groups. |

### Recipes

| Makes | From | Seconds | Where |
|---|---|---|---|
| 1 Salt glass | 2 Rock salt | 6.4 | kiln |
| 1 Thermostat | 2 Kitchen timer, 1 Salt glass, 2 Copper sheet | 6 | crafting |
| 40 Beet syrup, 2 Beet pulp | 4 Sugar beet, 20 Spring water | 4 | boiling |
| 3 Sugar | 20 Beet syrup | 4 | boiling |
| 60 Milk, 2 Compost | 3 Beet pulp, 20 Spring water | 10 | dairy |
| 4 Caramel | 2 Sugar, 10 Cream, 1 Butter | 8 | boiling |
| 10 Hazelnuts, 1 Firewood | 1 Compost, 60 Spring water | 30 | orchard |
| 8 Cocoa pods | 1 Compost, 80 Spring water | 40 | glasshouse |
| 4 Roasted hazelnuts | 4 Hazelnuts | 8 | roasting |
| 4 Roasted cocoa | 2 Cocoa pods | 8 | roasting |
| 60 Melted chocolate | 4 Roasted cocoa, 2 Sugar, 30 Skimmed milk | 10 | conching |
| 4 Praline, 1 Sticky mould | 2 Caramel, 2 Roasted hazelnuts, 20 Melted chocolate, 1 Praline mould | 8 | chocolate-work |
| 1 Praline mould | 2 Copper sheet | 2 | crafting |
| 1 Praline mould | 1 Sticky mould, 10 Spring water | 4 | washing |
| 2 Gift box | 1 Plank, 1 Copper sheet | 1 | crafting |
| 1 Praline Box | 6 Praline, 1 Gift box | 10 | chocolate-work |
| 80 Beet wash | 40 Beet syrup, 40 Spring water, 1 Sourdough starter | 60 | fermenting |
| 15 Raw spirit, 15 Tails, 1 Compost | 80 Beet wash | 20 | distilling |
| 10 Raw spirit | 30 Tails | 20 | distilling |
| 2 Glass bottle | 1 Salt glass | 3.2 | kiln |
| 8 Beet Rum | 40 Raw spirit, 1 Caramel, 8 Glass bottle | 180 | ageing |
| 4 Washed beans | 8 Coffee cherries, 20 Spring water | 6 | washing |
| 4 Roasted coffee | 4 Washed beans | 8 | roasting |
| 4 Espresso | 4 Roasted coffee, 32 Spring water | 6 | espresso |
| 4 Milk coffee | 4 Roasted coffee, 32 Spring water, 24 Milk | 8 | espresso |
| 4 Mocha | 4 Roasted coffee, 32 Spring water, 20 Melted chocolate, 1 Sugar | 10 | espresso |
| 4 Caramel coffee | 4 Roasted coffee, 32 Spring water, 12 Cream, 2 Caramel | 12 | espresso |

**Praline Box production at 30 per minute**

- Processing equipment includes 11 × Chocolatier's table, 2 × Tinker's bench, 6 × Sugar boiler, 5 × Drum roaster, 3 × Chocolate conche, 6 × Barrel churn, 1 × Clay kiln, 5 × Orchard plot, 3 × Dairy barn, 3 × Glasshouse.
- Raw inputs per minute include 7.5 Firewood, 15.0 Old copper pots, 1840.0 Spring water, 50.0 Sugar beet, 15.0 Wheat sheaf.
- The line draws up to 5.93 MW and uses about 94 firewood per minute across all burners and engines.

Send 30 bran per minute from the bakery to the barns. If you feed them entirely on wheat, the line needs 75 wheat per minute in total. Set aside some copper for the first moulds and return each sticky mould to a churn for washing.

## Phase 4: The Grand Banquet

**Main goal: Banquet Cake.** Eggs, vanilla, cherries and very large mixers. Then one long table for the whole valley.

**The problem to solve:** Scale and surges. The cake uses every earlier chain at once, and four different menus end with coffee and tea.

### Buildings

| Building | Size | Power | What you see |
|---|---|---|---|
| Export store | 4x4 | 60 kW | A tiled roof and a striped awning shelter a ramp leading to a covered cart. |
| Hen house | 3x3 | 40 kW | Four hens gather around a blue coop with a ramp, a water dish and a nest of three eggs. |
| Grand mixer | 4x4 | 350 kW | A huge mint enamel stand mixer. Its whisk circles in a steel bowl of batter. |
| Tunnel oven | 5x5 | 600 kW | A long steel and enamel oven, trays gliding past a row of glowing windows. |
| Decorating table | 4x4 | 250 kW | A turning stand with a three-tier cake and three piping arms around it. |
| The Grand Banquet | 9x9 | 2000 kW | A U-shaped table with place settings, candles and strings of lanterns. It fills dish by dish. |
| Vineyard | 5x5 | 40 kW | Four rows of vines hang heavy with dark grapes on either side of a stone path. |
| Riddling rack | 4x4 | 120 kW | Two leaning oak boards full of dark bottles, neck down. A brass comb gives each row a quarter turn. |

### Recipes

| Makes | From | Seconds | Where |
|---|---|---|---|
| 5 Eggs | 3 Wheat sheaf, 10 Spring water | 15 | hens |
| 12 Cherries, 1 Firewood | 1 Compost, 60 Spring water | 30 | orchard |
| 5 Vanilla | 1 Compost, 80 Spring water | 40 | glasshouse |
| 2 Cherry jam | 4 Cherries, 2 Sugar | 8 | boiling |
| 80 Cake batter | 6 Flour, 4 Sugar, 4 Eggs, 2 Butter, 40 Skimmed milk | 8 | mixing |
| 2 Sponge cake | 40 Cake batter | 32 | sponge-baking |
| 40 Vanilla cream | 40 Cream, 1 Sugar, 1 Vanilla | 6 | mixing |
| 2 Fine china | 2 Hearth brick, 1 Salt glass, 1 Copper sheet | 8 | crafting |
| 1 Banquet Cake | 2 Sponge cake, 1 Cherry jam, 20 Vanilla cream, 20 Melted chocolate | 20 | decorating |
| 8 Grapes, 1 Firewood | 1 Compost, 60 Spring water | 40 | vineyard |
| 40 Grape must, 1 Pomace | 6 Grapes | 12 | fruit-pressing |
| 80 Still wine | 80 Grape must, 1 Sourdough starter | 60 | fermenting |
| 8 Cherry Chocolate Liqueur | 40 Raw spirit, 40 Melted chocolate, 8 Cherries, 8 Glass bottle | 240 | ageing |
| 6 Valley Sparkling | 80 Still wine, 20 Raw spirit, 3 Sugar, 1 Sourdough starter, 6 Glass bottle | 240 | riddling |
| 4 Cherry tea | 4 Rolled tea, 40 Spring water, 4 Cherries, 1 Sugar | 14 | steeping |
| 4 Vanilla blossom tea | 4 Rolled tea, 40 Spring water, 1 Vanilla, 2 Sugar, 2 Apples | 16 | steeping |
| 4 Vanilla cream coffee | 4 Roasted coffee, 32 Spring water, 20 Vanilla cream, 1 Sugar | 14 | espresso |
| 4 Stillhouse coffee | 4 Roasted coffee, 32 Spring water, 10 Raw spirit, 1 Butter, 2 Sugar | 16 | espresso |

**Banquet Cake production at 30 per minute**

- Processing equipment includes 10 × Decorating table, 4 × Tunnel oven, 7 × Sugar boiler, 4 × Grand mixer, 2 × Chocolate conche, 3 × Orchard plot, 4 × Glasshouse, 2 × Drum roaster, 2 × Millstone, 3 × Hen house, 4 × Barrel churn, 5 × Dairy barn.
- Raw inputs per minute include 1876.7 Spring water, 156.0 Wheat sheaf, 83.3 Sugar beet.
- The line draws up to 10.26 MW and uses about 166 firewood per minute across all burners and engines.

The barns need 60 bran per minute. The batter line produces 22.5, leaving 37.5 to bring from the bakery. Feeding the barns entirely on wheat raises the total to 276 wheat per minute.

## The cellar

Research Brewing with Country Loaves. Each later drink requires the previous one at the tasting table. All five return for the final research and again at the banquet. The estimates below count the first distillation only. Give the tails a second run in a still to recover more spirit.

For ten drinks per minute, bring 25 skimmed milk per minute to the liqueur line. The cider orchard needs about 1.6 compost per minute. The vineyard needs about 0.3 extra compost per minute after using the output from its still.

| Drink | From | Machines for 10 a minute | Raw per minute |
|---|---|---|---|
| Valley Ale | 60 Wort, 1 Sourdough starter, 6 Clay jug, 60 s | 2 Fermenting tub, 1 Brewing kettle, 1 Kneading trough, 2 Clay kiln, 1 Brick oven, 1 Millstone | 116.7 Spring water, 8.3 Wheat sheaf, 10.0 Fieldstone |
| Cellar Cider | 80 Young cider, 8 Clay jug, 90 s | 2 Barrel cellar, 2 Fermenting tub, 2 Clay kiln, 1 Fruit press, 1 Kneading trough, 1 Orchard plot, 1 Millstone | 106.2 Spring water, 10.0 Fieldstone, 1.2 Wheat sheaf |
| Beet Rum | 40 Raw spirit, 1 Caramel, 8 Glass bottle, 180 s | 4 Barrel cellar, 2 Copper still, 3 Sugar boiler, 2 Clay kiln, 4 Fermenting tub, 2 Barrel churn, 1 Kneading trough, 1 Dairy barn, 1 Millstone | 239.6 Spring water, 10.0 Rock salt, 13.8 Sugar beet, 3.5 Wheat sheaf |
| Cherry Chocolate Liqueur | 40 Raw spirit, 40 Melted chocolate, 8 Cherries, 8 Glass bottle, 240 s | 5 Barrel cellar, 2 Copper still, 1 Chocolate conche, 1 Orchard plot, 2 Clay kiln, 4 Fermenting tub, 1 Drum roaster, 2 Sugar boiler, 1 Kneading trough, 1 Glasshouse, 1 Millstone | 305.6 Spring water, 10.0 Rock salt, 14.4 Sugar beet, 3.3 Wheat sheaf |
| Valley Sparkling | 80 Still wine, 20 Raw spirit, 3 Sugar, 1 Sourdough starter, 6 Glass bottle, 240 s | 7 Riddling rack, 5 Fermenting tub, 1 Copper still, 2 Sugar boiler, 2 Clay kiln, 1 Fruit press, 1 Kneading trough, 2 Vineyard, 1 Millstone | 355.6 Spring water, 12.2 Sugar beet, 10.0 Rock salt, 5.6 Wheat sheaf |

## Coffee and tea

Tea grows east of the first kitchen. Use fresh leaves for green tea and roll the rest on a pastry table. The western crop gives coffee cherries. Wash them in a churn, roast the beans, then let the bar grind them for each shot. Water goes to the first inlet and the second takes milk, cream, chocolate or spirit. The fields have their own jump buttons.

A stack holds 150 tea leaves or 80 coffee cherries. Once you research the Import store, you can buy 20 tea leaves for 180 coins or 20 coffee cherries for 360 coins. Either order takes a minute.

| Cup | One batch of four | Walking boost |
|---|---|---|
| Green tea | 4 Wild tea leaves, 40 Spring water | +12% for 100 s |
| Black tea | 4 Rolled tea, 40 Spring water | +16% for 110 s |
| Apple tea | 4 Rolled tea, 40 Spring water, 2 Apples | +18% for 130 s |
| Milk tea | 4 Rolled tea, 40 Spring water, 20 Milk | +20% for 145 s |
| Cherry tea | 4 Rolled tea, 40 Spring water, 4 Cherries, 1 Sugar | +28% for 190 s |
| Vanilla blossom tea | 4 Rolled tea, 40 Spring water, 1 Vanilla, 2 Sugar, 2 Apples | +32% for 230 s |
| Espresso | 4 Roasted coffee, 32 Spring water | +32% for 55 s |
| Milk coffee | 4 Roasted coffee, 32 Spring water, 24 Milk | +28% for 100 s |
| Mocha | 4 Roasted coffee, 32 Spring water, 20 Melted chocolate, 1 Sugar | +33% for 120 s |
| Caramel coffee | 4 Roasted coffee, 32 Spring water, 12 Cream, 2 Caramel | +36% for 135 s |
| Vanilla cream coffee | 4 Roasted coffee, 32 Spring water, 20 Vanilla cream, 1 Sugar | +40% for 165 s |
| Stillhouse coffee | 4 Roasted coffee, 32 Spring water, 10 Raw spirit, 1 Butter, 2 Sugar | +42% for 180 s |

## The final goal

The Grand Banquet has four sittings of 15 courses, 20 seconds each. After the four menus, switch to Coffee and tea for five rounds of ten seconds each. The table fills up with your own dishes, and the last course wins the game.

| Sitting and rounds | One course |
|---|---|
| Bread, butter and cheese × 15 | 50 Country Loaf, 30 Farm cheese, 20 Butter, 20 Valley Ale, 10 Fine china |
| The tarts × 15 | 30 Orchard Tart, 10 Farm cheese, 20 Country Loaf, 20 Cellar Cider, 10 Fine china |
| The chocolates × 15 | 30 Praline Box, 10 Country Loaf, 5 Orchard Tart, 10 Beet Rum, 10 Fine china |
| The cake × 15 | 40 Banquet Cake, 10 Praline Box, 10 Valley Sparkling, 5 Cherry Chocolate Liqueur, 10 Fine china |
| Coffee and tea × 5 | 4 Vanilla cream coffee, 4 Stillhouse coffee, 4 Cherry tea, 4 Vanilla blossom tea |

## Research

The first four discoveries unlock automatically. For later research the cost is the number of each listed food or drink. In the repeatable harvest formula, L is the research level.

| Research | Cost | Foods | Needs | Gives |
|---|---|---|---|---|
| Copper sense | 0 |  | - | Bake ten copper sheets to learn how to build gatherers, millstones, conveyors and arms. |
| Something to knead | 0 |  | Copper sense | Mill ten flour to learn how to build a pump and a kneading trough. |
| Into the fire | 0 |  | Something to knead | Knead your first dough to learn how to build a brick oven. |
| A place at the table | 0 |  | Into the fire | Bake your first Country Loaf to learn how to build a tasting table. From then on, food is research. |
| Tinkering | 10 | Country Loaf | A place at the table | A bench that builds parts for you. |
| Under the floor | 10 | Country Loaf | A place at the table | Conveyors and pipes that run under the floor, and a splitter for conveyors. |
| Long reach | 15 | Country Loaf | Under the floor | A ladle arm picks up and drops off items two tiles away, reaching over the nearer row. |
| Strong hands | 15 | Country Loaf | Tinkering | Gather by hand 50% faster. |
| Market day | 20 | Country Loaf | Tinkering | Sell extra food, ingredients and leftovers to pay for your garden. |
| Line shafts | 40 | Country Loaf | Tinkering | A stove engine that burns fuel for line power, posts to carry it, and the mixer motor. |
| Powered gathering | 50 | Country Loaf | Line shafts | A gatherer that works twice as fast and runs on line power. |
| A proper pantry | 40 | Country Loaf | Line shafts | A bigger crate, and a vat for liquids. |
| Deep pockets | 40 | Country Loaf | A proper pantry | An apron with twenty more pockets. |
| Import store | 25 | Country Loaf, Valley Ale | Market day, Line shafts, Brewing | Buy raw ingredients with coins. Tea leaves cost three times as much as wheat and coffee cherries cost six times as much. More goods arrive with later research. |
| Dairy | 60 | Country Loaf | Line shafts | Feed cows bran, wheat and water for milk. Skim it for cream and feed spare skimmed milk back to the cows with bran. |
| Cheesemaking | 60 | Country Loaf | Dairy | Press skimmed milk and salt into farm cheese, which every tart needs. |
| Orchards | 60 | Country Loaf | Dairy | Trees turn compost and water into apples, and give some firewood. |
| Pastry making | 80 | Country Loaf | Cheesemaking, Orchards | Pastry from flour and butter, and the Orchard Tart, the second research food. |
| Keen palate | 80 | Country Loaf, Orchard Tart | Pastry making | Tasting tables work 25% faster. |
| Salt glass | 60 | Country Loaf, Orchard Tart | Pastry making | Bake rock salt into glass and build thermostats. The machines of the Confectionery need both. |
| Sugar boiling | 80 | Country Loaf, Orchard Tart | Pastry making | Boil sugar beets into syrup and sugar. The cows eat the pulp that is left. |
| Caramel | 80 | Country Loaf, Orchard Tart | Sugar boiling | Boil sugar, cream and butter into caramel for pralines. |
| Marble conveyors | 45 | Country Loaf, Orchard Tart, Cellar Cider | Salt glass, Under the floor, Cider making | Conveyors that are twice as fast, and a quick tongs arm to match. |
| Sure grip | 120 | Country Loaf, Orchard Tart | Marble conveyors | Arms carry one more item at a time. |
| Glasshouses | 100 | Country Loaf, Orchard Tart | Salt glass | A glasshouse that grows cocoa pods from compost and water. |
| Roasting | 100 | Country Loaf, Orchard Tart | Glasshouses | A roaster for cocoa and hazelnuts, and hazelnut trees for your orchards. |
| Conching | 120 | Country Loaf, Orchard Tart | Roasting, Sugar boiling | A machine that rolls cocoa, sugar and skimmed milk into melted chocolate. |
| Chocolate work | 150 | Country Loaf, Orchard Tart | Conching, Caramel | Pralines and the Praline Box, the third research food. Craft copper moulds and gift boxes by hand or at a bench. Wash sticky moulds in a barrel churn. |
| Refined palate | 150 | Country Loaf, Orchard Tart, Praline Box | Chocolate work, Keen palate | Tasting tables work 50% faster. |
| Export store | 100 | Country Loaf, Orchard Tart, Praline Box | Import store, Chocolate work | Sell finished food in crates of 50 for a better price. |
| Full trays | 145 | Country Loaf, Orchard Tart, Praline Box, Beet Rum | Sure grip, Chocolate work, Distilling | Arms carry another item at a time. |
| Cherries and jam | 120 | Country Loaf, Orchard Tart, Praline Box | Chocolate work | Cherry trees for your orchards, and cherry jam from the sugar boiler. |
| Fine china | 120 | Country Loaf, Orchard Tart, Praline Box | Chocolate work | Plates for the decorating table and for every course of the banquet. |
| Grand mixing | 200 | Country Loaf, Orchard Tart, Praline Box | Chocolate work | Hens that lay eggs, and a large mixer for cake batter. |
| Vanilla | 120 | Country Loaf, Orchard Tart, Praline Box | Grand mixing | Vanilla from the glasshouse, and vanilla cream from the grand mixer. |
| Tunnel baking | 200 | Country Loaf, Orchard Tart, Praline Box | Grand mixing | An oven four times as fast as brick, and the only one that bakes sponge cake. |
| Cake decorating | 165 | Country Loaf, Orchard Tart, Praline Box, Cherry Chocolate Liqueur | Tunnel baking, Vanilla, Cherries and jam, Fine china, Cherry Chocolate Liqueur | Serve liqueur at the tasting table to learn how to decorate the Banquet Cake. |
| The Grand Banquet | 140 | Country Loaf, Orchard Tart, Praline Box, Banquet Cake, Valley Ale, Cellar Cider, Beet Rum, Cherry Chocolate Liqueur, Valley Sparkling | Cake decorating, Wine growing, After-dinner service | Taste four dishes and all five cellar drinks. Serve four sittings in any order, then finish with five rounds of coffee and tea. |
| Brewing | 30 | Country Loaf | Tinkering | Toast wheat into malt, boil it in a kettle and let your sourdough starter turn it into Valley Ale. |
| Good company | 40 | Country Loaf, Valley Ale | Brewing | A song on the way: you walk 10% faster. |
| Spent grain for the cows | 10 | Country Loaf, Valley Ale | Brewing, Dairy | Cows like what the brewing kettle leaves behind. |
| Cider making | 80 | Country Loaf, Orchard Tart, Valley Ale | Pastry making, Brewing | Press apples, ferment the juice and let it rest in oak. Cellar Cider takes three machines and patience. |
| Merry hands | 80 | Country Loaf, Orchard Tart, Cellar Cider | Cider making | You craft 50% faster by hand. |
| Distilling | 120 | Country Loaf, Orchard Tart, Cellar Cider | Caramel, Salt glass, Cider making | A copper still splits fermented beet syrup into raw spirit and weak tails, and the tails run through a still once more. Bake bottles from salt glass and age raw spirit with caramel for three minutes to make Beet Rum. |
| A toast to the cooks | 100 | Country Loaf, Orchard Tart, Praline Box, Beet Rum | Distilling, Chocolate work | Tasting tables get 20% more out of every meal. |
| Cherry Chocolate Liqueur | 150 | Country Loaf, Orchard Tart, Praline Box, Beet Rum | Distilling, Cherries and jam | Raw spirit, melted chocolate and cherries, left together in the barrel cellar. |
| Wine growing | 120 | Country Loaf, Orchard Tart, Praline Box, Cherry Chocolate Liqueur | Cherry Chocolate Liqueur | Grapes, still wine, a dose of raw spirit and a second ferment inside the bottle. Valley Sparkling is the hardest drink to make. |
| The grand toast | 60 | Country Loaf, Orchard Tart, Praline Box, Banquet Cake, Cherry Chocolate Liqueur, Valley Sparkling | A toast to the cooks, Cherry Chocolate Liqueur, Wine growing, Cake decorating | Glasses up: arms carry two more items at a time, just in time for the banquet. |
| Generous harvest | 300*1.5^(L-1) | Country Loaf, Orchard Tart, Praline Box, Banquet Cake | Cake decorating | Gatherers bring in 10% more. Can be repeated. |
| Orchard tea | 18 | Country Loaf | Pastry making | Follow the green leaf east. Steep fresh leaves straight away or roll them on a pastry table for black tea. |
| Tea break | 20 | Green tea, Black tea | Orchard tea | Unlock apple tea and milk tea. Gather by hand 25% faster. |
| Travelling basket | 20 | Apple tea, Milk tea | Tea break | Carry ten extra stacks on a gathering trip. |
| Coffee roasting | 24 | Orchard Tart | Roasting, Travelling basket | Follow the red coffee cherries west. Wash them in a churn, roast the beans and pull a shot at the bar. |
| The barista | 24 | Espresso, Milk coffee | Coffee roasting, Conching, Caramel | Add chocolate or caramel to coffee and craft 25% faster by hand. |
| Coffee break | 28 | Mocha, Caramel coffee | The barista | Tongs and ladles pick up one more item. |
| Evening tea | 16 | Apple tea, Milk tea | Travelling basket, Cherries and jam, Vanilla | Steep cherries or vanilla with rolled tea for the closing round. |
| Stillhouse coffees | 16 | Mocha, Caramel coffee | Coffee break, Distilling, Vanilla | Finish coffee with vanilla cream or a measure of spirit and a pat of butter. |
| After-dinner service | 28 | Vanilla cream coffee, Stillhouse coffee, Cherry tea, Vanilla blossom tea | Evening tea, Stillhouse coffees | Carry ten extra stacks to the banquet and save twenty of each cup for the last round. |

## Wild fruit

Each wild apple tree gives two apples and three firewood once. Eat one to walk 10% faster for 30 seconds. Another apple restarts the timer. Raw fruit does not count as a dish or as orchard production when picked. The garden apple tree returns only the decoration. Grow a steady supply in an orchard plot.

## Market and stores

Sell extra food, ingredients and leftovers. The stall does not buy anything gathered directly from the wild. Mill wheat into flour and bran, or press apples for cider. Coins can buy raw ingredients. Imports take a minute per batch. For ingredients the stall also buys, importing costs ten times the stall price per item. Coins also buy decorations for the garden: flower bed (10), pumpkin patch (15), garden apple tree (25), old stone oven (60), garden path (10).

| Food | Stall pays | Import costs |
|---|---|---|
| Flour | 7 for 20 | - |
| Bran | 8 for 50 | - |
| Country Loaf | 8 for 5 | - |
| Butter | 9 for 20 | - |
| Farm cheese | 5 for 10 | - |
| Orchard Tart | 11 for 5 | - |
| Sugar | 6 for 20 | - |
| Caramel | 9 for 20 | - |
| Hazelnuts | 7 for 50 | 14 for 10 |
| Praline | 6 for 10 | - |
| Praline Box | 8 for 2 | - |
| Eggs | 6 for 20 | - |
| Cherries | 5 for 50 | - |
| Cherry jam | 6 for 10 | - |
| Banquet Cake | 7 for 1 | - |
| Compost | 8 for 50 | - |
| Beet pulp | 6 for 50 | - |
| Valley Ale | 6 for 5 | - |
| Cellar Cider | 7 for 5 | - |
| Beet Rum | 6 for 2 | - |
| Cherry Chocolate Liqueur | 7 for 2 | - |
| Valley Sparkling | 8 for 2 | - |
| Grapes | 10 for 50 | - |
| Spent grain | 6 for 50 | - |
| Pomace | 6 for 50 | - |
| Green tea | 7 for 20 | - |
| Black tea | 7 for 10 | - |
| Apple tea | 8 for 10 | - |
| Milk tea | 9 for 10 | - |
| Cherry tea | 10 for 10 | - |
| Vanilla blossom tea | 6 for 5 | - |
| Espresso | 8 for 10 | - |
| Milk coffee | 9 for 10 | - |
| Mocha | 5 for 5 | - |
| Caramel coffee | 6 for 5 | - |
| Vanilla cream coffee | 6 for 5 | - |
| Stillhouse coffee | 10 for 5 | - |
| Wheat sheaf | - | 60 for 20 |
| Rock salt | - | 60 for 20 |
| Fieldstone | - | 60 for 20 |
| Firewood | - | 60 for 20 |
| Apples | - | 16 for 10 |
| Sugar beet | - | 60 for 20 |
| Cocoa pods | - | 18 for 8 |
| Wild tea leaves | - | 180 for 20 |
| Coffee cherries | - | 360 for 20 |

## Research line check

Every research is checked using just its ancestors, the starting recipes and harvestable resources. New research foods and drinks used in recipes or at service must appear here or one step back. Parts, ordinary ingredients and fluids cannot go in a tasting table. Their availability is checked with the same recipe graph. Selling and importing are optional outlets.

| Research | Route | Tasting or discovery | Direct prerequisites | Research items needed by new recipes or service |
|---|---|---|---|---|
| Copper sense | Main | 10 Copper sheet | — | — |
| Something to knead | Main | 10 Flour | Copper sense | — |
| Into the fire | Main | 4 Dough | Something to knead | — |
| A place at the table | Main | 1 Country Loaf | Into the fire | — |
| Tinkering | Main | Country Loaf | A place at the table | — |
| Under the floor | Extra | Country Loaf | A place at the table | — |
| Long reach | Extra | Country Loaf | Under the floor | — |
| Strong hands | Extra | Country Loaf | Tinkering | — |
| Market day | Extra | Country Loaf | Tinkering | — |
| Line shafts | Main | Country Loaf | Tinkering | — |
| Powered gathering | Extra | Country Loaf | Line shafts | — |
| A proper pantry | Extra | Country Loaf | Line shafts | — |
| Deep pockets | Extra | Country Loaf | A proper pantry | — |
| Import store | Extra | Country Loaf, Valley Ale | Market day, Line shafts, Brewing | — |
| Dairy | Main | Country Loaf | Line shafts | — |
| Cheesemaking | Main | Country Loaf | Dairy | — |
| Orchards | Main | Country Loaf | Dairy | — |
| Pastry making | Main | Country Loaf | Cheesemaking, Orchards | — |
| Keen palate | Extra | Country Loaf, Orchard Tart | Pastry making | — |
| Salt glass | Main | Country Loaf, Orchard Tart | Pastry making | — |
| Sugar boiling | Main | Country Loaf, Orchard Tart | Pastry making | — |
| Caramel | Main | Country Loaf, Orchard Tart | Sugar boiling | — |
| Marble conveyors | Extra | Country Loaf, Orchard Tart, Cellar Cider | Salt glass, Under the floor, Cider making | — |
| Sure grip | Extra | Country Loaf, Orchard Tart | Marble conveyors | — |
| Glasshouses | Main | Country Loaf, Orchard Tart | Salt glass | — |
| Roasting | Main | Country Loaf, Orchard Tart | Glasshouses | — |
| Conching | Main | Country Loaf, Orchard Tart | Roasting, Sugar boiling | — |
| Chocolate work | Main | Country Loaf, Orchard Tart | Conching, Caramel | — |
| Refined palate | Extra | Country Loaf, Orchard Tart, Praline Box | Chocolate work, Keen palate | — |
| Export store | Extra | Country Loaf, Orchard Tart, Praline Box | Import store, Chocolate work | — |
| Full trays | Extra | Country Loaf, Orchard Tart, Praline Box, Beet Rum | Sure grip, Chocolate work, Distilling | — |
| Cherries and jam | Main | Country Loaf, Orchard Tart, Praline Box | Chocolate work | — |
| Fine china | Main | Country Loaf, Orchard Tart, Praline Box | Chocolate work | — |
| Grand mixing | Main | Country Loaf, Orchard Tart, Praline Box | Chocolate work | — |
| Vanilla | Main | Country Loaf, Orchard Tart, Praline Box | Grand mixing | — |
| Tunnel baking | Main | Country Loaf, Orchard Tart, Praline Box | Grand mixing | — |
| Cake decorating | Main | Country Loaf, Orchard Tart, Praline Box, Cherry Chocolate Liqueur | Tunnel baking, Vanilla, Cherries and jam, Fine china, Cherry Chocolate Liqueur | — |
| The Grand Banquet | Main | Country Loaf, Orchard Tart, Praline Box, Banquet Cake, Valley Ale, Cellar Cider, Beet Rum, Cherry Chocolate Liqueur, Valley Sparkling | Cake decorating, Wine growing, After-dinner service | Banquet Cake, Beet Rum, Vanilla blossom tea, Cellar Cider, Cherry Chocolate Liqueur, Cherry tea, Country Loaf, Orchard Tart, Praline Box, Stillhouse coffee, Valley Ale, Valley Sparkling, Vanilla cream coffee |
| Brewing | Main | Country Loaf | Tinkering | — |
| Good company | Extra | Country Loaf, Valley Ale | Brewing | — |
| Spent grain for the cows | Extra | Country Loaf, Valley Ale | Brewing, Dairy | — |
| Cider making | Main | Country Loaf, Orchard Tart, Valley Ale | Pastry making, Brewing | — |
| Merry hands | Extra | Country Loaf, Orchard Tart, Cellar Cider | Cider making | — |
| Distilling | Main | Country Loaf, Orchard Tart, Cellar Cider | Caramel, Salt glass, Cider making | — |
| A toast to the cooks | Extra | Country Loaf, Orchard Tart, Praline Box, Beet Rum | Distilling, Chocolate work | — |
| Cherry Chocolate Liqueur | Main | Country Loaf, Orchard Tart, Praline Box, Beet Rum | Distilling, Cherries and jam | — |
| Wine growing | Main | Country Loaf, Orchard Tart, Praline Box, Cherry Chocolate Liqueur | Cherry Chocolate Liqueur | — |
| The grand toast | Extra | Country Loaf, Orchard Tart, Praline Box, Banquet Cake, Cherry Chocolate Liqueur, Valley Sparkling | A toast to the cooks, Cherry Chocolate Liqueur, Wine growing, Cake decorating | — |
| Generous harvest | Extra | Country Loaf, Orchard Tart, Praline Box, Banquet Cake | Cake decorating | — |
| Orchard tea | Main | Country Loaf | Pastry making | — |
| Tea break | Main | Green tea, Black tea | Orchard tea | — |
| Travelling basket | Main | Apple tea, Milk tea | Tea break | — |
| Coffee roasting | Main | Orchard Tart | Roasting, Travelling basket | — |
| The barista | Main | Espresso, Milk coffee | Coffee roasting, Conching, Caramel | — |
| Coffee break | Main | Mocha, Caramel coffee | The barista | — |
| Evening tea | Main | Apple tea, Milk tea | Travelling basket, Cherries and jam, Vanilla | — |
| Stillhouse coffees | Main | Mocha, Caramel coffee | Coffee break, Distilling, Vanilla | — |
| After-dinner service | Main | Vanilla cream coffee, Stillhouse coffee, Cherry tea, Vanilla blossom tea | Evening tea, Stillhouse coffees | — |

### What to make

Quantities assume no productivity bonus, sales, drinking or repeatable research. The stock grid tracks the service column alone. A completed technology on an existing farm costs nothing again.

| Line | Required research | Service | Combined | Other finite research |
|---|---:|---:|---:|---:|
| Country Loaf | 2583 | 1200 | 3783 | 1145 |
| Orchard Tart | 2249 | 525 | 2774 | 880 |
| Praline Box | 1335 | 600 | 1935 | 555 |
| Banquet Cake | 140 | 600 | 740 | 60 |
| Valley Ale | 220 | 300 | 520 | 75 |
| Cellar Cider | 260 | 300 | 560 | 125 |
| Beet Rum | 290 | 150 | 440 | 245 |
| Cherry Chocolate Liqueur | 425 | 75 | 500 | 60 |
| Valley Sparkling | 140 | 150 | 290 | 60 |
| Green tea | 20 | 0 | 20 | 0 |
| Black tea | 20 | 0 | 20 | 0 |
| Apple tea | 36 | 0 | 36 | 0 |
| Milk tea | 36 | 0 | 36 | 0 |
| Cherry tea | 28 | 20 | 48 | 0 |
| Vanilla blossom tea | 28 | 20 | 48 | 0 |
| Espresso | 24 | 0 | 24 | 0 |
| Milk coffee | 24 | 0 | 24 | 0 |
| Mocha | 44 | 0 | 44 | 0 |
| Caramel coffee | 44 | 0 | 44 | 0 |
| Vanilla cream coffee | 28 | 20 | 48 | 0 |
| Stillhouse coffee | 28 | 20 | 48 | 0 |
