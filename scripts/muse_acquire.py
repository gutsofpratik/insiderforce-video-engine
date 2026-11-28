"""Acquire original public images/inline brand SVG for Muse, preserving source provenance."""
from __future__ import annotations
import argparse
import hashlib
import io
import ipaddress
import json
from pathlib import Path
import re
import socket
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
def public_url(url):
    parsed=urllib.parse.urlsplit(url)
    if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password:raise ValueError('Use a direct public HTTPS source')
    for result in socket.getaddrinfo(parsed.hostname,parsed.port or 443,type=socket.SOCK_STREAM):
        if not ipaddress.ip_address(result[4][0]).is_global:raise ValueError('Asset source must be public')
    return url
class PublicRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):return super().redirect_request(req,fp,code,msg,headers,public_url(newurl))
def acquire(request,namespace):
    if not re.fullmatch('[a-zA-Z0-9_-]{1,80}',namespace):raise ValueError('Invalid source namespace')
    folder=ROOT/'remotion-test-v2/public/muse_sources'/namespace;folder.mkdir(parents=True,exist_ok=True)
    opener=urllib.request.build_opener(PublicRedirect());assets=[]
    for item in request['assets']:
        if not re.fullmatch('[a-z0-9_-]{1,60}',item['id']):raise ValueError('Invalid resource ID')
        public_url(item['source_page']);url=public_url(item['source_url'])
        with opener.open(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as response:
            data=response.read(25*1024*1024+1);final_url=response.url
        if len(data)>25*1024*1024:raise ValueError('Image exceeds 25MB; choose a smaller official resource')
        if item['action']=='inline_svg':
            matches=[svg for svg in re.findall(r'<svg\b[^>]*>.*?</svg>',data.decode('utf-8'),re.S) if item.get('selector_contains') and item['selector_contains'] in svg]
            if not matches:raise ValueError('Requested official inline SVG was not found')
            data=re.sub(r' class="[^"]*"','',matches[0]).encode()
        if b'<svg' in data[:1500]:
            node=ET.fromstring(data)
            if any(n.tag.rsplit('}',1)[-1] in {'script','foreignObject','image','style'} or any(k.lower().startswith('on') or k.rsplit('}',1)[-1]=='href' and not v.startswith('#') for k,v in n.attrib.items()) for n in node.iter()):raise ValueError('SVG contains executable or externally loaded content; acquire a static official asset')
            box=re.split(r'[\s,]+',node.attrib.get('viewBox','').strip())
            if len(box)==4:width,height=float(box[2]),float(box[3])
            else:width,height=float(node.attrib['width'].removesuffix('px')),float(node.attrib['height'].removesuffix('px'))
            suffix='.svg'
        else:
            from PIL import Image
            with Image.open(io.BytesIO(data)) as image:
                image.verify();fmt=image.format
            with Image.open(io.BytesIO(data)) as image:width,height=image.size
            suffix={'PNG':'.png','JPEG':'.jpg','WEBP':'.webp','AVIF':'.avif'}.get(fmt)
            if not suffix:raise ValueError('Use a static PNG, JPEG, WebP, AVIF or SVG resource')
        path=folder/(item['id']+suffix)
        if path.exists() and path.read_bytes()!=data:raise ValueError('Published source changed; acquire with a new operation/resource namespace')
        path.write_bytes(data)
        assets.append({'id':item['id'],'path':path.relative_to(ROOT).as_posix(),'width':width,'height':height,'kind':item['kind'],'source_url':url,'source_page':item['source_page'],'resolved_url':final_url,'sha256':hashlib.sha256(data).hexdigest(),'method':'Original published pixels/paths; framing and motion are authored separately'})
    result={'subject':request['subject'],'assets':assets}
    (folder/'assets.json').write_text(json.dumps(result,indent=2),encoding='utf-8');return result
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--request',type=Path,required=True);p.add_argument('--namespace',required=True);args=p.parse_args();print(json.dumps(acquire(json.loads(args.request.read_text(encoding='utf-8-sig')),args.namespace)))
if __name__=='__main__':main()
