import json, re, sys
P=json.load(open('params.json'))['pairs']
f=sys.argv[1]; s=open(f,newline='').read(); nl='\r\n' if '\r\n' in s else '\n'
n=0
for key,v in P.items():
    s1,s2=key.split(',')
    pat=re.compile(r'(<pair s1="%s" s2="%s">)(.*?)(</pair>)'%(re.escape(s1),re.escape(s2)),re.S)
    body=nl.join(['',
      f'        <!-- Laricchiuta et al., EPJ D 54, 607 (2009): potentiel phénoménologique; polarisabilités Tab. 1 -->',
      f'        <Pirani-Data ref="Laricchiuta2009" beta="{v["beta"]:.4f}" re="{v["re"]:.4f}" phi0="{v["phi0"]:.4f}" />',
      '        <Q11 type="Pirani"/>','        <Q12 type="Pirani"/>','        <Q13 type="Pirani"/>','        <Q22 type="Pirani"/>',
      '        <Ast type="from A*"/>','        <Bst type="from B*"/>','        <Cst type="from C*"/>','    '])
    s,k=pat.subn(lambda m:m.group(1)+body+m.group(3),s); n+=k
open(f,'w',newline='').write(s); print('paires remplacées:',n)
