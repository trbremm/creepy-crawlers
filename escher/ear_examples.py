"""Paired demonstrations and separate challenges. No parser generates targets."""
import itertools
import re

SUBJECTS = ['moth', 'fish', 'insect', 'barbell']
MEDIA = ['glass', 'water', 'silver', 'paper']
SIDES = ['left', 'right']
LIGHT = {'upper left':225, 'upper right':315, 'lower left':135, 'lower right':45,
         'left':180, 'right':0}
NUM = 'zero one two three four five six'.split()
VERBS = ['draw', 'show', 'sketch', 'paint']


def scene(subject, **kw):
    return dict(subject=subject, count=1, **kw)


def demonstrations():
    for i, subject in enumerate(SUBJECTS):
        for verb in VERBS:
            yield f'{verb} a {subject}', scene(subject)
            for j, mode in enumerate(MEDIA):
                if i != j:
                    yield f'{verb} a {subject} under {mode}', scene(subject, mode=mode)
        for side, sun in LIGHT.items():
            yield f'draw a {subject} lit from the {side}', scene(subject, sun=sun)
            yield f'show a {subject} with light from the {side}', scene(subject, sun=sun)
            for j, mode in enumerate(MEDIA):
                if i != j:
                    yield f'paint a {subject} under {mode} lit from the {side}', scene(subject, mode=mode, sun=sun)
        for verb in ['show', 'paint']:
            for end in ['', ' and cancel them']:
                plan = scene(subject, mode='water', waves=2)
                if end:
                    plan['cancel']='them'
                if subject != 'fish':
                    yield f'{verb} two ripples over a {subject}{end}', plan
    for name in ['moon moth', 'winged creature', 'jointed fish']:
        for verb in VERBS:
            yield f'{verb} a {name}', scene(dict(moon='moth',winged='insect',jointed='fish')[name.split()[0]])
    for side in SIDES:
        for verb in ['free','release','detach']:
            yield f'{verb} the {side} plate', dict(release=side)
            yield f'show a barbell and {verb} the {side} weight', scene('barbell',release=side)
            for light,sun in LIGHT.items():
                yield f'draw a barbell lit from the {light} and {verb} the {side} weight', scene('barbell',sun=sun,release=side)
                yield f'{verb} the {side} weight and shine light from the {light}', dict(sun=sun,release=side)
    for n in range(1,7):
        for verb in ['move','shift','attach']:
            yield f'{verb} wings to segment {NUM[n]}', dict(mount=n)
            yield f'draw an insect and {verb} the wings to segment {NUM[n]}', scene('insect',mount=n)
    for verb in VERBS:
        for mode in MEDIA:
            yield f'{verb} {mode}', dict(mode=mode)
        yield f'{verb} two waves', dict(mode='water', waves=2)
        yield f'{verb} two waves and cancel them', dict(mode='water', waves=2, cancel='them')
    for s in ['release weight','detach the plate','move wings','show','draw a','cancel it',
              'show three waves','move wings to segment ten','draw a fish and release the left plate',
              'show a moth and move wings to segment one','draw two fish and a moth',
              'paint glass and water','release the plate','show a fish and cancel them']:
        yield s, None


def exam():
    for subject, mode in zip(SUBJECTS, MEDIA):
        for verb in VERBS:
            yield 'pair', f'{verb} a {subject} under {mode}', scene(subject,mode=mode)
        for light,sun in LIGHT.items():
            yield 'pair', f'paint a {subject} under {mode} lit from the {light}', scene(subject,mode=mode,sun=sun)
    for verb, side, light in itertools.product(VERBS, SIDES, SIDES):
        yield 'roles', f'{verb} a barbell with light from the {light} and release the {side} weight', scene('barbell',release=side,sun=LIGHT[light])
    for n in range(1,7):
        yield 'wording', f'Please shift the wings onto segment {NUM[n]}.', dict(mount=n)
    for subject in SUBJECTS:
        yield 'wording', f'Could you sketch a {subject} beneath glass?', scene(subject,mode='glass')
        yield 'wording', f'Light the {subject} from the upper right, please.', scene(subject,sun=315)
        yield 'wording', f'A {subject} in water would be lovely.', scene(subject,mode='water')
    yield 'examples','Draw a moon moth under glass with light from the upper left.',scene('moth',mode='glass',sun=225)
    yield 'examples','Show two ripples over the fish and cancel them.',scene('fish',mode='water',waves=2,cancel='them')
    yield 'examples','Move the wings to segment five.',dict(mount=5)
    yield 'examples','Release the left weight.',dict(release='left')
    for s in ['Release the weight','Cancel them','Move wings to segment fifty','Draw a dragon',
              'Do not draw the fish','Draw glass under a moth','Draw the left weight',
              'Release both weights','Draw a fish and move wings to segment five',
              'Show two ripples and cancel it','Show a moth and a fish','Move the wings to segment zero',
              'Draw the fish without water','Draw a moth under glass and under silver',
              'Draw a moth unless I ask for a fish','Draw two fish and release the right weight']:
        yield 'reject',s,None


def tokens(text):
    return re.findall('[a-z0-9]+',text.lower())
def fresh():
    for verb,action,first in itertools.product(VERBS,['free','detach'],[True,False]):
        for light,weight in [('left','right'),('right','left')]:
            lamp=f'light from the {light}'
            release=f'{action} the {weight} weight'
            extra=f'with {lamp} and {release}' if first else f'and {release} and {lamp}'
            yield 'fresh',f'{verb} a barbell {extra}',scene('barbell',release=weight,sun=LIGHT[light])
