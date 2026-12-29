#!/bin/bash
# remaining bands of the strip, two at a time, then assembly
cd "$(dirname "$0")"
python3 -c "
import numpy as np
W=6144;rows=int(np.ceil(np.log(3.2/3.7e-14)*W/(2*np.pi)));ed=np.linspace(0,rows,49).astype(int)
for j in range(25,-1,-1): print(W,2,ed[j],ed[j+1],30000,f'build/m_hi_{j}.rgb')" | xargs -P 2 -L 1 python3 band.py || exit 1
while pgrep -f "build/m_hi_26.rgb" >/dev/null; do sleep 1; done
python3 assemble.py
