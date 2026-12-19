"""Use once on an expendable, clean, pinned checkout before restore."""
import pathlib as P, re, sys, subprocess, xml.etree.ElementTree as ET
SHA="b35809019ec4be8f1d0cd56e294eea72fc8b92a2"
def prepare(root):
    app=root/'rxWebReport'
    project=app/'rxWebReport.csproj'
    dx=[n.attrib['Include'] for n in ET.parse(project).iter() if n.tag.endswith('}Reference') and n.get('Include','').startswith('DevExpress.')]
    if len(dx)!=30 or any(', Version=21.1.5.0,' not in x for x in dx):
        raise ValueError('unexpected project references')
    pattern=re.compile(r'"[^"\n]*(?:password|pwd)\s*=[^"\n]*"',re.I)
    edits={}
    for p in sorted(app.rglob('*.cs')):
        if not pattern.search(p.read_bytes().decode(errors='ignore')): continue
        s=p.read_text(encoding='utf-8-sig')
        for i,line in enumerate(s.splitlines(),1):
            if not pattern.search(line): continue
            key=f'{p.stem}_L{i}'
            if p.stem not in ('dsJaSaude','dsMicroset','dsControleTemperatura') or line.count('"')!=2:
                raise ValueError(key)
            replacement=f'System.Configuration.ConfigurationManager.ConnectionStrings["{key}"].ConnectionString'
            s=s.replace(line+'\n',pattern.sub(replacement,line)+'\n',1)
            if not line.strip().startswith('//'): print(key)
        if pattern.search(s): raise ValueError(p.name)
        edits[p]=s
    if len(edits)!=3: raise ValueError('unexpected source')
    config=app/'Web.config'
    xml=config.read_text(encoding='utf-8-sig')
    for section in ('connectionStrings','appSettings'):
        xml,count=re.subn(fr'<{section}>.*?</{section}>',f'<{section}><clear/></{section}>',xml,flags=re.S)
        if count!=1: raise ValueError(section)
    if re.search(r'password\s*=|pwd\s*=|mqttServer',xml,re.I): raise ValueError('configuration review')
    config.write_text(xml,encoding='utf-8-sig')
    # This download page flushes the PDF and then Web Forms renders the body.
    page=app/'frmAgyliti/JaSaude/DownloadSalasTempHR.aspx'
    markup=page.read_text(encoding='utf-8-sig')
    directive,sep,body=markup.partition('%>')
    if not directive.startswith('<%@ Page ') or not sep or '<!DOCTYPE html>' not in body:
        raise ValueError('unexpected download markup')
    page.write_bytes((directive+sep).encode('utf-8'))
    for p,s in edits.items(): p.write_text(s,encoding='utf-8-sig')
if __name__=='__main__':
    root=P.Path(sys.argv[1]).resolve()
    def git(*a): return subprocess.check_output(['git','-C',str(root),*a]).decode().strip()
    if git('rev-parse','HEAD')!=SHA or git('status','--porcelain','--ignored'):
        sys.exit('Need clean pinned checkout')
    prepare(root)
