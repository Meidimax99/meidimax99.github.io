"""Turn LaTeXML's HTML into Jekyll pages under <blog>/thesis/, with only the figures they use."""
import re,sys,json,html,shutil,subprocess,pathlib,hashlib
from concurrent.futures import ThreadPoolExecutor
from lxml import html as H, etree
src,work,blog,conf=map(pathlib.Path,sys.argv[1:5]); conf=json.loads(conf.read_text())
out=blog/conf['dir']; shutil.rmtree(out,ignore_errors=True); (out/'figures').mkdir(parents=True)
PAGES=[('index','index'),*conf['pages'].items()]
slug=dict(PAGES); base=conf['url']; url=lambda n:base if n=='index' else f'{base}{slug[n]}/'
figs={}
def figure(path):
    if path not in figs:
        p=(work if path.startswith('drawn/') else src/'figures')/path
        figs[path]=(p,re.sub(r'[^a-z0-9.-]+','-',path.lower()).strip('-').rsplit('.',1)[0]+('.svg' if p.suffix=='.pdf' else p.suffix))
    return figs[path][1]
def natural(path):
    """Width in CSS pixels."""
    p=(work if path.startswith('drawn/') else src/'figures')/path
    if p.suffix=='.pdf': return float(re.search(r'Page size:\s+([\d.]+)',subprocess.run(['pdfinfo',p],capture_output=True,text=True,check=True).stdout)[1])*4/3
    return float(re.search(r'<svg[^>]*?\swidth="([\d.]+)',p.read_text())[1])
def unwrap(e): e.drop_tag()
def cls(e): return (e.get('class') or '').split()
XH='{http://www.w3.org/1999/xhtml}'
nav=[]; pages={}
for name,sl in PAGES:
    d=H.parse(str(work/'html'/f'{name}.html'),H.HTMLParser(encoding='utf-8')).getroot()
    c=d.find_class('ltx_page_content')[0]
    for e in c.xpath('.//nav'): e.drop_tree()
    # figure width classes and images
    for a in list(c.xpath('.//a[starts-with(@href,"MARK:")]')):
        f=a.xpath('ancestor::figure')[-1]; f.set('class',f.get('class')+' '+a.get('href')[5:]); a.drop_tree()
    for a in list(c.xpath('.//a[starts-with(@href,"IMG:")]')):
        _,place,w,path=a.get('href').split(':',3)
        if place in('wide','margin'): f=a.xpath('ancestor::figure')[-1]; f.set('class',f.get('class')+' '+place)
        fig=a.xpath('ancestor::figure')[0]; tag=fig.xpath('./figcaption//*[contains(@class,"ltx_tag")]') or fig.xpath('.//figcaption//*[contains(@class,"ltx_tag")]')
        img=etree.Element('img',src=base+'figures/'+figure(path),alt=re.sub(r'[\s:]+$','',tag[0].text_content()) if tag else 'Figure',loading='lazy')
        if w[0]=='s': img.set('style',f'width:{natural(path)*float(w[1:]):.0f}px')
        elif float(w)<1: img.set('style',f'width:{float(w)*100:g}%')
        img.tail=a.tail; a.getparent().replace(a,img)
    for e in list(c.iter('span','p')):
        k=cls(e)
        if e.tag=='span' and k==['ltx_text'] : unwrap(e)
        elif e.tag=='p' and not e.text_content().strip() and not e.xpath('.//img|.//math'): e.drop_tree()
    for e in c.iter():
        if not isinstance(e.tag,str): continue
        e.attrib.pop('title',None)
        for k in('alttext','mathsize','rel'): e.attrib.pop(k,None)
        if e.tag in('mo','mi','mn','mtext'):
            for k in('maxsize','minsize'):
                if e.get(k)=='90%' or e.get(k)=='80%' or e.get(k)=='100%': e.attrib.pop(k)
        if e.tag!='img' and e.get('style'):
            st=';'.join(x for x in e.get('style').split(';') if x and not re.match(r'\s*(font-size|width|padding|height)',x))
            if st: e.set('style',st)
            else: e.attrib.pop('style')
        if e.tag=='a' and e.get('href'):
            m=re.match(r'^([\w-]+)\.html(#.*)?$',e.get('href'))
            if m and m[1] in slug: e.set('href',''+url(m[1])+(m[2] or ''))
            elif e.get('href')=='./' : e.set('href',base)
    for e in c.find_class('ltx_missing_label'): e.text='??'
    for t in c.xpath('.//table[contains(@class,"ltx_tabular")]'):
        w=etree.Element('div'); w.set('class','table-scroll'); w.set('tabindex','0'); w.tail=t.tail; t.tail=None; t.getparent().replace(t,w); w.append(t)
    for t in c.xpath('.//table[contains(@class,"ltx_eqn_table")]'):
        w=etree.Element('div'); w.set('class','eq-scroll'); w.tail=t.tail; t.tail=None; t.getparent().replace(t,w); w.append(t)
    # the width markers leave empty panels behind; a single panel needs no grid
    for e in c.find_class('ltx_flex_break'): e.drop_tree()
    for e in c.find_class('ltx_flex_cell'):
        if not e.text_content().strip() and not e.xpath('.//img|.//math|.//table'): e.drop_tree()
    for e in c.find_class('ltx_flex_figure'):
        k=e.find_class('ltx_flex_cell')
        if len(k)==1: k[0].drop_tag(); e.drop_tag()
    for e in c.find_class('ltx_bib_cited'):
        seen=set()
        for a in e.xpath('.//a'):
            t=a.text_content()
            if t in seen: a.getprevious().tail=a.tail if a.getprevious() is not None else ''; a.tail=None; a.drop_tree()
            seen.add(t)
    # code listings: drop the download link, mark added and removed lines of diffs
    for e in c.find_class('ltx_listing_data'): e.drop_tree()
    for r in c.find_class('ltx_listingline'):
        r.text=(r.text or '').lstrip('\n')
        if len(r): r[-1].tail=(r[-1].tail or '').rstrip('\n')
    for l in c.find_class('ltx_lst_language_diff'):
        for r in l.find_class('ltx_listingline'):
            k={'+':'added','-':'removed','@':'hunk'}.get(r.text_content().strip()[:1])
            if k: r.set('class',r.get('class')+' '+k)
    # neighbouring half-width figures share a row
    for f in c.xpath('.//figure[contains(concat(" ",@class," ")," half ")]'):
        prev=f.getprevious()
        if prev is not None and prev.get('class')=='pair' and len(prev)<2 and not (prev.tail or '').strip(): prev.append(f)
        else:
            w=etree.Element('div'); w.set('class','pair'); w.tail=f.tail; f.tail=None; f.getparent().replace(f,w); w.append(f)
    h=c.xpath('.//h1')
    title='Abstract' if name=='index' else re.sub(r'\s+',' ',h[0].text_content()).strip()
    title=re.sub(r'^(?:Chapter|Appendix) (\w+) ',r'\1 ',title)
    toc=[(s.get('id'),re.sub(r'\s+',' ',s.xpath('./h2')[0].text_content()).strip()) for s in c.xpath('.//section[contains(@class,"ltx_section")]') if s.xpath('./h2')]
    if h:
        h[0].drop_tree()
    for e in c.xpath('.//h6[contains(@class,"ltx_title_abstract")]|.//*[contains(@class,"ltx_authors")]|.//*[contains(@class,"ltx_dates")]'): e.drop_tree()
    pages[name]=(title,toc,''.join(etree.tostring(x,encoding='unicode',method='html') for x in c))
