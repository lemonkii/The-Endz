src=open('city.py',encoding='utf8').read().split('\n')[:339-1]
exec(compile('\n'.join(src),'city.py','exec'),globals())
import pickle
pickle.dump([dict(q=b['q'],h=b['h'],mh=b['mh'],c=b['c'],x=b['x'],st=b['style']) for b in SOL],open('sol.pkl','wb'))
P=Point(542.7,458.0)
for i,b in enumerate(SOL):
    if b['q'].distance(P)<12: print(i,b['c'],b['style'],round(b['mh'],1),round(b['h'],1),b['x'],round(b['q'].area),round(b['q'].distance(P),2),[(round(x),round(z)) for x,z in b['q'].exterior.coords][:14])
