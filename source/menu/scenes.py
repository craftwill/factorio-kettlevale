"""Ten individually routed workshops. x grows east and y grows south."""
from layout import *

def mill():
    b=Plan('01','First light at the mill','Wheat runs along the hedgerow. The millers separate flour from bran at the far end.',.82,1.14,[[-5,-2],[0,2],[5,1]])
    b.belt('wheat',(-16,5),(-16,-9),(10,-9),(10,-6),(11,-6),(11,6),density=2)
    for y in (5,0,-5):
        b.machine('gatherer',-18,y,d=E)
    for y in (-4,2):
        b.machine('millstone',14,y,'flour')
        b.arm(12,y,E)
        b.arm(16,y,E,'flour')
        b.arm(16,y+1,E,'bran')
        b.belt('bran',(17,y+1),(21,y+1),(21,y+3),density=.5)
        b.collect(20,y+3,W)
        b.belt('flour',(17,y),(23,y),(23,y-3),(28,y-3))
        b.collect(29,y-3,E)
    b.collect(11,7,S)
    b.patch('wheat',-20,0,7,10)
    b.path((-12,14),(-12,8),(16,8),(16,13),(28,13),w=2)
    b.path((6,-24),(6,8))
    b.path((8,8),(8,5),(14,5))
    b.flowers((14,6),(13,6),(8,4),(-12,-7),(-11,-7))
    b.garden((-10,-6),(-8,-6),(-6,-6),(10,-12),(14,-12))
    b.add('pumpkin-patch',-10,5);b.add('pumpkin-patch',-9,5)
    b.flowers((-10,7),(-9,7),(12,7),(14,7),(15,7),(18,10))
    b.garden((-14,9),(-6,7),(4,10),(19,9))
    b.grid()
    return b

def bread():
    b=Plan('02','The bread bend','Kneaders feed the long southern bend. Baked loaves turn back above the ovens.',.14,1.21,[[-4,1],[1,4],[5,-2]])
    b.belt('dough',(-11,-6),(-11,9),(10,9),(10,6),(12,6),(12,-5))
    for y in (-5,4):
        b.machine('kneader',-14,y,'dough')
        b.feedpipe('spring-water',-14,y-2,y-4)
        b.arm(-12,y,E)
        for i,n in enumerate(('flour','levain','salt')):b.feeder(-16,y+i-1,E,n)
    for y in (-4,0,4):
        b.machine('brick-oven',15,y,'country-loaf')
        b.arm(13,y,E)
        b.add('ladle-arm',18,y,W)
        b.feeder(17,y+1,W,'firewood')
    b.belt('country-loaf',(20,5),(20,-8),(5,-8),(5,-10),(-9,-10))
    b.collect(-10,-10,W)
    b.path((-35,9),(-15,9),(-15,14),(35,14),w=2)
    b.path((21,-15),(21,14),w=2)
    b.path((-8,-6),(-8,6),(8,6),(8,-5),w=2)
    b.flowers((-8,5),(-7,5),(-6,5),(7,5),(8,5),(9,5),(19,7),(19,8),(16,7))
    b.garden((-20,6),(-21,-3),(-6,-5),(22,4),(22,-3),(13,11))
    b.plaza(13,-6,5,13)
    b.path((17,-6),(21,-6));b.path((17,6),(21,6))
    b.flowers((14,-6),(15,-6),(16,-6),(14,6),(15,6),(16,6))
    b.add('pumpkin-patch',-19,7);b.add('pumpkin-patch',-18,7)
    b.grid()
    return b

def market():
    b=Plan('03','The flower market','Two pairs of stalls face a planted court. Incoming food and outgoing coins have separate lanes.',.07,1.24,[[1,-3],[-3,0],[1,3]])
    b.plaza(-13,-9,27,19)
    b.path((-32,0),(32,0),w=2);b.path((-1,-20),(-1,20),w=3)
    for sign,pair in [(-1,('bran','butter')),(1,('orchard-tart','cheese'))]:
        x=12*sign
        out=E if sign<0 else W
        for yi,(y,food) in enumerate(zip((-5,5),pair)):
            side=(-1,1)[yi]
            b.machine('market-stall',x,y,'sell-'+food)
            b.belt(food,(24*sign,y+side*4),(18*sign,y+side*4),(18*sign,y),(15*sign,y),density=2)
            b.feeder(25*sign,y+side*4,out,food)
            b.arm(14*sign,y,out,fast=True)
            b.arm(10*sign,y,out)
            b.flowers((x+sign,y+side*2),(x,y+side*2),(x-sign,y+side*2),(x-sign*2,y-side*2))
        b.belt('coin',(9*sign,-6),(9*sign,7),(7*sign,7),(7*sign,11),density=.5)
        b.collect(7*sign,12,S)
        b.lamps((14*sign,-1),(14*sign,2),(7*sign,-8),(7*sign,5))
        b.garden((16*sign,-2),(16*sign,3),(5*sign,-5),(5*sign,6),(11*sign,11))

    b.grid((-20,0),(20,0))
    return b

