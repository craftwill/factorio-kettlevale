"""Kettlevale, the whole game as data. Everything else (mod, checks, art list, page, document) reads design/design.json.
design.py            writes design/design.json, design/GAME-DESIGN.md and mod/kettlevale/prototypes/design.lua
Amounts are per craft, t is seconds at crafting speed 1. Fluids are in FLUIDS, everything else is an item."""
import json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHASES=[
 dict(n=1,id='hearth',name='Hearth and Grain',goal='country-loaf',color='#d9973f',
  story='An abandoned valley full of old kitchens. Wild wheat still grows, and dented copper pots lie in the grass. You start with bare hands and end with a bakery that runs by itself.',
  problem='Two loops to learn: spare bran from the mill can fuel the ovens, and the sourdough starter has to feed itself before it feeds the dough.'),
 dict(n=2,id='dairy',name='Dairy and Orchard',goal='orchard-tart',color='#c8553d',
  story='Line shafts bring turning power. Cows eat the bran you used to burn, their compost feeds the orchard, and the prunings feed the fires.',
  problem='Fluids that split in two. A churn always gives cream and skimmed milk, but a tart needs twice as much cream. Cheese and the cows have to take what is left.'),
 dict(n=3,id='confectionery',name='The Confectionery',goal='praline-box',color='#7a4427',
  story='Sugar beet, glasshouse cocoa and roasted hazelnuts. Copper pans, granite rollers and melted chocolate in pipes.',
  problem='Moulds that go round. Every four pralines leave one sticky mould to wash and send back. Too few and the table waits, too many and the return lane jams.'),
 dict(n=4,id='banquet',name='The Grand Banquet',goal='banquet-cake',color='#b8862b',
  story='Eggs, vanilla, cherries and very large mixers. Then one long table for the whole valley.',
  problem='Scale and surges. The cake uses every earlier chain at once, and four different menus end with coffee and tea.')]
FLUIDS={ # name, colour, flow colour, phase
 'spring-water':('Spring water','#7fb6c9',1),'wort':('Wort','#a8672a',1),'apple-must':('Apple must','#d6a03c',2),'young-cider':('Young cider','#e6b84f',2),'milk':('Milk','#f7f1e2',2),'cream':('Cream','#fbe9bf',2),'skimmed-milk':('Skimmed milk','#dfe7ea',2),
 'beet-syrup':('Beet syrup','#c9812b',3),'chocolate':('Melted chocolate','#4a2413',3),'beet-wash':('Beet wash','#b9853f',3),'raw-spirit':('Raw spirit','#e4ecec',3),'tails':('Tails','#cfd2c2',3),'grape-must':('Grape must','#9a4a63',4),'base-wine':('Still wine','#ecd98a',4),
 'cake-batter':('Cake batter','#f0cf83',4),'vanilla-cream':('Vanilla cream','#fdf0cd',4)}
I={} # id: name, group, stack, phase, what the icon shows
def i(id,name,group,stack,phase,look,**k): I[id]=dict(name=name,group=group,stack=stack,phase=phase,look=look,**k)
# raw
i('wheat','Wheat sheaf','raw',100,1,'A tied sheaf of golden ears')
i('salt','Rock salt','raw',100,1,'Pink and white salt crystals')
i('fieldstone','Fieldstone','raw',50,1,'Three rounded grey stones with moss')
i('old-kitchenware','Old copper pots','raw',50,1,'A dented copper pot with a bent ladle')
i('firewood','Firewood','raw',100,1,'Split logs with pale heartwood',fuel=4.0)
i('sugar-beet','Sugar beet','raw',100,3,'A pale fat root with green leaves')
# parts
i('plank','Plank','parts',100,1,'Two sawn boards',fuel=1.5)
i('hearth-brick','Hearth brick','parts',100,1,'Stacked red bricks with worn corners')
i('copper-sheet','Copper sheet','parts',100,1,'Two hammered copper sheets')
i('crank','Crank','parts',100,1,'A copper gear with a wooden handle')
i('kitchen-timer','Kitchen timer','parts',200,1,'A round wind-up timer with a dial')
i('mixer-motor','Mixer motor','parts',50,2,'A cream enamel motor with a copper shaft')
i('salt-glass','Salt glass','parts',100,3,'Clear thick panes with a green edge')
i('thermostat','Thermostat','parts',200,3,'A brass dial thermometer')
i('fine-china','Fine china','parts',100,4,'White plates with a gold rim')
i('praline-mould','Praline mould','parts',50,3,'A clean copper tray with six hollows')
i('used-mould','Sticky mould','parts',50,3,'The same tray smeared with chocolate')
i('gift-box','Gift box','parts',100,3,'A cream box with a red ribbon')
# food
i('flour','Flour','food',100,1,'An open paper sack of flour')
i('bran','Bran','food',100,1,'A small heap of brown flakes',fuel=1.5)
i('levain','Sourdough starter','food',50,1,'A jar of bubbling starter')
i('dough','Dough','food',50,1,'A smooth floured ball of dough')
i('country-loaf','Country Loaf','course',200,1,'A round scored loaf with a dark crust')
i('compost','Compost','food',50,2,'Dark crumbly soil with a sprout',fuel=1.0)
i('butter','Butter','food',50,2,'A yellow block with two slices cut')
i('cheese','Farm cheese','food',100,2,'A wheel with one wedge cut out')
i('apple','Apples','food',50,2,'Two red apples with a leaf')
i('pastry','Pastry','food',50,2,'A folded sheet of layered pastry')
i('raw-tart','Unbaked tart','food',50,2,'A pale tart with raw apple slices')
i('orchard-tart','Orchard Tart','course',200,2,'A glazed apple tart with a browned rim')
i('beet-pulp','Beet pulp','food',100,3,'Pale shredded beet',fuel=1.0)
i('sugar','Sugar','food',100,3,'White cubes and loose crystals')
i('caramel','Caramel','food',100,3,'Glossy amber squares')
i('hazelnut','Hazelnuts','food',100,3,'Three round nuts in their shells')
i('roasted-hazelnut','Roasted hazelnuts','food',100,3,'Peeled golden nuts')
i('cocoa-pod','Cocoa pods','food',50,3,'A ridged orange pod, one half open')
i('roasted-cocoa','Roasted cocoa','food',100,3,'Dark shiny beans')
i('praline','Praline','food',100,3,'Two chocolates with a drizzle and a nut')
i('praline-box','Praline Box','course',200,3,'An open box of six chocolates')
i('egg','Eggs','food',50,4,'Three brown and white eggs')
i('cherry','Cherries','food',100,4,'A pair of dark cherries on a stem')
i('vanilla','Vanilla','food',100,4,'Two black pods and a white flower')
i('cherry-jam','Cherry jam','food',50,4,'A jar with a cloth lid')
i('sponge','Sponge cake','food',50,4,'Two golden round layers')
i('banquet-cake','Banquet Cake','course',200,4,'A three-tier cake with cream, cherries and chocolate drips')
# the cellar: five drinks, each with more steps than the one before
i('malt','Malt','food',100,1,'A scoop of toasted sprouted grain')
i('draff','Spent grain','food',100,1,'A wet steaming heap of brewed husks',fuel=1.0)
i('clay-jug','Clay jug','parts',100,1,'A salt-glazed jug with a handle')
i('valley-ale','Valley Ale','drink',200,1,'A clay mug of amber ale with a thick head of foam')
i('pomace','Pomace','food',100,2,'A pressed cake of fruit skins',fuel=1.0)
i('cellar-cider','Cellar Cider','drink',200,2,'A stoneware jug and a glass of golden cider, half an apple beside it')
i('glass-bottle','Glass bottle','parts',100,3,'An empty dark green bottle')
i('beet-rum','Beet Rum','drink',200,3,'A squat bottle of dark rum with a wax seal')
i('grape','Grapes','food',50,4,'A heavy bunch of dark grapes with bloom and one leaf')
i('cherry-liqueur','Cherry Chocolate Liqueur','drink',200,4,'A cut-glass decanter of dark red liqueur, two cherries at its foot')
i('valley-sparkling','Valley Sparkling','drink',200,4,'A gold-necked green bottle and a tall glass full of fine bubbles')
i('coin','Market coin','trade',1000,1,'Three stamped gold coins with a wheat ear')

