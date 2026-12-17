import numpy as np, wave
_c={}
def env(name):
    if name not in _c:
        w=wave.open(name+'.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
        hop=int(sr*0.01); n=len(x)//hop
        _c[name]=20*np.log10(np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1))+1e-9)
    return _c[name]
def onset(name, t, win=0.35):
    """t 근처에서 조용함(-48dB 미만 4프레임 이상) 뒤 말이 시작되는 지점(초)."""
    e=env(name); best=None
    for i in range(max(4,int((t-win)*100)), int((t+win)*100)):
        if e[i]>-42 and (e[i-4:i]<-48).all():
            c=i/100
            if best is None or abs(c-t)<abs(best-t): best=c
    return best