def dairy():
    b=Plan('05','The dairy fork','Milk has a short run to the churn. Compost travels the long way around the pond to the orchard.',.91,1.11,[[-4,2],[-1,-4],[5,1]])
    b.machine('dairy-barn',-15,-3,'milk')
    b.feedpipe('spring-water',-15,-6,-9)
    for y,food in [(-4,'wheat'),(-2,'bran')]:
        b.belt(food,(-27,y),(-19,y),density=1)
        b.feeder(-28,y,E,food);b.arm(-18,y,E)
    b.arm(-12,-3,E)
    b.belt('compost',(-11,-3),(-11,-9),(8,-9),(8,-7),(11,-7),(11,3),density=.5)
    b.machine('churn',-15,4,'skimming',buffer='milk')
    b.pipe('milk',(-15,0),(-15,2))
    b.pipe('cream',(-16,6),(-16,7),(-19,7),(-19,8))
    b.tank(-18,10)
    b.pipe('skimmed-milk',(-14,6),(-14,8),(-12,8))
    b.tank(-11,10)
    b.machine('orchard',15,1,'apple')
    b.feedpipe('spring-water',15,-2,-6)
    b.arm(12,1,E)
    b.arm(18,1,E,'apple')
    b.belt('apple',(19,1),(22,1),(22,7),(17,7));b.collect(16,7,W)
    b.collect(15,4,S,'firewood')
    b.path((-34,5),(-22,5),(-22,12),(-15,12),(-15,21),w=2);b.path((11,6),(11,10),(34,10),w=2)
    b.flowers((-18,3),(-18,4),(11,5),(12,5),(20,9))
    b.garden((19,-5),(21,-4),(24,4),(25,7))
    b.lamps((-17,2),(12,5+1))
    b.grid((-21,1),(16,11))
    return b


def praline():
    b=Plan('09','Return the mould','Watch the empty moulds follow the upper belt to the wash barrel. The clean ones come back below.',.09,1.15,[[4,1],[0,-3],[-5,0]])
    b.machine('chocolatier',-13,0,'praline')
    b.machine('chocolatier',-22,0,'praline-box')
    b.machine('churn',13,0,'mould-washing')
    b.feedpipe('chocolate',-13,-2,-5);b.feedpipe('spring-water',13,-2,-5)
    b.arm(-15,0,W,'praline')
    b.belt('praline',(-16,0),(-19,0));b.arm(-20,0,W)
    b.feeder(-22,-2,S,'gift-box')
    b.arm(-22,2,S)
    b.belt('praline-box',(-22,3),(-22,8),(-27,8),density=.5)
    b.collect(-28,8,W)
    b.feeder(-14,2,N,'caramel');b.feeder(-12,2,N,'roasted-hazelnut')
    b.arm(-11,-1,E,'used-mould');b.arm(-11,1,W,'praline-mould')
    b.belt('used-mould',(-10,-1),(-10,-8),(8,-8),(8,-6),(10,-6),(10,-1),density=.5)
    b.arm(11,-1,E)
    b.arm(11,1,W)
    b.belt('praline-mould',(10,1),(10,8),(-8,8),(-8,6),(-10,6),(-10,1),density=.5)
    b.plaza(-24,-6,7,10);b.plaza(-15,-6,5,11);b.plaza(11,-6,5,11)
    b.path((-28,-9),(-17,-9),(-17,-3),(-13,-3))
    b.path((-19,4),(-19,10),(20,10),(20,-11),w=2)
    b.lamps((-17,3),(-10,9),(10,9),(17,2),(17,-5))
    b.flowers((-24,5),(-23,5),(-16,5),(-15,5),(16,-1),(16,0),(16,1),(16,2))
    b.garden((-18,-6),(19,-8),(17,5),(-6,5),(6,5))
    b.grid((21,-2),(-17,7))
    return b

