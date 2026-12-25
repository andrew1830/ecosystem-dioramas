"""Where things meet the ground, for main.js: the face behind the falls, boulder tops, the riverbed."""
from land import *
F=[]
for y in np.linspace(2.45,.10,60):
    p,ok=ray((-.72,y,.2),(0,0,-1))
    if ok:F.append([round(float(y),3),round(float(p[2]),4)])
R={k:np.round(top(*v),4).tolist() for k,v in dict(dip=(-.36,1.46),frog=(.60,1.40),lip=(-.72,-1.32),ledge=(-.72,-1.00),pool=(-.70,-.70)).items()}
R['fall']=F;R['bed']=[np.round(top(x,z),4).tolist() for x,z in((-.20,1.61),(-.11,1.69),(-.02,1.71),(.06,1.71),(.13,1.70))];R['crk']=[np.round(top(a,b),4).tolist() for a,b,_ in CRK]
json.dump(R,open('parts/marks.json','w'));print({k:v for k,v in R.items() if k!='fall'},F[::6])
