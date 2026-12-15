import re, sys
p=sys.argv[1]; s=open(p).read()
for spec in sys.argv[2:]:
    pair,f=spec.split('='); s1,s2=pair.split(','); f=float(f)
    i=s.index(f'<pair s1="{s1}" s2="{s2}">'); j=s.index('</pair>',i); blk=s[i:j]
    def rep(m): return f'{m.group(1)}{m.group(2)},\n            '+' '.join(f'{float(v)*f:.4g}' for v in m.group(3).split())+f' {m.group(4)}'
    blk2,n=re.subn(r'(<Q(?:11|22)[^>]*type="table"[^>]*>\s*)([^,]+),\s*([^<]+?)\s*(</Q(?:11|22)>)',rep,blk)
    print(pair,f,n); s=s[:i]+blk2+s[j:]
open(p,'w').write(s)