def coffee():
    b=Plan('12','The coffee bend','Fresh cherries pass through the wash barrel and drum roaster before reaching the espresso bar.',.86,1.11,[[-4,-3],[1,-3],[4,2]])
    b.machine('powered-gatherer',-21,-6,d=E)
    b.machine('powered-gatherer',-21,-1,d=E)
    b.belt('coffee-cherry',(-19,0),(-19,-7),(-14,-7))
    b.collect(-15,-8,N)
    b.arm(-13,-7,E)
    b.machine('churn',-11,-7,'green-coffee')
    b.feedpipe('spring-water',-11,-9,-12)
    b.arm(-9,-7,E)
    b.belt('green-coffee',(-8,-7),(-6,-7),(-6,-9),(6,-9),(6,-6),(8,-6))
    b.arm(9,-6,E)
    b.machine('roaster',11,-6,'roasted-coffee')
    b.arm(11,-4,S)
    b.belt('roasted-coffee',(11,-3),(11,2),(14,2));b.arm(15,2,E)
    b.machine('espresso-bar',17,2,'espresso')
    b.feedpipe('spring-water',16,0,-3)
    b.arm(19,2,E)
    b.belt('espresso',(20,2),(22,2),(22,7),(18,7))
    b.collect(17,7,W)
    b.patch('coffee-cherry',-23,-4,7,8)
    b.path((8,-13),(8,5),(15,5),(15,10),(28,10),w=2)
    b.path((-16,-12),(-16,2),(-13,2))
    b.plaza(16,1,6,4)
    b.flowers((15,4),(16,4),(17,4),(20,5),(20,6),(-16,3))
    b.lamps((-15,-4),(10,5),(19,4))
    b.garden((-13,3),(11,7),(23,4),(24,-4))
    b.grid((-12,0),(20,-5))
    return b

def grapes():
    b=Plan('14','Purple terraces','Four vineyards send grapes down winding belts to the presses. Prunings collect in crates.',.15,1.08,[[-3,-2],[-2,4],[5,3]])
    for x in (-22,-12):
        for y in (-6,3):
            b.machine('vineyard',x,y,'grape')
            b.feeder(x-3,y,E,'compost')
            b.arm(x+3,y,E,'grape')
            b.collect(x+2,y+3,S,'firewood')
        b.feedpipe('spring-water',x,-9,-12)
        b.add('copper-pipe',x,0,fluid='spring-water')
        b.tank(x-1,-2,"spring-water")
    b.belt('grape',(-18,-7),(-18,9),(6,9),(6,7),(10,7),(10,1),(11,1))
    b.belt('grape',(-8,-7),(-8,7),(4,7),(4,5),(8,5),(8,-6),(11,-6))
    for y in (-6,1):
        b.machine('fruit-press',14,y,'grape-must')
        b.arm(12,y,E)
        b.collect(16,y,E,'pomace')
        b.pipe('grape-must',(14,y+2),(14,y+3),(19,y+3))
        b.tank(21,y+4)
    b.path((-30,12),(23,12),(23,-13),w=2)
    b.path((-6,4),(-6,-11),(23,-11),w=2)
    b.path((11,-11),(11,-8),(15,-8))
    b.flowers((10,-8),(10,-9),(17,-8),(16,-8),(-16,11),(-15,11),(-14,11))
    b.garden((-2,-8),(2,-8),(6,-8),(20,-8),(-10,11))
    b.flowers((-6,5),(-5,5),(12,6),(13,6),(14,6),(22,0))
    b.garden((17,8),(20,8),(-6,-6),(-5,-3))
    b.lamps((12,5),(18,-8))
    b.grid((15,10),(-21,11))
    return b


def sugar():
    b=Plan('16','The sugar shore','Beets head east along the river. Pulp leaves for the dairy while syrup feeds the second pan.',.79,1.14,[[-4,-2],[3,0],[6,4]])
    for y in (-6,0):b.machine('powered-gatherer',-17,y,d=E)
    b.belt('sugar-beet',(-15,1),(-15,-8),(-6,-8),(-6,-10),(6,-10),(6,-5),(11,-5),density=2)
    b.arm(12,-5,E)
    b.machine('sugar-boiler',14,-5,'beet-syrup')
    b.feedpipe('spring-water',14,-7,-10)
    b.arm(16,-5,E,'beet-pulp')
    b.belt('beet-pulp',(17,-5),(21,-5),(21,-2),(34,-2))
    b.collect(35,-2,E)
    b.pipe('beet-syrup',(14,-3),(14,1))
    b.machine('sugar-boiler',14,3,'sugar')
    b.arm(12,3,W)
    b.belt('sugar',(11,3),(8,3),(8,6),(-7,6),(-7,4),(-11,4))
    b.collect(-12,4,W)

    b.path((-22,8),(15,8),(15,6),(27,6),w=2)
    b.lamps((-13,6),(9,7),(16,5))
    b.flowers((-10,7),(-9,7),(12,7),(13,7),(20,5))
    b.garden((-6,3),(5,2),(22,4))
    b.grid((-9,-3),(19,2))
    b.patch('sugar-beet',-20,-2,9,9)
    return b

