"""Tea during the orchard, coffee after roasting, a short final service."""
TEA=['green-tea','black-tea','apple-tea','milk-tea','cherry-tea','blossom-tea']
COFFEE=['espresso','milk-coffee','mocha','caramel-coffee','vanilla-coffee','spirit-coffee']
CUPS=TEA+COFFEE
FINAL=COFFEE[-2:]+TEA[-2:]
def add(i,m,r,b,t,techs,edible,sell,export,patches,feast):
    i('tea-leaf','Wild tea leaves','raw',150,2,'Three pointed leaves and an unopened tip')
    i('rolled-tea','Rolled tea','food',200,2,'Twists of oxidised tea in a bamboo tray')
    i('coffee-cherry','Coffee cherries','raw',80,3,'Ripe red berries in tight bunches on a branch')
    i('green-coffee','Washed beans','food',200,3,'Pale beans in a wooden scoop')
    i('roasted-coffee','Roasted coffee','food',200,3,'Split dark beans spilling from a sack')
    for n,title,p,look,bonus,seconds in [
        ('green-tea','Green tea',2,'A celadon bowl with two fresh leaves',.12,100),
        ('black-tea','Black tea',2,'Amber tea in a handled glass with pierced brass',.16,110),
        ('apple-tea','Apple tea',2,'A red stoneware cup and a green apple slice',.18,130),
        ('milk-tea','Milk tea',2,'Creamy tea in a blue pouring jug',.20,145),
        ('cherry-tea','Cherry tea',4,'A ruby infusion and two cherries on the rim',.28,190),
        ('blossom-tea','Vanilla blossom tea',4,'A flowered teapot with a pale vanilla orchid',.32,230),
        ('espresso','Espresso',3,'A black demitasse with crema and roasted beans',.32,55),
        ('milk-coffee','Milk coffee',3,'A tall layered glass of pale coffee and foam',.28,100),
        ('mocha','Mocha',3,'A cocoa cup with cream and chocolate curls',.33,120),
        ('caramel-coffee','Caramel coffee',3,'A copper mug with caramel drizzled over foam',.36,135),
        ('vanilla-coffee','Vanilla cream coffee',4,'An ivory cup with piped cream and black vanilla pods',.40,165),
        ('spirit-coffee','Stillhouse coffee',4,'Dark coffee under a collar of cream in a stemmed glass',.42,180)]:
        i(n,title,'drink',200,p,look)
        edible[n]=(bonus,seconds)
    sell.extend(CUPS)
    export.extend(CUPS)
    patches.update({'tea-leaf':(5,2,.65,'#92e24b'),'coffee-cherry':(5,2,.75,'#f34827')})
    m('samovar','Orchard samovar',3,2,'oven','A fluted copper urn, a blue teapot and a tap above a tea glass.',kw=85,power='line',speed=1,cats=['steeping'],fluid_in=2,moves='The tap opens over the cup and steam escapes at the lid')
    m('espresso-bar','Lever espresso bar',3,3,'oven','An enamel bar with a bean hopper, pressure gauge and twin brass groups.',kw=155,power='line',speed=1,cats=['espresso'],fluid_in=2,moves='Two levers work their pistons in turn as espresso runs into the cups')
    b('samovar',{'copper-sheet':16,'copper-pipe':4,'hearth-brick':6,'mixer-motor':1})
    b('espresso-bar',{'copper-sheet':22,'copper-pipe':6,'thermostat':2,'mixer-motor':2,'salt-glass':4})
    r('rolled-tea','pastry',6,{'tea-leaf':8},{'rolled-tea':4},2)
    r('green-coffee','washing',6,{'coffee-cherry':8,'spring-water':20},{'green-coffee':4},3)
    r('roasted-coffee','roasting',8,{'green-coffee':4},{'roasted-coffee':4},3)
    for j,(n,extra) in enumerate(zip(TEA,[{}, {}, {'apple':2},{'milk':20},{'cherry':4,'sugar':1},{'vanilla':1,'sugar':2,'apple':2}])):
        r(n,'steeping',6+2*j,{'tea-leaf' if not j else 'rolled-tea':4,'spring-water':40,**extra},{n:4},2 if j<4 else 4)
    for j,(n,extra) in enumerate(zip(COFFEE,[{}, {'milk':24},{'chocolate':20,'sugar':1},{'cream':12,'caramel':2},{'vanilla-cream':20,'sugar':1},{'raw-spirit':10,'butter':1,'sugar':2}])):
        r(n,'espresso',6+2*j,{'roasted-coffee':4,'spring-water':32,**extra},{n:4},3 if j<4 else 4)
    L,T,P='country-loaf','orchard-tart','praline-box'
    def perk(kind,n):return dict(type=kind,modifier=n)
    t('tea-house','Orchard tea',18,[L],['pastry-making'],['samovar','green-tea','rolled-tea','black-tea'],'Follow the green leaf east. Steep fresh leaves straight away or roll them on a pastry table for black tea.')
    t('tea-break','Tea break',20,TEA[:2],['tea-house'],['apple-tea','milk-tea'],'Unlock apple tea and milk tea. Gather by hand 25% faster.',effect=perk('character-mining-speed',.25))
    t('tea-basket','Travelling basket',20,TEA[2:4],['tea-break'],[],'Carry ten extra stacks on a gathering trip.',effect=perk('character-inventory-slots-bonus',10))
    t('coffee-house','Coffee roasting',24,[T],['roasting','tea-basket'],['green-coffee','roasted-coffee','espresso-bar','espresso','milk-coffee'],'Follow the red coffee cherries west. Wash them in a churn, roast the beans and pull a shot at the bar.')
    t('barista','The barista',24,COFFEE[:2],['coffee-house','conching','caramel'],COFFEE[2:4],'Add chocolate or caramel to coffee and craft 25% faster by hand.',effect=perk('character-crafting-speed',.25))
    t('coffee-break','Coffee break',28,COFFEE[2:4],['barista'],[],'Tongs and ladles pick up one more item.',effect=perk('inserter-stack-size-bonus',1))
    t('evening-tea','Evening tea',16,TEA[2:4],['tea-basket','cherry-trees','vanilla-vines'],TEA[4:],'Steep cherries or vanilla with rolled tea for the closing round.')
    t('evening-coffee','Stillhouse coffees',16,COFFEE[2:4],['coffee-break','distilling','vanilla-vines'],COFFEE[4:],'Finish coffee with vanilla cream or a measure of spirit and a pat of butter.')
    t('after-dinner','After-dinner service',28,FINAL,['evening-tea','evening-coffee'],[],'Carry ten extra stacks to the banquet and save twenty of each cup for the last round.',effect=perk('character-inventory-slots-bonus',10))
    grand=next(t for t in techs if t['id']=='the-grand-banquet')
    grand['req'].append('after-dinner')
    grand['desc']='Taste four dishes and all five cellar drinks. Serve four sittings in any order, then finish with five rounds of coffee and tea.'
    feast['sittings'].append(dict(id='cups',name='Coffee and tea',courses=5,t=10,inp={k:4 for k in FINAL}))

