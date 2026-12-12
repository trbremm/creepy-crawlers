"""Package the local BOLT replay as a single offline file."""
from pathlib import Path
import re
import sys

folder = Path(__file__).resolve().parents[1]/'docs/bolt'


def inline(match):
    name, attrs = match.groups()
    body = (folder/name).read_text(encoding='utf8').replace('</script>', r'<\/script>')
    return f'<script{attrs}>{body}</script>'


def export():
    page = (folder/'echo.html').read_text(encoding='utf8')
    css = (folder/'../style/pyro.css').read_text(encoding='utf8')
    page = page.replace('<link rel="stylesheet" href="../style/pyro.css">', '<style>'+css+'</style>')
    page = page.replace('<link rel="icon" href="icon.png">','')
    page = re.sub(r'<a class="cc-home".*?</a>', '', page)
    page = page.replace('<a href="./">BOLT</a>', 'BOLT')
    page = re.sub(r'<a href="ear.html">.*?</a> · <a .*?</a>', '', page)
    return re.sub(r'<script src="([^"]+)"([^>]*)></script>', inline, page)


if __name__=='__main__':
    with Path(sys.argv[1]).open('x',encoding='utf8',newline='\n') as target:
        target.write(export())
