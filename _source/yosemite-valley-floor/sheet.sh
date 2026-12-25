#!/bin/bash
# sheet.sh out cols name:subject:time ...   renders stills and tiles them
out=$1;cols=$2;shift 2;python3 shot.py "$@" 2>&1 | grep -v "agent-proxy\|useProgram\|accounts\|If a host\|Allowed dom\|Use the Read" | cut -c1-900 | grep -v '^[a-z0-9_]* [0-9.]* {'
python3 - $out $cols "$@" <<'P'
import sys,cv2,numpy as np
o,c=sys.argv[1],int(sys.argv[2]);I=[cv2.imread(f"/tmp/{a.split(':')[0]}.png") for a in sys.argv[3:]];h=min(i.shape[0] for i in I);I=[cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h)) for i in I]
while len(I)%c:I.append(np.zeros_like(I[0]))
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,90])
P