M={} # buildings
def m(id,name,size,phase,kind,look,**k): M[id]=dict(name=name,size=size,phase=phase,kind=kind,look=look,**k)
# kind: drill lab oven(assembler) kiln(furnace) sell(furnace) generator pole lamp tank pump belt under splitter arm crate pipe pipeunder
m('gatherer','Gatherer',3,1,'drill','A wooden reel with copper teeth sweeps the ground in front of a collection bin.',kw=90,power='burn',speed=.5,moves='The reel turns, the rakes dip into the ground and lift')
m('kiln','Clay kiln',2,1,'kiln','A clay dome with an iron door and a glowing firebox.',kw=90,power='burn',speed=1,cats=['kiln'],moves='The firebox glows and smoke rises from the top')
m('millstone','Millstone',3,1,'oven','A granite runner stone rolls round a stone bed while a wooden hopper shakes grain under it.',kw=75,power='burn',speed=1,cats=['milling'],moves='The runner stone turns and the hopper shakes')
m('kneader','Kneading trough',3,1,'oven','Two geared hooks knead dough in a wooden trough.',kw=75,power='burn',speed=1,cats=['kneading'],fluid_in=1,moves='The hooks turn and the dough folds around them')
m('brick-oven','Brick oven',3,1,'oven','A domed brick oven with an arched glowing mouth, loaves on the stone and a peel leaning beside it.',kw=120,power='burn',speed=1,cats=['baking'],moves='Fire moves behind the loaves, smoke leaves the chimney')
m('tasting-table','Tasting table',3,1,'lab','A round table set for one with a silver cloche, a candle and an open notebook.',power='free',speed=1,moves='The cloche lifts to reveal a loaf and the candle flickers')
m('spring-pump','Spring pump',1,1,'pump','A blue hand pump with a long lever, a curved spout and a wooden bucket.',rate=1200)
m('tinkers-bench','Tinker\'s bench',3,1,'oven','A workbench with a vice, a small hammer on a cam and shelves of cranks.',kw=75,power='burn',speed=.75,cats=['crafting'],moves='The cam lifts the hammer and drops it on the copper')
m('market-stall','Market stall',3,1,'sell','A red and cream striped awning over crates of goods, with a swinging brass scale.',kw=5,power='free',speed=1,cats=['selling'],moves='The scale tips and the awning edge moves in the wind')
m('range-engine','Stove engine',3,2,'generator','A black iron kitchen range that boils a copper boiler and turns a spoked flywheel.',kw=900,power='burn',moves='The flywheel turns, the piston rod follows it, fire shows behind the grate')
m('powered-gatherer','Powered gatherer',3,2,'drill','The gatherer in enamel and copper, with a double reel.',kw=120,power='line',speed=1,moves='Two reels turn against each other')
m('dairy-barn','Dairy barn',5,2,'oven','Two cows feed in the fenced yard of a red barn. A copper pipe links the barn to a milk tank.',kw=100,power='line',speed=1,cats=['dairy'],fluid_in=1,fluid_out=1,moves='The cows chew and flick their ears, milk pulses in the glass')
m('churn','Barrel churn',3,2,'oven','A banded oak barrel turns end over end on an iron stand over a copper tray.',kw=90,power='line',speed=1,cats=['churning','washing'],fluid_in=1,fluid_out=2,moves='The barrel turns end over end')
m('cheese-press','Cheese press',3,2,'oven','Two screw presses squeeze wheels of cheese on an oak board. A pail catches the whey.',kw=90,power='line',speed=1,cats=['pressing'],fluid_in=1,moves='The screws wind down and up, whey drips')
m('orchard','Orchard plot',5,2,'oven','Four trees flank a stone water channel inside a square fence.',kw=40,power='line',speed=1,cats=['orchard'],fluid_in=1,moves='Branches and fruit sway over the channel')
m('pastry-table','Pastry table',3,2,'oven','A marble table with a heavy rolling pin on rails, floured and set with tart rings.',kw=100,power='line',speed=1,cats=['pastry'],moves='The pin rolls from end to end over the pastry')
m('sugar-boiler','Sugar boiler',3,3,'oven','A paddle sweeps through bubbling syrup in a broad copper pan on a brick hearth.',kw=180,power='line',speed=1,cats=['boiling'],fluid_in=1,fluid_out=1,moves='The paddle turns through the syrup and bubbles burst')
m('glasshouse','Glasshouse',5,3,'oven','A glass roof shelters trees laden with pods. Hinged vents sit on both slopes.',kw=200,power='line',speed=1,cats=['glasshouse'],fluid_in=1,moves='The vents tilt and the branches sway')
m('roaster','Drum roaster',3,3,'oven','A perforated steel drum full of beans turns over blue flames, a round cooling tray in front.',kw=180,power='line',speed=1,cats=['roasting'],moves='The drum turns, the arm sweeps the cooling tray')
m('conche','Chocolate conche',3,3,'oven','Two granite rollers push glossy waves of chocolate round a copper-rimmed bowl.',kw=220,power='line',speed=1,cats=['conching'],fluid_in=1,fluid_out=1,moves='The rollers circle and the chocolate folds behind them')
m('chocolatier','Chocolatier\'s table',3,3,'oven','A curtain of chocolate falls over a row of pralines moving on a wire belt.',kw=150,power='line',speed=1,cats=['chocolate-work'],fluid_in=1,moves='Pralines pass under the falling curtain')
m('import-store','Import store',4,2,'oven','A brick warehouse with green doors and a hoist above an open hatch.',kw=60,power='line',speed=1,cats=['importing'],moves='The hoist lifts a sack out of the hatch and carries it inside')
m('export-store','Export store',4,4,'sell','A tiled roof and a striped awning shelter a ramp leading to a covered cart.',kw=60,power='line',speed=1,cats=['exporting'],moves='Crates roll down the ramp and lift the flaps of the awning')
m('hen-house','Hen house',3,4,'oven','Four hens gather around a blue coop with a ramp, a water dish and a nest of three eggs.',kw=40,power='line',speed=1,cats=['hens'],fluid_in=1,moves='Three hens peck at grain while a fourth looks around from the ramp')
m('stand-mixer','Grand mixer',4,4,'oven','A huge mint enamel stand mixer. Its whisk circles in a steel bowl of batter.',kw=350,power='line',speed=1,cats=['mixing'],fluid_in=1,fluid_out=1,moves='The whisk spins and circles round the bowl')
m('tunnel-oven','Tunnel oven',5,4,'oven','A long steel and enamel oven, trays gliding past a row of glowing windows.',kw=600,power='line',speed=4,cats=['baking','sponge-baking'],fluid_in=1,moves='Trays pass the windows from left to right')
m('decorating-table','Decorating table',4,4,'oven','A turning stand with a three-tier cake and three piping arms around it.',kw=250,power='line',speed=1,cats=['decorating'],fluid_in=2,moves='The cake turns and the piping bags dip')
m('grand-banquet','The Grand Banquet',9,4,'banquet','A U-shaped table with place settings, candles and strings of lanterns. It fills dish by dish.',kw=2000,power='line',speed=1,cats=['banquet'],moves='Lanterns sway, candles flicker, dishes appear as courses are served')
m('brew-kettle','Brewing kettle',3,1,'oven','A copper kettle on a brick hearth, with an open hood and a paddle in the wort.',kw=90,power='burn',speed=1,cats=['brewing'],fluid_in=1,fluid_out=1,moves='The paddle turns through the wort as bubbles rise and burst')
m('fermenting-tub','Fermenting tub',3,1,'oven','A wide open oak tub, bound in copper, under a slowly heaving cap of cream foam.',power='free',speed=1,cats=['fermenting'],fluid_in=2,fluid_out=1,moves='The foam swells and sinks, bubbles rise and burst')
m('fruit-press','Fruit press',3,2,'oven','A screw and handwheel drive a wooden plate into a slatted basket. Juice collects in a stone trough.',kw=100,power='line',speed=1,cats=['fruit-pressing'],fluid_in=0,fluid_out=1,moves='The wheel turns, the plate sinks into the fruit and juice runs faster')
m('barrel-cellar','Barrel cellar',5,2,'oven','Five oak barrels sit in two rows under a stone arch cut into a grassy bank.',kw=30,power='line',speed=1,cats=['ageing'],fluid_in=2,moves='A lantern swings above the barrels and the central tap drips')
m('pot-still','Copper still',4,3,'oven','A curved copper neck leads from the pot into a cooling coil. Clear spirit runs into a glass safe.',kw=260,power='line',speed=1,cats=['distilling'],fluid_in=1,fluid_out=2,moves='A pulley turns behind the pot and spirit runs into the safe')
m('vineyard','Vineyard',5,4,'oven','Four rows of vines hang heavy with dark grapes on either side of a stone path.',kw=40,power='line',speed=1,cats=['vineyard'],fluid_in=1,moves='Leaves sway and water drips from copper irrigation lines')
m('riddling-rack','Riddling rack',4,4,'oven','Two leaning oak boards full of dark bottles, neck down. A brass comb gives each row a quarter turn.',kw=120,power='line',speed=1,cats=['riddling'],fluid_in=2,moves='The comb travels along the board and the bottles turn row by row')
# carrying things
m('conveyor','Canvas conveyor',1,1,'belt','Floured canvas over wooden rollers between copper rails.',speed=.03125)
m('cellar-chute','Underfloor conveyor',1,1,'under','A wooden hatch that leads the canvas under the floor.',speed=.03125,reach=8)
m('sorting-gate','Conveyor splitter',2,1,'splitter','A copper cover spans two canvas conveyors, with a brass gear on top.',speed=.03125)
m('marble-conveyor','Marble conveyor',1,3,'belt','Pale slats between white rails with brass trim, twice as quick as canvas.',speed=.0625)
m('marble-chute','Marble underfloor conveyor',1,3,'under','A mint green hatch with a brass edge and an iron ring.',speed=.0625,reach=10)
m('marble-gate','Marble splitter',2,3,'splitter','A mint green cover with brass trim and a gear over two lanes.',speed=.0625)
m('tongs-arm','Tongs arm',1,1,'arm','A brass arm that ends in a pair of kitchen tongs.',power='free',rot=.0145,ext=.034)
m('ladle-arm','Ladle arm',1,1,'arm','A jointed wooden arm with a deep copper ladle reaches two tiles.',power='free',rot=.02,ext=.05,long=True)
m('quick-tongs','Quick tongs arm',1,3,'arm','A red enamel arm ends in a pair of steel tongs.',kw=15,power='line',rot=.04,ext=.1)
m('produce-crate','Produce crate',1,1,'crate','A slatted crate with a cloth lining.',slots=16)
m('pantry-cupboard','Pantry cupboard',1,2,'crate','A wooden cupboard with wire doors, jars and a loaf on top.',slots=48)
m('copper-pipe','Copper pipe',1,1,'pipe','Polished copper pipe with brass collars.')
m('cellar-pipe','Underfloor pipe',1,1,'pipeunder','A copper pipe that dives through the floor.',reach=16)
m('copper-vat','Copper vat',3,2,'tank','A round hammered copper vat with a sight glass.',volume=25000)
m('line-post','Power post',1,2,'pole','A wooden post with copper fittings at both ends of its crossbar.',reach=9,area=3.5)
m('lantern','Lantern',1,2,'lamp','A warm glass storm lantern on a hook.',kw=5,power='line')

