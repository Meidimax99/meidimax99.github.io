"""Copy the thesis sources into work/, rewritten to plain LaTeX that LaTeXML understands."""
import re,sys,json,pathlib,hashlib
from bytefield import draw
src,work,conf=map(pathlib.Path,sys.argv[1:4]); tool=pathlib.Path(__file__).parent; conf=json.loads(conf.read_text())
(work/'drawn').mkdir(parents=True,exist_ok=True)
LST=r'(\\begin\{lstlisting\}.*?\\end\{lstlisting\})'
def outside(f,s):
    """Apply f to everything but code listings."""
    return ''.join(p if p.startswith('\\begin{lstlisting}') else f(p) for p in re.split(LST,s,flags=re.S))
strip=lambda s:re.sub(r'(?m)^[ \t]*%.*\n|(?<!\\)%.*','',s)
main=strip((src/'main.tex').read_text())
def num(w):
    w=w or ''
    m=re.search(r'scale\s*=\s*([\d.]+)',w)
    if m or not w.strip(): return 's'+(m[1] if m else '1')
    m=re.search(r'([\d.]*)\s*\\(textwidth|linewidth|marginparwidth|textfigurewidth|widefigurelength|widefigurewidth)',w)
    return m[1] if m and m[1] else '1'
IMG=r'\\include(?:svg|graphics)\*?\s*(?:\[([^\]]*)\])?\{([^}]*)\}'
def bytefield(m):
    n='drawn/'+hashlib.md5(m[1].encode()).hexdigest()[:8]+'.svg'; (work/n).write_text(draw(m[1])); return '\\webimg{-:s1}{%s}'%n
def listing(m):
    """Move label={...} into the caption, where LaTeXML can attach it to the listing's number."""
    o=m[0]
    l=re.search(r',?\s*label=\{([^}]*)\}',o)
    if not l: return o
    o=o.replace(l[0],'',1)
    return o.replace('caption={','caption={\\label{%s}'%l[1],1) if 'caption=' in o else '\\label{%s}'%l[1]+o
def conv(s):
    return outside(convert,re.sub(LST,listing,s,flags=re.S))
def convert(s):
    s=strip(s)
    s=re.sub(r'\\todo\{[^{}]*\}','',s)
    s=re.sub(r'\\begin\{bytefield\}(.*?)\\end\{bytefield\}',bytefield,s,flags=re.S)
    # figure macros from commands.tex
    s=re.sub(r'\\(widesvgimage|svgimagesidecaption|svgimage|imagesidecaption|marginimage)(?:\[([^\]]*)\])?(?:\[([^\]]*)\])?\{([^}]*)\}',
      lambda m:'\\webfigure{%s:%s}{%s}'%({'w':'wide','m':'margin'}.get(m[1][0],'text'),num(m[3]) if m[3] else '1',m[4]),s)
    s=re.sub(IMG,lambda m:'\\webimg{-:%s}{%s}'%(num(m[1]),re.sub('^figures/','',m[2])),s)
    s=re.sub(r'\\begin\{marginfigure\}(\[[^\]]*\])?',r'\\begin{figure}\\webmark{margin}',s).replace(r'\end{marginfigure}',r'\end{figure}')
    s=re.sub(r'\\begin\{(figure|table)\*\}(\[[^\]]*\])?',r'\\begin{\1}\\webmark{wide}',s)
    s=re.sub(r'\\end\{(figure|table)\*\}',r'\\end{\1}',s)
    s=re.sub(r'\\begin\{(figure|table)\}\[[^\]]*\]',r'\\begin{\1}',s)
    s=re.sub(r'\\begin\{(figure|table)\}(.*?)\\end\{\1\}',minipages,s,flags=re.S)
    return longtables(s)
def braced(s,i):
    """End index of the {...} group that starts at i."""
    d=0
    for j in range(i,len(s)):
        if s[j]=='\\': continue
        if s[j] in '{}' and s[j-1]!='\\':
            d+=1 if s[j]=='{' else -1
            if d==0: return j+1
