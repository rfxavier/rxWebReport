import sys,json,re,urllib.request as u,urllib.parse as url,os,pathlib,fitz
class NoRedirect(u.HTTPRedirectHandler):
    def redirect_request(self,*a): return None
def check(base,fixture,out,auth=None):
    parsed=url.urlsplit(base)
    if parsed.scheme!='https' and not (parsed.scheme=='http' and parsed.hostname in ('127.0.0.1','localhost') and not auth):
        raise ValueError('Use HTTPS for remote or authenticated tests')
    opener=u.build_opener(u.ProxyHandler({}),NoRedirect())
    def fetch(target,headers):
        try: return opener.open(u.Request(target,headers=headers),timeout=120)
        except u.HTTPError as error:
            if error.code!=301: raise
            old=url.urlsplit(target)
            new=url.urlsplit(url.urljoin(target,error.headers['Location']))
            if (new.scheme,new.netloc,new.path,new.query,new.fragment)!=(old.scheme,old.netloc,old.path[:-5],old.query,''):
                raise ValueError('Unexpected redirect')
            error.close()
            return opener.open(u.Request(new.geturl(),headers=headers),timeout=120)
    out.mkdir(exist_ok=False)
    for name in ('Bacio','DadosSensor','JaSaude'):
        ja=name=='JaSaude'
        page='DownloadSalasTempHR' if ja else 'relDadosSensor'
        params=fixture[name]['query']
        if not all(params.get(k) for k in ('item','dataInicial','dataFinal')): raise ValueError(name)
        target=base.rstrip('/')+f'/frmAgyliti/{name}/{page}.aspx?'+url.urlencode(params)
        if auth:
            try: fetch(target,{}).close()
            except u.HTTPError as e:
                if e.code!=fixture[name]['anonymousStatus']: raise
            else: raise ValueError('Unexpected anonymous access')
        with fetch(target,auth or {}) as r:
            pattern=r'attachment;\s*filename="JaSaudeSalasTempHR_\d{8}_\d{6}\.pdf"' if ja else r'inline;\s*filename=DadosSensor\.pdf'
            if r.status!=200 or r.headers.get_content_type()!='application/pdf' or not re.fullmatch(pattern,r.headers.get('Content-Disposition','')):
                raise ValueError(name+' response')
            data=r.read()
        if not data.startswith(b'%PDF-') or not data.rstrip().endswith(b'%%EOF'): raise ValueError(name+' framing')
        with fitz.open(stream=data,filetype='pdf') as doc:
            if doc.is_repaired or not doc.page_count: raise ValueError(name+' PDF')
            body=' '.join(' '.join(p.get_text() for p in doc).split())
            if not fixture[name]['expect'] or any(not s or s not in body for s in fixture[name]['expect']): raise ValueError(name+' values')
            for i,p in enumerate(doc): p.get_pixmap().save(str(out/f'{name}-{i+1}.png'))
            (out/(name+'.pdf')).write_bytes(data)
            print(name,doc.page_count,'pages')
if __name__=='__main__':
    check(sys.argv[1],json.load(open(sys.argv[2],encoding='utf8')),pathlib.Path(sys.argv[3]),json.loads(os.getenv('TEST_HEADERS','null')))