R=[] # recipes
def r(id,at,t,inp,out,phase=1,**k): R.append(dict(id=id,at=at,t=t,inp=inp,out=out,phase=phase,**k))
H='crafting'
r('plank',H,.5,{'firewood':1},{'plank':2})
r('hearth-brick','kiln',3.2,{'fieldstone':2},{'hearth-brick':1})
r('copper-sheet','kiln',3.2,{'old-kitchenware':1},{'copper-sheet':1})
r('crank',H,.5,{'copper-sheet':2},{'crank':1})
r('kitchen-timer',H,1,{'crank':1,'copper-sheet':1,'plank':1},{'kitchen-timer':1})
r('flour','milling',4,{'wheat':4},{'flour':4,'bran':1},main='flour')
r('wild-levain',H,15,{'flour':5},{'levain':1},side=True)
r('levain','kneading',6,{'levain':1,'flour':1,'spring-water':10},{'levain':2},main='levain')
r('dough','kneading',6,{'flour':4,'levain':1,'salt':1,'spring-water':20},{'dough':4})
r('country-loaf','baking',12,{'dough':2},{'country-loaf':1})
# phase 2
r('mixer-motor',H,5,{'crank':2,'copper-sheet':2,'kitchen-timer':1},{'mixer-motor':1},2)
r('milk','dairy',10,{'bran':2,'wheat':1,'spring-water':20},{'milk':60,'compost':2},2,main='milk')
r('hay-milk','dairy',10,{'wheat':5,'spring-water':20},{'milk':60,'compost':2},2,main='milk',side=True)
r('skim-feed','dairy',10,{'bran':2,'skimmed-milk':25},{'milk':60,'compost':2},2,main='milk',side=True)
r('skimming','churning',4,{'milk':40},{'cream':20,'skimmed-milk':20},2,main='cream')
r('butter','churning',4,{'cream':20},{'butter':2},2)
r('cheese','pressing',16,{'skimmed-milk':20,'salt':1},{'cheese':2},2)
r('apple','orchard',30,{'compost':1,'spring-water':60},{'apple':8,'firewood':1},2,main='apple')
r('pastry','pastry',4,{'flour':3,'butter':2},{'pastry':2},2)
r('raw-tart','pastry',8,{'pastry':2,'apple':4,'cheese':1},{'raw-tart':2},2)
r('orchard-tart','baking',14,{'raw-tart':1},{'orchard-tart':1},2)
# phase 3
r('salt-glass','kiln',6.4,{'salt':2},{'salt-glass':1},3)
r('thermostat',H,6,{'kitchen-timer':2,'salt-glass':1,'copper-sheet':2},{'thermostat':1},3)
r('beet-syrup','boiling',4,{'sugar-beet':4,'spring-water':20},{'beet-syrup':40,'beet-pulp':2},3,main='beet-syrup')
r('sugar','boiling',4,{'beet-syrup':20},{'sugar':3},3)
r('pulp-milk','dairy',10,{'beet-pulp':3,'spring-water':20},{'milk':60,'compost':2},3,main='milk',side=True)
r('caramel','boiling',8,{'sugar':2,'cream':10,'butter':1},{'caramel':4},3)
r('hazelnut','orchard',30,{'compost':1,'spring-water':60},{'hazelnut':10,'firewood':1},3,main='hazelnut')
r('cocoa-pod','glasshouse',40,{'compost':1,'spring-water':80},{'cocoa-pod':8},3)
r('roasted-hazelnut','roasting',8,{'hazelnut':4},{'roasted-hazelnut':4},3)
r('roasted-cocoa','roasting',8,{'cocoa-pod':2},{'roasted-cocoa':4},3)
r('chocolate','conching',10,{'roasted-cocoa':4,'sugar':2,'skimmed-milk':30},{'chocolate':60},3)
r('praline','chocolate-work',8,{'caramel':2,'roasted-hazelnut':2,'chocolate':20,'praline-mould':1},{'praline':4,'used-mould':1},3,main='praline')
r('new-mould',H,2,{'copper-sheet':2},{'praline-mould':1},3,side=True)
r('mould-washing','washing',4,{'used-mould':1,'spring-water':10},{'praline-mould':1},3)
r('gift-box',H,1,{'plank':1,'copper-sheet':1},{'gift-box':2},3)
r('praline-box','chocolate-work',10,{'praline':6,'gift-box':1},{'praline-box':1},3)
# phase 4
r('egg','hens',15,{'wheat':3,'spring-water':10},{'egg':5},4)
r('cherry','orchard',30,{'compost':1,'spring-water':60},{'cherry':12,'firewood':1},4,main='cherry')
r('vanilla','glasshouse',40,{'compost':1,'spring-water':80},{'vanilla':5},4)
r('cherry-jam','boiling',8,{'cherry':4,'sugar':2},{'cherry-jam':2},4)
r('cake-batter','mixing',8,{'flour':6,'sugar':4,'egg':4,'butter':2,'skimmed-milk':40},{'cake-batter':80},4)
r('sponge','sponge-baking',32,{'cake-batter':40},{'sponge':2},4)
r('vanilla-cream','mixing',6,{'cream':40,'sugar':1,'vanilla':1},{'vanilla-cream':40},4)
r('fine-china',H,8,{'hearth-brick':2,'salt-glass':1,'copper-sheet':1},{'fine-china':2},4)
r('banquet-cake','decorating',20,{'sponge':2,'cherry-jam':1,'vanilla-cream':20,'chocolate':20},{'banquet-cake':1},4)
# the cellar. ferments wait on the starter from the bakery, and time grows with every tier
r('malt','baking',8,{'wheat':4},{'malt':4})
r('wort','brewing',20,{'malt':4,'spring-water':60},{'wort':60,'draff':2},main='wort')
r('clay-jug','kiln',3.2,{'hearth-brick':1},{'clay-jug':2})
r('valley-ale','fermenting',60,{'wort':60,'levain':1,'clay-jug':6},{'valley-ale':6})
r('draff-milk','dairy',10,{'draff':3,'spring-water':20},{'milk':60,'compost':2},2,main='milk',side=True)
r('apple-must','fruit-pressing',12,{'apple':5},{'apple-must':40,'pomace':1},2,main='apple-must')
r('young-cider','fermenting',60,{'apple-must':80,'levain':1},{'young-cider':80},2)
r('cellar-cider','ageing',90,{'young-cider':80,'clay-jug':8},{'cellar-cider':8},2)
r('beet-wash','fermenting',60,{'beet-syrup':40,'spring-water':40,'levain':1},{'beet-wash':80},3)
r('raw-spirit','distilling',20,{'beet-wash':80},{'raw-spirit':15,'tails':15,'compost':1},3,main='raw-spirit')
r('second-run','distilling',20,{'tails':30},{'raw-spirit':10},3,side=True)
r('glass-bottle','kiln',3.2,{'salt-glass':1},{'glass-bottle':2},3)
r('beet-rum','ageing',180,{'raw-spirit':40,'caramel':1,'glass-bottle':8},{'beet-rum':8},3)
r('grape','vineyard',40,{'compost':1,'spring-water':60},{'grape':8,'firewood':1},4,main='grape')
r('grape-must','fruit-pressing',12,{'grape':6},{'grape-must':40,'pomace':1},4,main='grape-must')
r('base-wine','fermenting',60,{'grape-must':80,'levain':1},{'base-wine':80},4)
r('cherry-liqueur','ageing',240,{'raw-spirit':40,'chocolate':40,'cherry':8,'glass-bottle':8},{'cherry-liqueur':8},4)
r('valley-sparkling','riddling',240,{'base-wine':80,'raw-spirit':20,'sugar':3,'levain':1,'glass-bottle':6},{'valley-sparkling':6},4)
FEAST=dict(t=20,sittings=[ # fifteen courses each; the menu changes, so a different chain has to surge
 dict(id='bread',name='Bread, butter and cheese',courses=15,inp={'country-loaf':50,'cheese':30,'butter':20,'valley-ale':20,'fine-china':10}),
 dict(id='tarts',name='The tarts',courses=15,inp={'orchard-tart':30,'cheese':10,'country-loaf':20,'cellar-cider':20,'fine-china':10}),
 dict(id='chocolates',name='The chocolates',courses=15,inp={'praline-box':30,'country-loaf':10,'orchard-tart':5,'beet-rum':10,'fine-china':10}),
 dict(id='cakes',name='The cake',courses=15,inp={'banquet-cake':40,'praline-box':10,'valley-sparkling':10,'cherry-liqueur':5,'fine-china':10})])
