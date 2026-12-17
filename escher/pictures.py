"""Stage the selected pens on a wood plate. No page identifiers in the renderer."""
from .ink import (BLUE, HIDE, INK, PALE, RED, Random, ball, bug, dot, eye, fish, fly,
                  ground, group, hopper, lamp, octopus, oval, path, shell, shade,
                  sphere, spider, tube, waves, web)


def animal(name, action):
    if name == 'arm':
        d = ('M-64 14C-8 39 42 23 43 -7C46 -37 6 -36 2 -12Q-1 6 16 6'
             if action == 'curl' else 'M-64 14Q0 -22 60 4')
        return tube(d,13)+path(d,4,stroke='#925328',extra='stroke-dasharray="1 7"')
    if name == 'walker':
        return (ball(8,-38,9)+tube('M4 -28L-4 3 -23 20 -29 39 -19 40M-4 3L17 14 29 37 40 37M4 -23L-19 -15 -29 0M4 -23L21 -6 33 -19',7)
                +''.join(dot(x,y,3) for x,y in [(4,-23),(-4,3),(-23,20),(17,14),(21,-6),(-19,-15)]))
    if name == 'pair':
        return group(-40,0,.8,sphere())+group(84,0,.8,sphere())
    pens = dict(fly=fly,fish=fish,bug=lambda:bug(action=='bend'),pillbug=shell,
                kraken=octopus,hopper=hopper,sphere=sphere,spider=spider)
    return pens[name]() if name in pens else ''


def scenery(prop,body):
    if prop == 'fruit':
        return (path('M0 5Q-4 -15 6 -29M3 -21Q18 -34 26 -20Q10 -15 3 -21',2,'#909258')
                +path('M0 -9C-36 -26 -23 29 -6 24Q0 21 6 24C27 26 33 -24 0 -9Z',2,RED)
                +shade(1,6,21,17)+path('M-16 5q-1 -9 6 -10',3,stroke=PALE))
    if prop == 'moth':
        wings = path('M0 0Q-42 -41 -28 -5L-19 10 0 4Q29 21 30 -9Q32 -37 0 0Z',1.7,HIDE)
        return wings+oval(0,0,4,15,INK)+dot(-18,-5,4)+dot(18,-5,4)
    if prop == 'shelter':
        return (path('M-38 28Q-35 -22 2 -29Q35 -27 39 28Z',2,HIDE)
                +path('M-23 28Q-20 -19 2 -14Q23 -14 24 28Z',1.8,INK)
                +path('M-32 6l12 -24m-2 9 10 -14m26 6 13 22m-14 -14 17 33',1))
    if prop == 'web':
        return group(-7,-8,.94,web())
    if prop == 'lamp':
        return lamp()
    if prop == 'lamps':
        return group(-23,-19,.89,lamp())+group(17,7,.82,lamp())
    if prop == 'beacon':
        return path('M-11 30L0 -14 11 30ZM-7 12l14 7m-13 0 11 -7',2,HIDE)+ball(0,-18,8,RED)
    if prop == 'pond':
        return (group(-6,-19,.58,octopus())+group(12,18,1,oval(0,0,15,9,RED)
                +path('M-12 0l-12 -7 -3 -12M12 0l12 -7 3 -12M-11 4l-10 8m16 -6 -5 9m15 -9 5 9m1 -11 10 8',2)
                +dot(-5,-5,2)+dot(5,-5,2)+ball(-27,-17,5,RED)+ball(27,-17,5,RED)))
    if prop == 'mirror':
        return (oval(-1,-5,42,37,'#d7dbc3',3)+oval(-1,-5,38,33,'none',1)
                +group(-5,-5,'-.71 .71',body)+path('M-29 -21l13 -12m-5 12 9 -9',2,stroke=PALE))
    if prop == 'paper':
        return group(-6,-6,1,path('M-28 -33h42l13 13v53h-55ZM14 -33v13h13',1.7,PALE)
                     +''.join(path(f'M-18 {y}q6 -5 12 0t{18+y%8} 0',1.4) for y in range(-13,26,8)),9)
    if prop == 'thumper':
        return tube('M-13 24L12 0 19 -29',6)+ball(-15,21,9,RED)+ball(13,0,7)+path('M-31 16l-8 -7m16 0 -3 -11m18 11 5 -10',2)
    if prop == 'logs':
        return ''.join(group(x,y,1,path('M0 -11l35 -11q16 4 3 19L0 11',1.7,HIDE)
                          +oval(0,0,11,11,PALE)+oval(0,0,6,6,'none',1)+dot(0,0)) for x,y in [(-18,17),(5,17),(-8,-5)])
    if prop == 'pit':
        return oval(-6,25,40,9,INK)+path('M-37 25q26 -7 60 0',1,stroke=HIDE)
    if prop == 'ball':
        return group(-33,-9,1,ball(0,0,8,RED))
    return ''


