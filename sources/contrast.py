def widths(u,cmap):
 from copy import deepcopy
 # All contours in a letter share the same interior expansion axis.
 # Outer stems retain their original widths.
 if u.info.familyName!='Plaka Massive':return
 rules=[]
 for c in 'ΗHΙIΠΕEΝNΟOΤTΘΞΛΓΣΨΦΑΑΩΜMΒBΚKΔRLFU':
  if c=='Α' and 'Alpha.ss01' in u:continue
  name=cmap[ord(c)];g=u[name]
  if name+'.ss01' in u:continue
  other=deepcopy(g);other.unicodes=[]
  w=g.width
  points=[p for contour in other.contours for p in contour.points]
  delta=0
  if c in 'ΗHΠΟOΘΤT':
   delta=295 if c not in 'ΜM' else 154
   for p in points:
    if c in 'ΤT':
     if p.x>w*.76:p.x+=delta
     elif p.x>w*.24:p.x+=delta//2
    elif c in 'ΦΨΩΜM':
     if p.x>w*.66:p.x+=delta
     elif p.x>w*.34:p.x+=delta//2
    elif p.x>w/2:p.x+=delta
  elif c in 'ΕEΓΞFL':
   delta=-round(w*.21)
   for p in points:
    if c in 'ΣΞ':
     if p.x>w*.77:p.x+=delta
     elif p.x>w*.18:p.x+=delta//2
    elif p.x>w*.60:p.x+=delta
  else:continue
  other.width+=delta
  u[name+'.ss01']=other
  rules.append(' sub '+name+' by '+name+'.ss01;')
 u.features.text+='\nfeature ss01 {\n featureNames { name "Mixed widths"; };\n'+'\n'.join(rules)+'\n} ss01;\n'