def goals(old):
    new=[]
    def add(p,k,n,s,m):new.append((str(p),k,n,s,m.split()))
    for g in old:
        p,k,n,s,m=g
        if k=='sugar-beet':
            add(2,'tea-leaf',140,'Gather a first load of tea at the eastern leaf.','gatherer conveyor')
            add(2,'green-tea',20,'Steep fresh leaves with water in a samovar.','samovar spring-pump')
            add(2,'rolled-tea',60,'Roll leaves on a pastry table for the next three teas.','pastry-table')
            add(2,'black-tea',20,'Brew black tea from the rolled leaves.','samovar')
            add(2,'apple-tea',20,'Steep rolled leaves with apples.','orchard samovar')
            add(2,'milk-tea',20,'Pipe milk to the second inlet for milk tea.','dairy-barn samovar')
        if k=='praline' and n==12:
            add(3,'coffee-cherry',208,'Run a conveyor home from the western coffee field.','powered-gatherer gatherer conveyor')
            add(3,'green-coffee',104,'Wash coffee cherries with water in a churn.','churn spring-pump')
            add(3,'roasted-coffee',104,'Roast the washed beans in a drum roaster.','roaster')
            add(3,'espresso',24,'Pull espresso with beans and spring water.','espresso-bar')
            add(3,'milk-coffee',24,'Pipe milk into the bar for milk coffee.','espresso-bar dairy-barn')
            add(3,'mocha',28,'Add chocolate and sugar for mocha.','espresso-bar conche sugar-boiler')
            add(3,'caramel-coffee',28,'Sweeten coffee with cream and caramel.','espresso-bar churn sugar-boiler')
        if k=='banquet-cake' and n>1:
            add(4,'cherry-tea',48,'Steep cherry tea for research and the last round.','orchard sugar-boiler samovar')
            add(4,'blossom-tea',48,'Add vanilla, sugar and apples for blossom tea.','glasshouse orchard samovar')
            add(4,'vanilla-coffee',48,'Make vanilla cream coffee for the final guests.','stand-mixer espresso-bar')
            add(4,'spirit-coffee',48,'Enrich coffee with spirit, butter and sugar.','pot-still churn espresso-bar')
        if k=='courses':
            add(4,k,60,'Serve four sittings of fifteen in any order.','grand-banquet')
            add(4,k,65,'Choose Coffee and tea for five closing rounds.','grand-banquet')
        else:new.append(g)
    return new