START={'firewood':10,'levain':1,'fieldstone':8,'old-kitchenware':10} # enough for a kiln and the first ten copper sheets
# what each building is made of
def b(id,inp,phase=None,n=1,t=1): R.append(dict(id=id,at=H,t=t,inp=inp,out={id:n},phase=phase or M[id]['phase'],build=True))
b('gatherer',{'plank':6,'crank':3,'copper-sheet':4}); b('kiln',{'fieldstone':8}); b('millstone',{'fieldstone':12,'plank':6,'crank':3}); b('kneader',{'plank':10,'crank':4,'copper-sheet':4})
b('brick-oven',{'hearth-brick':14,'plank':2}); b('tasting-table',{'plank':10,'kitchen-timer':4,'copper-sheet':4}); b('spring-pump',{'copper-sheet':4,'crank':1}); b('tinkers-bench',{'plank':8,'crank':5,'kitchen-timer':3})
b('market-stall',{'plank':20,'copper-sheet':10,'kitchen-timer':5}); b('range-engine',{'hearth-brick':15,'copper-sheet':20,'crank':10}); b('powered-gatherer',{'gatherer':1,'mixer-motor':1,'copper-sheet':10})
b('dairy-barn',{'plank':50,'hearth-brick':20,'copper-pipe':10,'kitchen-timer':5}); b('churn',{'plank':15,'mixer-motor':1,'copper-sheet':10}); b('cheese-press',{'plank':15,'crank':10,'mixer-motor':1})
b('orchard',{'plank':20,'compost':10,'copper-pipe':8}); b('pastry-table',{'hearth-brick':10,'plank':10,'mixer-motor':2})
b('sugar-boiler',{'copper-sheet':30,'hearth-brick':15,'mixer-motor':2}); b('glasshouse',{'salt-glass':40,'copper-sheet':30,'thermostat':3,'plank':20}); b('roaster',{'copper-sheet':25,'mixer-motor':3,'thermostat':3})
b('conche',{'fieldstone':40,'copper-sheet':25,'mixer-motor':4,'thermostat':3}); b('chocolatier',{'plank':20,'copper-sheet':25,'mixer-motor':3,'thermostat':2}); b('import-store',{'hearth-brick':60,'plank':40,'kitchen-timer':10})
b('export-store',{'hearth-brick':80,'plank':60,'thermostat':10}); b('hen-house',{'plank':40,'copper-pipe':5,'thermostat':1}); b('stand-mixer',{'copper-sheet':80,'mixer-motor':10,'thermostat':8,'hearth-brick':20})
b('tunnel-oven',{'hearth-brick':100,'copper-sheet':100,'mixer-motor':10,'thermostat':20,'salt-glass':20}); b('decorating-table',{'copper-sheet':60,'mixer-motor':8,'thermostat':8,'fine-china':10})
b('grand-banquet',{'plank':1000,'hearth-brick':1000,'copper-sheet':1000,'salt-glass':300,'fine-china':300,'thermostat':200,'mixer-motor':100},t=30)
b('brew-kettle',{'hearth-brick':12,'copper-sheet':15,'crank':4}); b('fermenting-tub',{'plank':20,'copper-sheet':6}); b('fruit-press',{'plank':20,'crank':12,'fieldstone':10,'mixer-motor':1}); b('barrel-cellar',{'plank':80,'hearth-brick':40,'fieldstone':30,'copper-pipe':6})
b('pot-still',{'copper-sheet':80,'hearth-brick':20,'copper-pipe':10,'thermostat':3}); b('vineyard',{'plank':30,'compost':10,'copper-pipe':8,'fieldstone':10}); b('riddling-rack',{'plank':60,'mixer-motor':4,'thermostat':4,'crank':20})
b('conveyor',{'plank':1,'crank':1},n=2,t=.5); b('cellar-chute',{'conveyor':5,'plank':4},n=2); b('sorting-gate',{'conveyor':4,'kitchen-timer':3,'copper-sheet':2})
b('marble-conveyor',{'conveyor':1,'fieldstone':2,'crank':2},t=.5); b('marble-chute',{'cellar-chute':2,'fieldstone':20,'crank':10},n=2); b('marble-gate',{'sorting-gate':1,'fieldstone':10,'thermostat':2})
b('tongs-arm',{'copper-sheet':1,'crank':1,'kitchen-timer':1},t=.5); b('ladle-arm',{'tongs-arm':1,'copper-sheet':1,'crank':1},t=.5); b('quick-tongs',{'tongs-arm':1,'mixer-motor':1},t=.5)
b('produce-crate',{'plank':4},t=.5); b('pantry-cupboard',{'plank':12,'copper-sheet':6}); b('copper-pipe',{'copper-sheet':1},t=.5); b('cellar-pipe',{'copper-pipe':10,'copper-sheet':4},n=2); b('copper-vat',{'copper-sheet':25,'plank':5})
b('line-post',{'plank':2,'copper-sheet':1},n=2,t=.5); b('lantern',{'copper-sheet':2,'plank':1})