def minipages(m):
    """A float of captioned minipages is really several numbered floats side by side."""
    parts=re.findall(r'\\begin\{minipage\}(?:\[[^\]]*\])?\{[^}]*\}(.*?)\\end\{minipage\}',m[2],re.S)
    if not parts or not all('\\caption' in p for p in parts): return m[0]
    rest=re.sub(r'\\begin\{minipage\}.*?\\end\{minipage\}','',m[2],flags=re.S)
    assert '\\caption' not in rest,rest
    return '\n'.join('\\begin{%s}\\webmark{half}%s\\end{%s}'%(m[1],p,m[1]) for p in parts)
def longtables(s):
    while '\\begin{longtable}' in s:
        a=s.index('\\begin{longtable}');b=s.index('\\end{longtable}',a)
        t=s[a+len('\\begin{longtable}'):b];c=t.index('\\caption')
        e=braced(t,t.index('{',c))
        cap=t[c:e]+''.join(re.findall(r'\\label\{[^}]*\}',t[e:t.index('\\endlastfoot')]));t=t[:t.index('\\endfirsthead')]+t[t.index('\\endlastfoot')+len('\\endlastfoot'):]
        s=s[:a]+'\\begin{table}\\webmark{wide}\\begin{tabular}'+t+'\\bottomrule\\end{tabular}'+cap+'\\end{table}'+s[b+len('\\end{longtable}'):]
    return s
def inline(name):
    s=(src/(name if name.endswith('.tex') else name+'.tex')).read_text()
    return re.sub(r'\\input\{([^}]*)\}',lambda m:inline(m[1]),conv(s))
body,app=main.split(r'\appendix',1)
get=lambda s,d:'\n'.join(inline(n) for n in re.findall(r'\\(?:input|include)\{(%s/[^}]*)\}'%d,s))
t=(tool/'web.tex').read_text()
langs=[]
for m in re.finditer(r'\\lstdefinelanguage\[[^\]]*\]\{[^}]*\}\s*(?=\{)',main): langs.append(main[m.start():braced(main,m.end())])
t=t.replace('@LANGUAGES@','\n'.join(langs)).replace('@TITLE@',conf['title']).replace('@ABSTRACT@',re.search(r'\\begin\{abstract\}(.*?)\\end\{abstract\}',main,re.S)[1].strip())
t=t.replace('@CHAPTERS@',get(body,'chapters')).replace('@APPENDICES@',get(app,'appendices'))
(work/'thesis.tex').write_text(t)
# BibLaTeX fields and types to the BibTeX ones LaTeXML knows; double braces keep the capitalisation of titles
b=(src/conf['bib']).read_text()
# notes between the entries confuse LaTeXML
b=re.sub(r'(?m)^(?!\s*(@|\}|[a-zA-Z]+\s*=)).*$',lambda m:'' if re.match(r'\s*(%|/|Alle|\[|General)',m[0]) else m[0],b)
b=re.sub(r'(?mi)^@(online|software|standard)\{',r'@misc{',b)
b=re.sub(r'(?mi)^(\s*)journaltitle(\s*=)',r'\1journal\2',b)
b=re.sub(r'(?mi)^(\s*)date(\s*=\s*)\{(\d{4})[^}]*\}',r'\1year\2{\3}',b)
b=re.sub(r'(?mis)^@inproceedings\{.*?^\}',lambda m:m[0] if re.search(r'(?mi)^\s*booktitle\s*=',m[0]) else re.sub(r'(?mi)^(\s*)eventtitle(\s*=)',r'\1booktitle\2',m[0]),b)
b=re.sub(r'(?mi)^(\s*(?:book)?title\s*=\s*)\{(?!\{)(.*)\}(,?\s*)$',r'\1{{\2}}\3',b) if conf['key']!='master' else re.sub(r'(?mi)^(\s*title\s*=\s*)\{(?!\{)(.*)\}(,?\s*)$',r'\1{{\2}}\3',b)
(work/'literature.bib').write_text(b)
