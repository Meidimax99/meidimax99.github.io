"""Copy the thesis sources into work/, rewritten to plain LaTeX that LaTeXML understands."""
import re,sys,shutil,pathlib
src,work=map(pathlib.Path,sys.argv[1:3]); tool=pathlib.Path(__file__).parent
work.mkdir(exist_ok=True)
strip=lambda s:re.sub(r'(?m)^[ \t]*%.*\n|(?<!\\)%.*','',s)
main=strip((src/'main.tex').read_text())
def num(w):
    w=w or ''
    m=re.search(r'([\d.]*)\s*\\(textwidth|linewidth|marginparwidth|textfigurewidth|widefigurelength|widefigurewidth)',w)
    return m[1] if m and m[1] else '1'
IMG=r'\\include(?:svg|graphics)\s*(?:\[([^\]]*)\])?\{([^}]*)\}'
def conv(s):
    s=strip(s)
    # figure macros from commands.tex
    s=re.sub(r'\\(widesvgimage|svgimagesidecaption|svgimage|imagesidecaption|marginimage)(?:\[([^\]]*)\])?(?:\[([^\]]*)\])?\{([^}]*)\}',
      lambda m:'\\webfigure{%s:%s}{%s}'%({'w':'wide','m':'margin'}.get(m[1][0],'text'),num(m[3]),m[4]),s)
    s=re.sub(IMG,lambda m:'\\webimg{-:%s}{%s}'%(num(m[1]),m[2]),s)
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
t=t.replace('@ABSTRACT@',re.search(r'\\begin\{abstract\}(.*?)\\end\{abstract\}',main,re.S)[1].strip())
t=t.replace('@CHAPTERS@',get(body,'chapters')).replace('@APPENDICES@',get(app,'appendices'))
(work/'thesis.tex').write_text(t)
# double braces keep the capitalisation of titles, as biblatex does
(work/'literature.bib').write_text(re.sub(r'(?mi)^(\s*title\s*=\s*)\{(?!\{)(.*)\}(,?\s*)$',r'\1{{\2}}\3',(src/'literature.bib').read_text()))