D1,D2,D3,D4,D5='valley-ale','cellar-cider','beet-rum','cherry-liqueur','valley-sparkling'
L1,L2,L3,L4='country-loaf','orchard-tart','praline-box','banquet-cake'
T=[] # technologies
def t(id,name,count,packs,req,gives,desc,time=20,**k): T.append(dict(id=id,name=name,count=count,packs=packs,req=req,gives=gives,desc=desc,time=time,**k))
t('first-copper','Copper sense',0,[],[],['gatherer','conveyor','tongs-arm','produce-crate','millstone','flour'],'Bake ten copper sheets to learn how to build gatherers, millstones, conveyors and arms.',trigger=('copper-sheet',10))
t('first-flour','Something to knead',0,[],['first-copper'],['spring-pump','copper-pipe','kneader','wild-levain','levain','dough'],'Mill ten flour to learn how to build a pump and a kneading trough.',trigger=('flour',10))
t('first-dough','Into the fire',0,[],['first-flour'],['brick-oven','country-loaf'],'Knead your first dough to learn how to build a brick oven.',trigger=('dough',4))
t('first-loaf','A place at the table',0,[],['first-dough'],['tasting-table'],'Bake your first Country Loaf to learn how to build a tasting table. From then on, food is research.',trigger=('country-loaf',1))
t('tinkering','Tinkering',10,[L1],['first-loaf'],['tinkers-bench'],'A bench that builds parts for you.')
t('sorting','Under the floor',10,[L1],['first-loaf'],['cellar-chute','sorting-gate','cellar-pipe'],'Conveyors and pipes that run under the floor, and a splitter for conveyors.')
t('long-reach','Long reach',15,[L1],['sorting'],['ladle-arm'],'A ladle arm picks up and drops off items two tiles away, reaching over the nearer row.')
t('strong-hands','Strong hands',15,[L1],['tinkering'],[],'Gather by hand 50% faster.',effect=dict(type='character-mining-speed',modifier=.5))
t('market-day','Market day',20,[L1],['tinkering'],['market-stall'],'Sell extra food, ingredients and leftovers to pay for your garden.',decor=True)
t('line-shafts','Line shafts',40,[L1],['tinkering'],['range-engine','line-post','lantern','mixer-motor'],'A stove engine that burns fuel for line power, posts to carry it, and the mixer motor.')
t('powered-gathering','Powered gathering',50,[L1],['line-shafts'],['powered-gatherer'],'A gatherer that works twice as fast and runs on line power.')
t('storage','A proper pantry',40,[L1],['line-shafts'],['pantry-cupboard','copper-vat'],'A bigger crate, and a vat for liquids.')
t('deep-pockets','Deep pockets',40,[L1],['storage'],[],'An apron with twenty more pockets.',effect=dict(type='character-inventory-slots-bonus',modifier=20))
t('imports','Import store',25,[L1,D1],['market-day','line-shafts','brewing'],['import-store'],'Buy raw ingredients with coins. Tea leaves cost three times as much as wheat and coffee cherries cost six times as much. More goods arrive with later research.',imports=['wheat','salt','fieldstone','firewood','tea-leaf','coffee-cherry'])
t('dairy','Dairy',60,[L1],['line-shafts'],['dairy-barn','milk','hay-milk','churn','skimming','butter','skim-feed'],'Feed cows bran, wheat and water for milk. Skim it for cream and feed spare skimmed milk back to the cows with bran.')
t('cheesemaking','Cheesemaking',60,[L1],['dairy'],['cheese-press','cheese'],'Press skimmed milk and salt into farm cheese, which every tart needs.')
t('orchards','Orchards',60,[L1],['dairy'],['orchard','apple'],'Trees turn compost and water into apples, and give some firewood.')
t('pastry-making','Pastry making',80,[L1],['cheesemaking','orchards'],['pastry-table','pastry','raw-tart','orchard-tart'],'Pastry from flour and butter, and the Orchard Tart, the second research food.')
t('keen-palate','Keen palate',80,[L1,L2],['pastry-making'],[],'Tasting tables work 25% faster.',30,effect=dict(type='laboratory-speed',modifier=.25))
t('glazing','Salt glass',60,[L1,L2],['pastry-making'],['salt-glass','thermostat'],'Bake rock salt into glass and build thermostats. The machines of the Confectionery need both.',30,imports=['apple'])
t('sugar-boiling','Sugar boiling',80,[L1,L2],['pastry-making'],['sugar-boiler','beet-syrup','sugar','pulp-milk'],'Boil sugar beets into syrup and sugar. The cows eat the pulp that is left.',30,imports=['sugar-beet'])
t('caramel','Caramel',80,[L1,L2],['sugar-boiling'],['caramel'],'Boil sugar, cream and butter into caramel for pralines.',30)
t('quick-carrying','Marble conveyors',45,[L1,L2,D2],['glazing','sorting','cider-making'],['marble-conveyor','marble-chute','marble-gate','quick-tongs'],'Conveyors that are twice as fast, and a quick tongs arm to match.',30)
t('sure-grip','Sure grip',120,[L1,L2],['quick-carrying'],[],'Arms carry one more item at a time.',30,effect=dict(type='inserter-stack-size-bonus',modifier=1))
t('glasshouses','Glasshouses',100,[L1,L2],['glazing'],['glasshouse','cocoa-pod'],'A glasshouse that grows cocoa pods from compost and water.',30)
t('roasting','Roasting',100,[L1,L2],['glasshouses'],['roaster','roasted-cocoa','roasted-hazelnut','hazelnut'],'A roaster for cocoa and hazelnuts, and hazelnut trees for your orchards.',30)
t('conching','Conching',120,[L1,L2],['roasting','sugar-boiling'],['conche','chocolate'],'A machine that rolls cocoa, sugar and skimmed milk into melted chocolate.',30)
t('chocolate-work','Chocolate work',150,[L1,L2],['conching','caramel'],['chocolatier','praline','new-mould','mould-washing','gift-box','praline-box'],'Pralines and the Praline Box, the third research food. Craft copper moulds and gift boxes by hand or at a bench. Wash sticky moulds in a barrel churn.',30)
t('refined-palate','Refined palate',150,[L1,L2,L3],['chocolate-work','keen-palate'],[],'Tasting tables work 50% faster.',30,effect=dict(type='laboratory-speed',modifier=.5))
t('exports','Export store',100,[L1,L2,L3],['imports','chocolate-work'],['export-store'],'Sell finished food in crates of 50 for a better price.',30,imports=['cocoa-pod','hazelnut'])
t('full-trays','Full trays',145,[L1,L2,L3,D3],['sure-grip','chocolate-work','distilling'],[],'Arms carry another item at a time.',30,effect=dict(type='inserter-stack-size-bonus',modifier=1))
t('cherry-trees','Cherries and jam',120,[L1,L2,L3],['chocolate-work'],['cherry','cherry-jam'],'Cherry trees for your orchards, and cherry jam from the sugar boiler.',30)
t('fine-china','Fine china',120,[L1,L2,L3],['chocolate-work'],['fine-china'],'Plates for the decorating table and for every course of the banquet.',30)
t('grand-mixing','Grand mixing',200,[L1,L2,L3],['chocolate-work'],['hen-house','egg','stand-mixer','cake-batter'],'Hens that lay eggs, and a large mixer for cake batter.',40)
t('vanilla-vines','Vanilla',120,[L1,L2,L3],['grand-mixing'],['vanilla','vanilla-cream'],'Vanilla from the glasshouse, and vanilla cream from the grand mixer.',30)
t('tunnel-baking','Tunnel baking',200,[L1,L2,L3],['grand-mixing'],['tunnel-oven','sponge'],'An oven four times as fast as brick, and the only one that bakes sponge cake.',40)
t('cake-decorating','Cake decorating',165,[L1,L2,L3,D4],['tunnel-baking','vanilla-vines','cherry-trees','fine-china','cherry-liqueur'],['decorating-table','banquet-cake'],'Serve liqueur at the tasting table to learn how to decorate the Banquet Cake.',40)
t('the-grand-banquet','The Grand Banquet',140,[L1,L2,L3,L4,D1,D2,D3,D4,D5],['cake-decorating','wine-growing'],['grand-banquet'],'Bring all four dishes and all five cellar drinks to a tasting table. Keep the lines running for the feast.',45)
t('brewing','Brewing',30,[L1],['tinkering'],['brew-kettle','fermenting-tub','malt','wort','clay-jug','valley-ale'],'Toast wheat into malt, boil it in a kettle and let your sourdough starter turn it into Valley Ale.')
t('good-company','Good company',40,[L1,D1],['brewing'],[],'A song on the way: you walk 10% faster.',effect=dict(type='character-running-speed',modifier=.1))
t('spent-grain','Spent grain for the cows',10,[L1,D1],['brewing','dairy'],['draff-milk'],'Cows like what the brewing kettle leaves behind.')
t('cider-making','Cider making',80,[L1,L2,D1],['pastry-making','brewing'],['fruit-press','apple-must','young-cider','barrel-cellar','cellar-cider'],'Press apples, ferment the juice and let it rest in oak. Cellar Cider takes three machines and patience.',30)
t('merry-hands','Merry hands',80,[L1,L2,D2],['cider-making'],[],'You craft 50% faster by hand.',30,effect=dict(type='character-crafting-speed',modifier=.5))
t('distilling','Distilling',120,[L1,L2,D2],['caramel','glazing','cider-making'],['pot-still','beet-wash','raw-spirit','second-run','glass-bottle','beet-rum'],'A copper still splits fermented beet syrup into raw spirit and weak tails, and the tails run through a still once more. Bake bottles from salt glass and age raw spirit with caramel for three minutes to make Beet Rum.',30)
t('toast-the-cooks','A toast to the cooks',100,[L1,L2,L3,D3],['distilling','chocolate-work'],[],'Tasting tables get 20% more out of every meal.',30,effect=dict(type='laboratory-productivity',modifier=.2))
t('cherry-liqueur','Cherry Chocolate Liqueur',150,[L1,L2,L3,D3],['distilling','cherry-trees'],['cherry-liqueur'],'Raw spirit, melted chocolate and cherries, left together in the barrel cellar.',30)
t('wine-growing','Wine growing',120,[L1,L2,L3,D4],['cherry-liqueur'],['vineyard','grape','grape-must','base-wine','riddling-rack','valley-sparkling'],'Grapes, still wine, a dose of raw spirit and a second ferment inside the bottle. Valley Sparkling is the hardest drink to make.',40)
t('grand-toast','The grand toast',60,[L1,L2,L3,L4,D4,D5],['toast-the-cooks','cherry-liqueur','wine-growing','cake-decorating'],[],'Glasses up: arms carry two more items at a time, just in time for the banquet.',45,effect=dict(type='inserter-stack-size-bonus',modifier=2))
t('generous-harvest','Generous harvest',300,[L1,L2,L3,L4],['cake-decorating'],[],'Gatherers bring in 10% more. Can be repeated.',45,effect=dict(type='mining-drill-productivity-bonus',modifier=.1),infinite='300*1.5^(L-1)')
# trade: price is worked out from the work in each food (check.py proves that no loop makes free money)
# All four basic orders cost 60 coins for 20 units. The two distant crops
# come in the same bundles and use that price even without a matching sale.
BASIC_IMPORT_PRICE=60
TRADE=dict(import_t=60,sell_t=4,export_t=30,export_n=50,sell_rate=.30,import_x=10,export_bonus=1.35,
           import_prices={'wheat':BASIC_IMPORT_PRICE,'firewood':BASIC_IMPORT_PRICE,'apple':16,
                          'tea-leaf':3*BASIC_IMPORT_PRICE,'coffee-cherry':6*BASIC_IMPORT_PRICE})
