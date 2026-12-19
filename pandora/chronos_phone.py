"""Opt-in second listener for the existing twin console. Keep pairing data local."""
from hashlib import sha256
from http.cookies import SimpleCookie,CookieError
from ipaddress import ip_interface,ip_address
from pathlib import Path
import os
import secrets
from threading import Thread


def settings(port):
    return Path(os.environ.get('LOCALAPPDATA',Path.home()))/'CreepyCrawlers'/'CompassPhone'/str(port)


def interface(value):
    address=ip_interface(value)
    if address.version!=4 or not any(address.ip in ip_interface(net).network for net in
            ('192.168.0.0/16','10.0.0.0/8','172.16.0.0/12')) or address.network.prefixlen<16:
        raise ValueError('Specify a private IPv4 LAN with its subnet prefix')
    return address


def prepare(value,port):
    import segno
    import io,json
    addr=interface(value)
    secret=secrets.token_urlsafe(32)
    url=f'http://{addr.ip}:{port}/pair/{secret}'
    out=io.BytesIO()
    segno.make_qr(url).save(out,kind='svg',scale=5,xmldecl=False)
    directory=settings(port)
    directory.mkdir(parents=True,exist_ok=True)
    file=directory/'access.json'
    temp=file.with_suffix('.tmp')
    temp.write_text(json.dumps(dict(address=str(addr),key=secret,qr=out.getvalue().decode())),encoding='utf8')
    temp.replace(file)


def attach(local):
    import json
    from http.server import ThreadingHTTPServer
    config=settings(local.server_port)/'access.json'
    if not config.exists():
        return None
    data=json.loads(config.read_text(encoding='utf8'))
    addr=interface(data['address'])
    class LAN(ThreadingHTTPServer):
        def verify_request(self,request,client_address):
            return ip_address(client_address[0]) in addr.network
    try:
        lan=LAN((str(addr.ip),local.server_port),local.RequestHandlerClass)
    except OSError as exc:
        print('Phone listener unavailable',exc,flush=True)
        return None
    lan.host=f'{addr.ip}:{local.server_port}'
    lan.session=local.session
    lan.supervised=local.supervised
    lan.token=local.token
    lan.controller=local
    lan.pair_key=data['key']
    lan.cookie=sha256(('chronos:'+lan.pair_key).encode()).hexdigest()
    local.pair_page=f"""<!doctype html><meta name="viewport" content="width=device-width">
    <title>Pair phone | Yin &amp; Yang</title>
    <body style="background:#07121d;color:#e3edf6;text-align:center;font:16px system-ui;padding:5vh 0">
    <h1>Yin &amp; Yang</h1><p>Scan on the same Wi-Fi to open the controls.</p>
    <div style="background:white;padding:10px;display:inline-block">{data['qr']}</div>
    <p>http://{lan.host}/</p><p>Keep this pairing code private.</p>
    <a style="color:#77e6fc" href="/">Return to the observatory</a>"""
    Thread(target=lan.serve_forever,daemon=True).start()
    return lan


def paired(handler):
    if not hasattr(handler.server,'pair_key'):
        return True
    try:
        item=SimpleCookie(handler.headers.get('Cookie','')).get('chronos_phone')
    except CookieError:
        return False
    return bool(item and secrets.compare_digest(item.value.encode(),handler.server.cookie.encode()))


def allow_get(handler):
    server=handler.server
    if handler.path=='/phone' and hasattr(server,'pair_page'):
        handler.reply(200,server.pair_page.encode(),'text/html')
        return False
    if hasattr(server,'pair_key') and secrets.compare_digest(
            handler.path.encode(),('/pair/'+server.pair_key).encode()):
        handler.send_response(303)
        handler.send_header('Location','/')
        handler.send_header('Set-Cookie',f'chronos_phone={server.cookie}; Max-Age=2592000; HttpOnly; SameSite=Lax; Path=/')
        handler.send_header('Cache-Control','no-store')
        handler.send_header('Referrer-Policy','no-referrer')
        handler.end_headers()
        return False
    if paired(handler):
        return True
    handler.reply(403,b"""<!doctype html><meta name="viewport" content="width=device-width">
        <body style="background:#07121d;color:white;font:18px system-ui;padding:10%">
        <h1>Yin &amp; Yang</h1><p>Open http://127.0.0.1:8735/phone on the computer running the dashboard.
        Scan its QR code with this phone to pair.</p>""",'text/html')
    return False


if __name__=='__main__':
    import sys
    prepare(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 8735)
