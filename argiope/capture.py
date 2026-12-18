"""One-way authoring adapter for existing HTML instruments. Never run on build."""
from html.parser import HTMLParser
import re
import json
from mendel.page import MEASUREMENTS

from mendel.experiment import ROOT, SLUG, load, require
from pandora.ship import encode
from .render import LEGACY


class Writer(HTMLParser):
    def __init__(self, source, scan_only=False):
        self.scan_only = scan_only
        super().__init__(convert_charrefs=False)
        self.starts = [0] + [m.end() for m in re.finditer('\n', source)]
        self.source = source
        self.fields = {}
        self.counts = {}
        self.initial = {}
        self.scripts = []
        self.chunks = []
        self.cursor = 0
        self.tag = ''
        self.feed(source)
        self.close()
        self.layout = ''.join(self.chunks) + source[self.cursor:]

    def slot(self, group, name, value, offset=0):
        if self.scan_only:
            return
        line, column = self.getpos()
        start = self.starts[line-1] + column + offset
        require(start >= self.cursor and self.source.startswith(value, start), 'ambiguous slot')
        table = getattr(self, group)
        key = name
        n = self.counts.get(name, 1)
        while key in table:
            n += 1
            key = f'{name}-{n}'
        self.counts[name] = n
        table[key] = value
        self.chunks.extend([self.source[self.cursor:start], f'@@AG:{group}:{key}@@'])
        self.cursor = start + len(value)

    def handle_starttag(self, tag, attrs):
        self.tag = tag
        a = dict(attrs)
        if tag == 'script' and a.get('src'):
            self.scripts.append(a['src'])
        if tag == 'input' and a.get('type') in ('range', 'number'):
            raw = self.get_starttag_text()
            m = re.search(r"""\svalue\s*=\s*['"]?(-?(?:\d+\.?\d*|\.\d+))(?=['"\s/>])""", raw, re.I)
            if m and m[1] == a.get('value') and raw[:m.start()].count('"') % 2 == raw[:m.start()].count("'") % 2 == 0:
                name = re.sub('[^a-zA-Z0-9_-]', '-', a.get('id') or a['type'])
                self.slot('initial', name, m[1], m.start(1))

    def handle_endtag(self, tag):
        self.tag = ''

    def handle_data(self, data):
        if self.tag in ('title','h1','h2','h3','p','button','label','summary','figcaption','option'):
            value = data.strip()
            if value and not any(c in value for c in '<>&'):
                self.slot('fields', self.tag, value, data.index(value))


def capture(key, source, routes, root=ROOT):
    require(SLUG.fullmatch(key) and source.strip(), 'invalid instrument')
    require('@@AG:' not in source, 'reserved template token')
    if routes[0]['path'] == '':
        source = re.sub(r'<!-- ag:library -->.*?<!-- /ag:library -->', '<!-- ag:library -->', source, flags=re.S)
        source = re.sub(r'(<!-- cc:cards \w+ -->).*?(<!-- /cc:cards \w+ -->)', r'\1\2', source, flags=re.S)
    w = Writer(source)
    genome = dict(version=1, id=key, routes=routes, scripts=w.scripts, initial=w.initial, fields=w.fields)
    for name, marker in MEASUREMENTS.get(key, {}).items():
        require(w.layout.count(marker) == 1, f'{key}: expected one {marker}')
        start = w.layout.index(marker) + len(marker)
        _, length = json.JSONDecoder().raw_decode(w.layout[start:])
        genome.setdefault('measurements', {})[name] = w.layout[start:start+length]
        w.layout = w.layout[:start] + f'@@AG:measurements:{name}@@' + w.layout[start+length:]
    for folder, ext, data in [('experiments/site', '.json', encode(genome)),
                              ('argiope/instruments', '.tpl', w.layout)]:
        path = root / folder / (key + ext)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding='utf8', newline='\n')


def migrate(root=ROOT):
    from mendel.page import target
    registry = load(root/'docs/pages.json')
    groups = {}
    order = []
    native = []
    for row in registry.pop('pages'):
        if row.get('generator') == 'argiope':
            continue
        path = row['path']
        order.append(path)
        if path in LEGACY.values():
            native.append(row)
        else:
            groups.setdefault(target(path), []).append(row)
    instruments = {}
    for output, rows in groups.items():
        key = re.sub('[^a-z0-9]+','-',output[:-5]).removesuffix('-index')
        key = 'site-' + key
        require(key not in instruments, key)
        instruments[key] = output
        capture(key, (root/'docs'/output).read_text(encoding='utf8'), rows, root)
    config = dict(levels=registry['levels'], order=order, native=native, instruments=instruments)
    (root/'argiope/site.json').write_text(encode(config), encoding='utf8', newline='\n')


if __name__ == '__main__':
    require(not (ROOT/'argiope/site.json').exists(), 'site already migrated')
    migrate()