SINK={'tails':'second-run','draff':'fuel','pomace':'fuel','bran':'fuel','compost':'fuel','beet-pulp':'fuel','firewood':'fuel','skimmed-milk':'cheese','cream':'butter','used-mould':'mould-washing'} # where each by-product can always go
DECOR={'flower-bed':('Flower bed',10,1),'pumpkin-patch':('Pumpkin patch',15,1),'garden-tree':('Garden apple tree',25,1),'old-oven':('Old stone oven',60,1),'garden-path':('Garden path',10,10)} # coins only, never needed
EDIBLE={'apple':(.10,30),'country-loaf':(.25,60),'orchard-tart':(.40,120),'praline-box':(.50,180),'banquet-cake':(.60,300),'valley-ale':(.15,60),'cellar-cider':(.20,90),'beet-rum':(.30,120),'cherry-liqueur':(.35,150),'valley-sparkling':(.45,180)} # walking speed, seconds
SELL=['flour','bran','country-loaf','butter','cheese','orchard-tart','sugar','caramel','hazelnut','praline','praline-box','egg','cherry','cherry-jam','banquet-cake','compost','beet-pulp','valley-ale','cellar-cider','beet-rum','cherry-liqueur','valley-sparkling','grape','draff','pomace']
EXPORT=['country-loaf','cheese','orchard-tart','praline-box','banquet-cake','valley-ale','cellar-cider','beet-rum','cherry-liqueur','valley-sparkling']
IMPORT={'wheat':20,'salt':20,'fieldstone':20,'firewood':20,'apple':10,'sugar-beet':20,'hazelnut':10,'cocoa-pod':8,
        'tea-leaf':20,'coffee-cherry':20}
PATCH={ # density, patches per km2, mining time, map colour, tile it likes
 'wheat':(7,2.4,.7,'#d9b04a'),'old-kitchenware':(9,2.2,1.,'#b8683a'),'fieldstone':(4,1.8,1.,'#8d8f86'),'fallen-timber':(8,2.0,.7,'#7a5636'),'salt':(4,1.6,1.,'#ecc9c4'),'sugar-beet':(9,8.0,.8,'#b65c78')}
START_PATCH=['wheat','salt','fieldstone','old-kitchenware','fallen-timber','sugar-beet']
WORLD=dict(name='Kettlevale',tiles={'loam':'Dark tilled earth, a little slower to walk on','meadow':'Short green grass','clover':'Meadow with clover and wild flowers','barley-grass':'Long dry golden grass','salt-flat':'Pale cracked salt pans','spring-shallows':'Clear knee-deep water','spring-deeps':'Deep blue-green water'},
 scenery=['oak tree','wild apple tree','birch tree','pumpkins','mushrooms','poppies','grass tufts','a broken cart','an old stone oven'],
 rules=['No enemies and no pollution. The pressure comes from appetite and waste, not from attacks','Trees and fallen timber give firewood','It never gets fully dark'])
EQUIV={'Iron and copper plate':'Hearth brick and copper sheet','Gear wheel':'Crank','Electronic circuit':'Kitchen timer','Engine unit':'Mixer motor','Advanced circuit':'Thermostat','Steel and concrete for the end':'Fine china','Coal':'Firewood, bran and spent grain','Belts, undergrounds, splitters':'Canvas conveyor, underfloor conveyor, splitter','Inserters':'Tongs arm, ladle arm, quick tongs arm','Assembling machine':'Tinker\'s bench, then one machine per kitchen craft','Boiler and steam engine':'Stove engine','Power poles':'Power posts','Lab':'Tasting table','Rocket silo':'The Grand Banquet'}
def texts():
    """building descriptions, one per line in texts.txt"""
    q=open(ROOT+'/source/texts.txt',encoding='utf8').read(); return {a.strip():b.strip() for a,b in (l.split(':',1) for l in q.strip().splitlines())}
