# how wobbly are the kerbs? runs city.py as far as the carriageway and keeps the shapes, so ideas can be tried quickly
import re,pickle,sys
s=open('city.py',encoding='utf8').read(); i=s.index("exec(open(HERE + '/city_roads.py'")
g={'__name__':'k','__file__':'city.py'}; exec(compile(s[:i],'city.py','exec'),g)
r=open('city_roads.py',encoding='utf8').read(); r=r[:r.index("_smp = {}")]; exec(compile(r,'roads','exec'),g)
pickle.dump({k:g[k] for k in ('road','road0','low_','_main','_all','water','pave')}|{'KM':g['F'].ROADKM,'SREG':g['F'].SREG,'CORR':g['F'].CORR,'ADD':g['F'].ADDREG,'B':[b['q'] for b in g['SOL'] if b['mh']<4]},open('kerb.pkl','wb'))
