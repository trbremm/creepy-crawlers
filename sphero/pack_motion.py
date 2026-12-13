"""Pack the motion bench for offline transfer without any external assets."""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[1]
folder = root/'docs/frankenbolt'
name='loops' if '--loops' in sys.argv else 'motion'
page = (folder/(name+'.html')).read_text(encoding='utf-8-sig')
page = page.replace('<link rel="stylesheet" href="../style/pyro.css">',
                    '<style>'+(folder/'../style/pyro.css').read_text(encoding='utf-8')+'</style>')
page = page.replace('<link rel="stylesheet" href="../style/site.css">', '')
page = page.replace('<script src="../style/site.js" defer></script>', '')
def inline(match):
    code = (folder/match[1]).read_text(encoding='utf-8-sig').replace('</script', r'<\/script')
    return '<script'+match[2]+'>'+code+'</script>'
page = re.sub(r'<script src="([^"]+)"([^>]*)></script>', inline, page)
page = page.replace('href="../index.html"', 'href="#stage"').replace('Back to the home page','Back to the bench')
page = page.replace('<a href="ear.html">Grow a listening ear</a>', '<small>Portable edition</small>')
page = page.replace('<a href="motion.html">Back to the motion bench</a>', '<small>Portable edition</small>')
page = page.replace('<p><a href="loops.html">Grow loops that listen to your taps</a></p>', '')
(root/'sphero/results'/('frankenbolt-'+name+'.html')).write_text(page, encoding='utf-8')