# the tutorial: (phase, id, amount, one short sentence, machines to show). machines count when placed, items when made. research in between is added by the game itself
GOALS=[(p,a,int(n),t,m.split()) for p,a,n,t,m in (tuple(x.strip() for x in l.split('|')) for l in """
1|kiln|1|Craft and place a clay kiln.|kiln
1|copper-sheet|10|Burn firewood to bake old pots into copper sheets.|kiln
1|gatherer|2|Fuel a gatherer on old pots, then one on wheat.|gatherer produce-crate
1|flour|20|Grind wheat into flour and clear the bran.|millstone
1|spring-pump|1|Place a spring pump at the water's edge.|spring-pump
1|kneader|1|Place a kneading trough on the pump's water line.|kneader copper-pipe
1|levain|4|Feed the starter with flour and water.|kneader
1|dough|4|Knead dough with salt and save one starter.|kneader
1|hearth-brick|14|Bake fieldstone into hearth bricks.|kiln
1|country-loaf|1|Bake your first Country Loaf.|brick-oven
1|tasting-table|1|Place a tasting table.|tasting-table
1|conveyor|20|Craft 20 conveyors for the bakery.|conveyor
1|country-loaf|100|Use arms to feed and unload the oven for 100 loaves.|gatherer millstone kneader brick-oven conveyor tongs-arm
1|tinkers-bench|1|Place a tinker's bench to craft parts.|tinkers-bench
2|range-engine|1|Place a stove engine to burn firewood for power.|range-engine
2|line-post|3|Place three power posts to carry line power.|line-post
2|malt|20|Roast wheat into malt.|brick-oven
2|wort|300|Boil malt and water into wort.|brew-kettle
2|clay-jug|30|Bake hearth bricks into clay jugs.|kiln
2|valley-ale|80|Ferment wort with starter for jugs of Valley Ale.|fermenting-tub
2|milk|500|Feed cows bran, wheat and water for milk.|dairy-barn
2|butter|10|Skim milk and pipe cream to a second churn for butter.|churn
2|cheese|10|Press skimmed milk and salt into cheese.|cheese-press
2|apple|40|Grow apples with compost and water.|orchard
2|raw-tart|4|Make pastry, then fill it with apples and cheese.|pastry-table
2|orchard-tart|1|Bake your first Orchard Tart.|brick-oven
2|orchard-tart|100|Bake 100 tarts.|dairy-barn churn cheese-press orchard pastry-table brick-oven
3|sugar-beet|20|Gather sugar beets at the flag on your map.|gatherer
3|sugar|50|Boil beets and pipe syrup to a second boiler for sugar.|sugar-boiler
3|caramel|20|Boil sugar, cream and butter into caramel.|sugar-boiler
3|apple-must|400|Press apples into must and clear the pomace.|fruit-press
3|young-cider|400|Ferment apple must with starter into young cider.|fermenting-tub
3|cellar-cider|120|Age young cider and fill jugs with Cellar Cider.|barrel-cellar
3|salt-glass|40|Bake salt into glass.|kiln
3|cocoa-pod|20|Grow cocoa in a glasshouse.|glasshouse
3|hazelnut|20|Grow hazelnuts in an orchard plot.|orchard
3|roasted-cocoa|40|Roast the cocoa pods.|roaster
3|roasted-hazelnut|12|Roast the hazelnuts.|roaster
3|chocolate|500|Make chocolate with cocoa, sugar and skimmed milk.|conche
3|praline|12|Craft copper moulds and fill them with pralines.|tinkers-bench chocolatier
3|praline-box|1|Craft a gift box and pack it with six pralines.|tinkers-bench chocolatier
3|mould-washing|10|Keep making pralines and wash the sticky moulds.|chocolatier churn
3|praline-box|100|Fill 100 Praline Boxes.|glasshouse orchard roaster conche sugar-boiler chocolatier churn
4|egg|50|Feed hens wheat and water for eggs.|hen-house
4|beet-wash|800|Ferment beet syrup with water and starter into wash.|sugar-boiler fermenting-tub
4|raw-spirit|300|Distil the wash, then distil the tails again.|pot-still
4|beet-rum|150|Bake bottles and age spirit with caramel for Beet Rum.|kiln barrel-cellar
4|cake-batter|500|Mix eggs, flour, sugar, butter and skimmed milk.|stand-mixer
4|sponge|10|Bake the batter into sponge cake.|tunnel-oven
4|cherry|20|Grow cherries in an orchard plot.|orchard
4|cherry-jam|10|Boil cherries and sugar into jam.|sugar-boiler
4|vanilla|10|Grow vanilla in a glasshouse.|glasshouse
4|vanilla-cream|200|Mix vanilla and sugar into cream.|stand-mixer
4|fine-china|10|Craft fine china by hand or at a tinker's bench.|tinkers-bench
4|cherry-liqueur|285|Age spirit, chocolate and cherries into liqueur.|barrel-cellar
4|banquet-cake|1|Decorate your first Banquet Cake.|decorating-table
4|grape|60|Grow grapes in a vineyard.|vineyard
4|base-wine|400|Press grapes and ferment the must with starter.|fruit-press fermenting-tub
4|valley-sparkling|20|Add spirit, sugar and starter to bottle the wine.|riddling-rack
4|banquet-cake|140|Decorate 140 cakes for the last research.|hen-house stand-mixer tunnel-oven glasshouse sugar-boiler decorating-table
4|valley-ale|520|Brew Valley Ale for the banquet.|brew-kettle fermenting-tub
4|cellar-cider|560|Make Cellar Cider for the banquet.|fruit-press fermenting-tub barrel-cellar
4|beet-rum|440|Make Beet Rum for the banquet.|sugar-boiler fermenting-tub pot-still barrel-cellar
4|cherry-liqueur|500|Make Cherry Chocolate Liqueur for the banquet.|pot-still orchard conche barrel-cellar
4|valley-sparkling|290|Bottle Valley Sparkling for the banquet.|vineyard fruit-press fermenting-tub riddling-rack
4|grand-banquet|1|Place the Grand Banquet table.|grand-banquet
4|courses|60|Switch recipes after 15 courses at each sitting.|grand-banquet
""".strip().splitlines())]
RNAME={'second-run':'Distil the tails','wild-levain':'Catch a wild starter','levain':'Feed the starter','milk':'Milk from bran','hay-milk':'Milk from wheat','pulp-milk':'Milk from beet pulp','skim-feed':'Milk from skimmed milk and bran','skimming':'Skim milk','new-mould':'New praline mould','mould-washing':'Wash moulds','draff-milk':'Milk from spent grain'}
import coffee
coffee.add(i,m,r,b,t,T,EDIBLE,SELL,EXPORT,PATCH,FEAST)
GOALS=coffee.goals(GOALS)
def out():
    makes={}                                               # the tutorial: one short sentence a step, and never without the machine that makes the thing
    for r in (R if isinstance(R,list) else R.values()):
        for m,v in M.items():
            if r['at'] in (v.get('cats') or []): [makes.setdefault(o,set()).add(m) for o in r['out']]
    for p,k,n,t,ms in GOALS:
        assert t.endswith('.') and t.count('.')==1 and '!' not in t and len(t)<=56,('one short sentence',t); assert all(m in M for m in ms),('unknown machine',k,ms); assert k in M or k in I or k in FLUIDS or k in('courses','mould-washing'),k
        assert k in M or not makes.get(k) or makes[k]&set(ms),('the machine for this is not shown',k,makes[k],ms)
    d=dict(phases=PHASES,fluids={k:dict(name=v[0],color=v[1],phase=v[2]) for k,v in FLUIDS.items()},items=I,machines=M,recipes=R,techs=T,feast=FEAST,sell=SELL,export=EXPORT,imports=IMPORT,patches=PATCH,start_patch=START_PATCH,start=START,trade=TRADE,sink=SINK,decor={k:dict(name=v[0],coins=v[1],n=v[2]) for k,v in DECOR.items()},edible=EDIBLE,goals=GOALS,rname=RNAME,texts=texts(),world=WORLD,equiv=EQUIV)
    d['journey_cost']={'2':{'conveyor':400,'samovar':2,'gatherer':1,'pastry-table':1},'3':{'conveyor':520,'espresso-bar':2,'gatherer':1,'roaster':1,'churn':1}}
    import check; d['prices'],d['report']=check.run(d)
    from tasting import audit
    d['report']['tasting']=audit(d)
    for g in('items','fluids','machines'):
        for i,k in enumerate(d[g]): d[g][k]=dict(d[g][k],n=i+1)        # the order in the game's lists
    return d
def lua(v):
    if v is None: return 'nil'
    if isinstance(v,bool): return str(v).lower()
    if isinstance(v,(int,float)): return repr(v)
    if isinstance(v,str): return json.dumps(v,ensure_ascii=False)
    if isinstance(v,(list,tuple)): return '{'+','.join(lua(x) for x in v)+'}'
    return '{'+','.join(f'[{lua(k)}]={lua(x)}' for k,x in v.items())+'}'
