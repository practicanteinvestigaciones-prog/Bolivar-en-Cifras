import json, re, math, hashlib, sys
html=open(sys.argv[1],encoding='utf-8').read()
d=json.loads(re.search(r'<script type="application/json" id="datos-pib">(.*?)</script>',html,re.S).group(1))
R=lambda v,f: math.floor(v*f+0.5)
TERR=["00","08","13","20","23","44","47","70","88"]; Y=range(2005,2026)
L={k:[] for k in ["pib","pc","tasas","va","tc","niv","ipm","mun","itaed"]}
def add(ds,partes,v,f): L[ds].append("|".join(map(str,partes))+"|"+str(R(v,f)))
for t in TERR:
  for i,y in enumerate(Y):
    add("pib",[t,y],d['pibCorriente'][t][str(y)],10); add("pc",[t,y],d['perCapita'][t][str(y)],1)
    if i>0: add("tasas",[t,y],d['tasas'][t][str(y)],100)
for t in TERR:
  for i,y in enumerate(Y):
    for k in range(1,15): add("va",[t,y,k],d['vaCorriente'][t][str(y)][str(k)],10)
    if i>0:
      for k in range(1,13): add("tc",[t,y,k],d['tasasComparables'][t][str(y)][str(k)],100)
for y in Y:
  for k in range(1,16): add("niv",[y,k],d['niveles'][str(y)][str(k)],10)
for y in range(2018,2026):
  for t in TERR+["caribe"]: add("ipm",[y,t],d['ipm'][str(y)][t],10)
for code in sorted(c for c,_ in d['municipios']):
  for y in range(2011,2025): add("mun",[code,y],d['valorMunicipal'][str(y)][code],10)
for k in ["00","08","13","20","44","resto"]:
  for i,v in enumerate(d['itaed']['series'][k]): add("itaed",[k,i],v,1000)
for k,v in L.items(): print(k, len(v), hashlib.sha256("\n".join(v).encode()).hexdigest()[:16])
