"""Direct access to the existing twin console on an explicitly selected LAN."""
from ipaddress import ip_interface,ip_address
from pathlib import Path
import os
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
    import json
    addr=interface(value)
    directory=settings(port)
    directory.mkdir(parents=True,exist_ok=True)
    file=directory/'lan.json'
    temp=file.with_suffix('.tmp')
    temp.write_text(json.dumps(dict(address=str(addr))),encoding='utf8')
    temp.replace(file)


def attach(local):
    import json
    from http.server import ThreadingHTTPServer
    config=settings(local.server_port)/'lan.json'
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
    Thread(target=lan.serve_forever,daemon=True).start()
    return lan


if __name__=='__main__':
    import sys
    prepare(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 8735)