def nm(d,k): return (d['items'].get(k) or d['fluids'].get(k) or d['machines'].get(k))['name']
def doc(d):
    q=lambda x:', '.join(f"{a} {nm(d,k)}" for k,a in x.items()); o=['# Kettlevale: game design','',f"You arrive in **{WORLD['name']}**, a valley of abandoned kitchens. Nothing from the normal game is left: no plates, no belts, no circuits, no biters. Everything is grown, milled, churned, boiled or baked.",'','## What replaces what','','| Normal Factorio | Kettlevale |','|---|---|']+[f'| {a} | {b} |' for a,b in EQUIV.items()]
    o+=['','## The valley','']+[f'- **{k}**: {v}' for k,v in WORLD['tiles'].items()]+['']+[f'- {x}.' for x in WORLD['rules']]
    def power(x):
        if x.get('power')=='free' or 'kw' not in x: return '-'
        if x['kind']=='arm': return 'Line power'
        suffix=' output' if x['kind']=='generator' else ' fuel' if x.get('power')=='burn' else ''
        return f"{x['kw']} kW{suffix}"
    o+=['','## Reading the production estimates','',
        'Each example assumes a steady supply of shared by-products such as bran, compost and skimmed milk. The machine counts cover processing. Add gatherers, pumps, transport and stove engines as needed. Firewood figures estimate fuel use before burning any scraps.']
    for p in PHASES:
        n=p['n']; o+=['',f"## Phase {n}: {p['name']}",'',f"**Main goal: {nm(d,p['goal'])}.** {p['story']}",'',f"**The problem to solve:** {p['problem']}",'','### Buildings','','| Building | Size | Power | What you see |','|---|---|---|---|']
        o+=[f"| {x['name']} | {x['size']}x{x['size'] if x['kind']!='splitter' else 1} | {power(x)} | {x['look']} |" for x in M.values() if x['phase']==n]
        o+=['','### Recipes','','| Makes | From | Seconds | Where |','|---|---|---|---|']+[f"| {q(x['out'])} | {q(x['inp'])} | {x['t']} | {x['at']} |" for x in R if x['phase']==n and not x.get('build')]
        rp=d['report']['factory'][p['goal']]
        o+=['',f"**{nm(d,p['goal'])} production at 30 per minute**",'',
            '- Processing equipment includes '+', '.join(f"{v} × {M[k]['name']}" for k,v in rp['machines'].items())+'.',
            '- Raw inputs per minute include '+q(rp['raw'])+'.',
            f"- The line draws up to {rp['mw']} MW and uses about {rp['firewood']} firewood per minute across all burners and engines."]
        if p['goal']=='orchard-tart':
            o+=['','**Use the spare skimmed milk.** At 30 tarts per minute, the churn splits 600 milk into 300 cream and 300 skimmed milk. The cheese presses use 150 skimmed milk. Run one of the two dairy barns on the remaining 150 skimmed milk and 12 bran per minute. Its six batches produce 360 milk. Supply the other barn with wheat, bran and water for the remaining 240 milk.',
                '', 'The raw input estimate above assumes both barns use wheat, bran and water. With the return pipe, the line needs 49 wheat, 530 spring water and 7.5 rock salt per minute. The barns still consume 20 bran per minute. Milling the pastry flour supplies 11.25 bran, so send another 8.75 from the bakery.']
        if p['goal']=='praline-box':
            o+=['','Send 30 bran per minute from the bakery to the barns. If you feed them entirely on wheat, the line needs 75 wheat per minute in total. Set aside some copper for the first moulds and return each sticky mould to a churn for washing.']
        if p['goal']=='banquet-cake':
            o+=['','The barns need 60 bran per minute. The batter line produces 22.5, leaving 37.5 to bring from the bakery. Feeding the barns entirely on wheat raises the total to 276 wheat per minute.']
    o+=['','## The cellar','','Research Brewing with Country Loaves. Each later drink requires the previous one at the tasting table. All five return for the final research and again at the banquet. The estimates below count the first distillation only. Give the tails a second run in a still to recover more spirit.',
        '', 'For ten drinks per minute, bring 25 skimmed milk per minute to the liqueur line. The cider orchard needs about 1.6 compost per minute. The vineyard needs about 0.3 extra compost per minute after using the output from its still.','',
        '| Drink | From | Machines for 10 a minute | Raw per minute |','|---|---|---|---|']
    for k,v in I.items():
        if v['group']=='drink' and k not in coffee.CUPS: rp=d['report']['factory'][k]; x=next(x for x in R if k in x['out']); o+=[f"| {v['name']} | {q(x['inp'])}, {x['t']} s | {', '.join(f'''{n} {M[a]['name']}''' for a,n in rp['machines'].items())} | {', '.join(f'{n} {nm(d,a)}' for a,n in rp['raw'].items())} |"]
    tea,coffee_order=(d['prices'][k] for k in ('tea-leaf','coffee-cherry'))
    o+=['','## Coffee and tea','','Tea grows east of the first kitchen. Use fresh leaves for green tea and roll the rest on a pastry table. The western crop gives coffee cherries. Wash them in a churn, roast the beans, then let the bar grind them for each shot. Water goes to the first inlet and the second takes milk, cream, chocolate or spirit. The fields have their own jump buttons.',
        '',f"A stack holds {I['tea-leaf']['stack']} tea leaves or {I['coffee-cherry']['stack']} coffee cherries. Once you research the Import store, you can buy {tea['buy_n']} tea leaves for {tea['buy']} coins or {coffee_order['buy_n']} coffee cherries for {coffee_order['buy']} coins. Either order takes a minute.",
        '','| Cup | One batch of four | Walking boost |','|---|---|---|']
    for k in coffee.CUPS:
        x=next(r for r in R if r['id']==k)
        boost,seconds=EDIBLE[k]
        o.append(f"| {I[k]['name']} | {q(x['inp'])} | +{boost:.0%} for {seconds} s |")
    o+=['','## The final goal','',f"The Grand Banquet has four sittings of 15 courses, {FEAST['t']} seconds each. After the four menus, switch to Coffee and tea for five rounds of ten seconds each. The table fills up with your own dishes, and the last course wins the game.",'','| Sitting and rounds | One course |','|---|---|']+[f"| {x['name']} × {x['courses']} | {q(x['inp'])} |" for x in FEAST['sittings']]
    o+=['','## Research','','The first four discoveries unlock automatically. For later research the cost is the number of each listed food or drink. In the repeatable harvest formula, L is the research level.','','| Research | Cost | Foods | Needs | Gives |','|---|---|---|---|---|']+[f"| {x['name']} | {x.get('infinite',x['count'])} | {', '.join(nm(d,k) for k in x['packs'])} | {', '.join(next(y['name'] for y in T if y['id']==z) for z in x['req']) or '-'} | {x['desc']} |" for x in T]
    o+=['','## Wild fruit','','Each wild apple tree gives two apples and three firewood once. Eat one to walk 10% faster for 30 seconds. Another apple restarts the timer. Raw fruit does not count as a dish or as orchard production when picked. The garden apple tree returns only the decoration. Grow a steady supply in an orchard plot.','','## Market and stores','','Sell extra food, ingredients and leftovers. The stall does not buy anything gathered directly from the wild. Mill wheat into flour and bran, or press apples for cider. Coins can buy raw ingredients. Imports take a minute per batch. For ingredients the stall also buys, importing costs ten times the stall price per item. Coins also buy decorations for the garden: '+', '.join(f'{v[0].lower()} ({v[1]})' for v in DECOR.values())+'.','','| Food | Stall pays | Import costs |','|---|---|---|']+[f"| {nm(d,k)} | {(str(v['sell'])+' for '+str(v['sell_n'])) if 'sell' in v else '-'} | {(str(v['buy'])+' for '+str(v['buy_n'])) if 'buy' in v else '-'} |" for k,v in d['prices'].items()]
    from tasting import table
    return '\n'.join(o)+'\n'+table(d)
if __name__=='__main__':
    d=out(); os.makedirs(ROOT+'/mod/kettlevale/prototypes',exist_ok=True)
    json.dump(d,open(ROOT+'/design/design.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
    open(ROOT+'/design/GAME-DESIGN.md','w',encoding='utf8').write(doc(d))
    open(ROOT+'/mod/kettlevale/prototypes/design.lua','w',encoding='utf8',newline='\n').write('-- written by source/design.py, do not edit\nreturn '+lua({k:v for k,v in d.items() if k not in('report','equiv','world')})+'\n')
    print(json.dumps(d['report'],indent=1)); print(len(I),'items',len(M),'buildings',len(R),'recipes',len(T),'techs')