q=lambda s:'"'+s.replace('\\','\\\\').replace('"','\\"')+'"'
for i,(name,sl) in enumerate(PAGES):
    title,toc,b=pages[name]
    b=re.sub(r'\{(?=[{%])','{<!-- -->',b)
    fm=f'---\nlayout: thesis\nthesis: {conf["key"]}\ntitle: {q(f"{title} – {conf['label']}" if name!="index" else conf['label'])}\nheading: {q(title)}\npermalink: {url(name)}\n'
    if i: fm+=f'prev_page: {{url: {url(PAGES[i-1][0])}, title: {q(pages[PAGES[i-1][0]][0])}}}\n'
    if i+1<len(PAGES): fm+=f'next_page: {{url: {url(PAGES[i+1][0])}, title: {q(pages[PAGES[i+1][0]][0])}}}\n'
    if toc: fm+='sections:\n'+''.join(f'  - {{id: {q(a)}, title: {q(t)}}}\n' for a,t in toc)
    (out/f'{sl}.html').write_text(fm+'---\n'+b+'\n')
(blog/'_data/theses').mkdir(parents=True,exist_ok=True)
(blog/f"_data/theses/{conf['key']}.yml").write_text('# Generated by tools/thesis\n'+''.join(f'{k}: {q(conf[k])}\n' for k in('label','title','byline','url'))+'pages:\n'+''.join(f'  - {{url: {url(n)}, title: {q(pages[n][0])}}}\n' for n,_ in PAGES))
def copy(v):
    p,n=v; t=out/'figures'/n
    if p.suffix=='.pdf': subprocess.run(['pdftocairo','-svg',p,t],check=True)
    else: shutil.copy(p,t)
assert len({n for _,n in figs.values()})==len(figs)
with ThreadPoolExecutor(4) as x: list(x.map(copy,figs.values()))
print(len(figs),'figures',sum(f.stat().st_size for f in (out/'figures').iterdir())/1e6,'MB')