def compose(plan):
    actor,prop,verb = plan.split()
    body = animal(actor,verb)
    x = 79 if prop!='skip' else 114
    y = 63
    if actor in ('walker','kraken'): y=57
    if actor == 'fly': y=63
    if actor == 'arm': x=135
    if actor == 'pair': x=100
    if actor == 'spider': x=68
    if actor == 'sphere': y=69
    if actor == 'pillbug': x,y,body=53,77,group(0,0,.81,body)
    if actor == 'bug': y=72
    if actor == 'hopper': y=69
    if verb == 'leap': x=71
    if verb == 'chase': x+=6
    if verb == 'avoid': body=group(0,0,'-1 1',body)
    s = ''
    if actor in ('sphere','walker','pillbug','hopper','bug','pair'):
        s+=ground()
    if verb == 'swim':
        s+=path('M10 24q14 -6 28 0t28 0t28 0t28 0t28 0t28 0t28 0t25 0M15 99q39 -9 80 0t123 0',1.4,stroke=BLUE)
        s+=oval(122,46,4,fill='none')+oval(128,33,2,fill='none')
    if verb == 'retreat':
        x = 81 if prop=='skip' else 68
        s+=group(x+27,y,1,'<g opacity=".17">'+body+'</g>')
        s+=group(x+54 if actor=='fly' else x,y-11 if actor=='fly' else y,1,path('M27 -32Q-8 -38 -39 -29l10 -9m-10 9 13 4',2,stroke=RED))
    if verb == 'chase' or (verb=='roll' and actor!='pillbug'):
        s+=group(x,y,1,
                 path('M-55 -4q-9 -2 -21 0m17 6h-13m20 6 -12 1',1.8))
    if verb == 'roll' and actor == 'pillbug':
        s+=group(127,81,.73,ball(0,0,23)+path('M-17 13Q-9 -21 17 -10Q30 8 6 11Q-6 10 4 0M-16 -15l8 9M-2 -21l5 11M-22 0l9 4'))
    if verb == 'roll' and actor == 'sphere':
        s+=group(47,69,1,'<g opacity=".35">'+sphere()+'</g>')+path('M150 80q45 -6 69 -48',2,stroke=RED,extra='stroke-dasharray="2 6"')
    if verb == 'glow':
        s+=path('M155 30L110 42 125 73 164 57Z',0,'#e5b24a',extra='opacity=".45"')
    if verb == 'spin':
        s+=path('M13 18Q38 81 126 58',1)
    if verb == 'tug':
        s+=tube('M156 61L215 43',4)+path('M204 36l11 7 -6 11',2,stroke=RED)
    if verb == 'leap':
        s+=path('M97 39Q161 -25 211 84',1.8,stroke=RED,extra='stroke-dasharray="2 6"')+oval(207,96,21,5,HIDE)
    if verb == 'push':
        s+=group(54,39,1,ball(0,0,13,RED)+path('M-33 -5h13m-10 9h11M16 -6l6 -4m-5 13 8 3',2))
    if verb == 'call':
        s+=group(98,0,1,group(0,62,1,waves())+group(43,62,'-1 1',waves()))
    if verb == 'listen':
        s+=group(157,50,'-1 1',waves())
    if verb == 'sweep':
        s+=path('M118 54q17 -30 38 -21M118 55q27 -7 39 4',1.5,stroke=RED,extra='stroke-dasharray="2 4"')
    if verb == 'avoid':
        s+=path('M117 91q29 -12 14 -35',1.5,stroke=RED,extra='stroke-dasharray="2 4"')
    return s+group(190,68,1,scenery(prop,body))+group(x,y,1,body,-12 if verb=='leap' else 0)


def plate(plan):
    rng=Random(73)
    grain=''.join(f'M0 {y}q85 {rng.randrange(-9,6)} 240 -4' for y in range(6,123,9))
    return ('<rect width="240" height="120" rx="8" fill="#f3e1bd" stroke="none"/>'
            +path(grain,.8,extra='opacity=".09"')+compose(plan))


def svg(w,h,inside):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" class="pyro" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'stroke="{INK}" stroke-linejoin="round" stroke-linecap="round" fill="none">\n{inside}\n</svg>\n')


def print_set(out,plans):
    for start,count,name in [(0,20,'panel'),(20,8,'changes')]:
        parts=['<rect width="100%" height="100%" fill="#372218"/>']
        for i in range(count):
            art=plate(plans[start+i])
            (out/f'{start+i+1:02}.svg').write_text(svg(240,120,art),encoding='utf8',newline='\n')
            parts.append(group(10+250*(i%4),10+130*(i//4),1,art))
        (out/(name+'.svg')).write_text(svg(1010,10+130*(count//4),'\n'.join(parts)),encoding='utf8',newline='\n')
