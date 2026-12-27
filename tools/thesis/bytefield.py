"""Draw the bytefield diagrams (bit layouts) as SVG."""
import re,html
def draw(src):
    bits=int(re.match(r'(?:\[.*?\])?\{(\d+)\}',src,re.S)[1]); u=960/bits if bits>20 else 36
    W=u*bits; H=44; top=20; out=[]; x=0
    text=lambda x,y,s,size,extra='':f'<text x="{x:g}" y="{y:g}" font-size="{size}" text-anchor="middle"{extra}>{html.escape(s)}</text>'
    for n in re.search(r'\\bitheader\[[^\]]*\]\{([\d,]*)\}',src)[1].split(','): out.append(text((bits-int(n)-.5)*u,top-6,n,10,' font-weight="700"'))
    for w,label in re.findall(r'\\bitbox\{(\d+)\}\{((?:[^{}]|\{[^{}]*\})*)\}',src):
        w=int(w)*u; rot=re.match(r'\\rotatebox\{90\}\{(.*)\}',label); s=rot[1] if rot else label
        out.append(f'<rect x="{x:g}" y="{top}" width="{w:g}" height="{H}" fill="none" stroke="#17191c"/>')
        cx,cy=x+w/2,top+H/2
        out.append(text(cx,cy+4.5,s,11 if rot else 13,f' transform="rotate(-90 {cx:g} {cy:g})"' if rot else ''))
        x+=w
    assert abs(x-W)<1e-6,(x,W)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 0 {W+2:g} {H+top+1}" width="{W+2:g}" height="{H+top+1}" font-family="system-ui, sans-serif" fill="#17191c">{"".join(out)}</svg>'
