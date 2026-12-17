"""Validate data-only genomes against trusted instrument slots and routes."""
import re
import json
from .experiment import require, string

TOKEN = re.compile(r'@@AG:(fields|initial|measurements):([a-zA-Z0-9_-]+)@@')


# Only these reviewed instruments accept serialized data inside their scripts.
MEASUREMENTS = {
    'site-volume-couriers': {'table': 'const table=', 'genes': ',genes='},
    'site-volume-colonies': {'locus': 'const locus='},
    'site-lab': {'weights': 'const W = '},
    'site-water': {'summary': 'const RES = '},
    'site-bolt-listen-twice': {'trials': 'const data='},
    'site-hive': {'messages': 'const data='},
}


def target(path):
    require(isinstance(path, str) and re.fullmatch(r'(?:[\w-]+/)*(?:[\w-]+(?:\.[\w-]+)*\.html)?', path),
            f'invalid route {path}')
    return path if path.endswith('.html') else path + 'index.html'


def validate_page(g, key, output, layout):
    ports = MEASUREMENTS.get(key, {})
    extra = {'measurements'} if ports else set()
    require(set(g) == extra | {'version','id','routes','scripts','fields','initial'} and
            g['id'] == key and type(g['version']) is int and g['version'] == 1, key)
    require(g['routes'] and isinstance(g['routes'], list), key)
    for p in g['routes']:
        require(target(p['path']) == output and p['rank'] in ('feature','card','archive','sub','skip'),
                f'{key}: incorrect output')
        for field in ('card','image'):
            if field in p:
                require(re.fullmatch(r'(?:[\w-]+/)*[\w-]+\.\w+', p[field]), key)
    require(isinstance(g['scripts'], list) and all(map(string,g['scripts'])), key)
    slots = TOKEN.findall(layout)
    require(layout.count('@@AG:') == len(slots) and len(set(slots)) == len(slots), key)
    data = g.get('measurements', {})
    require(set(data) == ports.keys() == {k for section,k in slots if section == 'measurements'}, key)
    for name, value in data.items():
        require(ports[name]+'@@AG:measurements:'+name+'@@' in layout and string(value)
                and not re.search(r'</?script|<!--', value, re.I), f'{key}: unsafe measurement')
        json.loads(value)
    for group in ('fields', 'initial'):
        require(isinstance(g[group], dict) and set(g[group]) == {k for section,k in slots if section == group},
                f'{key}: incorrect {group} slots')
        for v in g[group].values():
            require(string(v) and (group != 'initial' or re.fullmatch(r'-?(?:\d+\.?\d*|\.\d+)',v)),
                    f'{key}: invalid {group} value')
