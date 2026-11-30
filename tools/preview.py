#!/usr/bin/env python3
"""Servidor local de teste; o GitHub Pages não precisa executar este arquivo."""
import argparse,http.server,os,pathlib
p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=int(os.environ.get('PORT',4173)));p.add_argument('--host',default='0.0.0.0');a,_=p.parse_known_args();root=str(pathlib.Path(__file__).resolve().parent.parent)
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=root,**kwargs)
http.server.ThreadingHTTPServer((a.host,a.port),Handler).serve_forever()