def ale():
    b=Plan('18','Last orders','The malt ovens feed a copper kettle. Draff leaves for the cows and ale jugs roll past the lanterns.',.385,1.17,[[-4,-2],[-1,3],[4,2]])
    for y in (-5,2):
        b.machine('brick-oven',-16,y,'malt')
        b.feeder(-18,y,E,'wheat')
        b.feeder(-18,y+1,E,'firewood')
        b.arm(-14,y,E)
    b.belt('malt',(-13,3),(-13,-8),(7,-8),(7,-5),(11,-5))
    b.arm(12,-5,E)
    b.machine('brew-kettle',14,-5,'wort')
    b.feedpipe('spring-water',14,-7,-10)
    b.arm(16,-5,E,'draff')
    b.belt('draff',(17,-5),(24,-5),(24,-9),(30,-9),density=.5)
    b.collect(31,-9,E)
    b.pipe('wort',(14,-3),(14,0))
    b.machine('fermenting-tub',15,2,'valley-ale')
    b.feeder(17,2,W,'clay-jug');b.feeder(17,1,W,'levain')
    b.arm(15,4,S,'valley-ale')
    b.belt('valley-ale',(15,5),(15,8),(-11,8),(-11,5),(-19,5))
    b.collect(-20,5,W)
    b.plaza(-20,-7,10,14);b.plaza(11,-6,10,13)
    b.path((-24,11),(25,11),w=2)
    b.path((-9,-10),(-9,6),(12,6),w=2)
    b.lamps((-19,-7),(-17,-1),(-19,4),(-12,4),(-8,-7),(-5,6),(4,6),(11,6),(18,5),(18,-3),(10,-6),(-4,11),(4,11),(13,11))
    b.garden((-14,10),(-6,10),(7,10),(20,9),(22,0))
    b.flowers((-15,4),(-14,4),(-12,2),(-12,1),(11,4),(12,4),(18,4),(19,4),(20,4))
    b.grid((-22,0),(22,4))
    return b

def cake():
    b=Plan('19','The finishing room','Jam and sponge meet at two decorating tables. Separate cream and chocolate pipes feed each cake stand.',.03,1.08,[[0,1],[-5,-1],[6,-2]])
    b.machine('sugar-boiler',-15,-6,'cherry-jam')
    b.feeder(-17,-6,E,'cherry')
    b.feeder(-17,-5,E,'sugar')
    b.arm(-13,-6,E)
    b.belt('cherry-jam',(-12,-6),(-12,-10),(10,-10),(10,0),(24,0),marble=True)
    b.machine('tunnel-oven',-15,6,'sponge')
    b.feedpipe('cake-batter',-15,3,1)
    b.arm(-12,6,E)
    b.belt('sponge',(-11,6),(-11,9),(8,9),(8,1),(23,1),marble=True)
    for x in (13,21):
        b.machine('decorating-table',x+1.5,-3.5,'banquet-cake')
        b.feedpipe('vanilla-cream',x,-6,-8)
        b.feedpipe('chocolate',x+3,-6,-8)
        b.add('ladle-arm',x+2,-1,S)
        b.arm(x+3,-1,N)
        b.arm(x+4,-3,E,'banquet-cake')
    b.belt('banquet-cake',(18,-3),(18,-12),(26,-12),(26,-3),(30,-3),density=.5)
    b.collect(31,-3,E)
    b.plaza(-19,-8,9,5)
    b.path((-21,-13),(-21,11),(26,11),w=2)
    b.path((12,4),(25,4),(25,11),w=2)
    b.lamps((-18,-3),(-19,2),(12,4),(21,4))
    b.flowers((-15,-3),(-14,-3),(-13,-3),(13,3),(14,3),(15,3),(21,3),(22,3),(23,3))
    b.garden((-19,8),(-8,4),(15,7),(21,7),(23,8))
    b.grid((-23,5),(-9,-3),(17,8))
    return b

SCENES=(mill,bread,market,dairy,praline,coffee,grapes,sugar,ale,cake)




