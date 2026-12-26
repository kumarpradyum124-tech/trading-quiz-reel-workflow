"""How the v2 hook voice was shaped: per-word length and pitch changes on two HeyGen takes (f.wav, e.wav).
The takes are not in the repo. Needs: praat-parselmouth, numpy, soundfile."""
import numpy as np,parselmouth,json,soundfile as sf
from parselmouth.praat import call
# word: start,end, time factor, pitch shifts (st) spread over the word, gain dB
P1=[('tum',.256,.469,1.0,[3.5,4,3,1],1.5),('ek',.512,.597,.9,[-1.5,-2.5],0),('trader',.683,.981,.88,[2,2.5,2,-.5],0),('ho',1.067,1.237,.78,[2.5,2,.5],0),
    ('aur',1.365,1.451,.9,[-1,-1.5],0),('saamne',1.493,1.856,.78,[1,2,1,0],0),('ye',1.92,2.048,.85,[-1.5,-.5],0),('CHART',2.091,2.688,1.05,[2.5,5.5,5.5,4.5],2),
    ('open',2.731,2.816,.95,[4,3],0),('hua',2.987,3.2,.8,[2.5,2,1.5],0),('hai',3.243,3.356,.85,[1,0],0)]
P2=[('jaldi',4.949,5.205,.85,[4,4,1,0],1.5),('batao',5.248,5.504,.8,[0,0,-1.5,-2],0),('buy',5.76,5.973,.85,[4,3.5,2,0],0),('karoge',6.059,6.379,.78,[-1.5,-2,-1.5,-3.5],0),
    ('ya',6.443,6.741,.6,[-3,-.5,0],0),('SELL',6.784,7.253,.95,[3.5,5,5,4],2)]
def contour(f,W):
    s=parselmouth.Sound(f);p=s.to_pitch_ac(time_step=.01,pitch_floor=75,pitch_ceiling=400);t=p.xs();v=p.selected_array['frequency'];med=np.median(v[v>0])
    I=s.to_intensity(time_step=.01)
    for n,a,b in W:
        r=[]
        for x in np.linspace(a,b,5)[:-1]:
            q=v[(t>=x)&(t<x+(b-a)/4)];q=q[q>0];r.append(f"{12*np.log2(np.median(q)/med):+5.1f}" if len(q) else '   . ')
        print(f"{n:8s}{a:.2f} {b-a:.2f}s",' '.join(r),f"{np.nanmax([I.get_value(x) or 0 for x in np.arange(a,b,.01)]):.0f}dB")
    return med

def shape(f,W,a,b,gapf):
    s=parselmouth.Sound(f).extract_part(a,b,preserve_times=False)
    m=call(s,'To Manipulation',.01,75,420); pt=call(m,'Extract pitch tier'); dt=call('Create DurationTier','d',0,s.duration)
    X,Y=[],[]; seg=[]; cur=0.0
    for n,x,y,k,sh,g in W:
        x-=a;y-=a
        if x-cur>.02: seg.append((cur,x,gapf,None,0))
        seg.append((x,y,k,n,g)); cur=y
        for u,v in zip(np.linspace(x,y,len(sh)),sh): X.append(u);Y.append(v)
    if s.duration-cur>.02: seg.append((cur,s.duration,1.0,None,0))
    e=.004
    for x,y,k,_,_ in seg: call(dt,'Add point',x+e,k); call(dt,'Add point',max(x+2*e,y-e),k)
    np_=call(pt,'Get number of points'); pts=[(call(pt,'Get time from index',i),call(pt,'Get value at index',i)) for i in range(1,np_+1)]
    call(pt,'Remove points between',0,s.duration)
    for t,v in pts: call(pt,'Add point',t,v*2**((np.interp(t,X,Y)-1.6)/12))
    call([m,pt],'Replace pitch tier'); call([m,dt],'Replace duration tier'); r=call(m,'Get resynthesis (overlap-add)')
    out=r.values[0].copy(); words=[]; t=0; env=np.zeros(len(out))
    for x,y,k,n,g in seg:
        d=(y-x)*k
        if n: words.append([n,t,t+d]); env[int(t*44100):int((t+d)*44100)]=g
        t+=d
    w=int(.04*44100); env=np.convolve(env,np.hanning(w)/np.hanning(w).sum(),'same')
    return out*10**(env/20),words
A,wa=shape('f.wav',P1,.20,3.40,.7); B,wb=shape('e.wav',P2,4.90,7.36,.45)
def rms(x): return np.sqrt(np.mean(x[np.abs(x)>.02]**2))
B*=rms(A)/rms(B)
def fade(x,n=600): x=x.copy(); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); return x
gap=max(0,.30-(len(A)/44100-wa[-1][2])-wb[0][1]); lead=.04
o=np.concatenate([np.zeros(int(lead*44100)),fade(A),np.zeros(int(gap*44100)),fade(B),np.zeros(int(.35*44100))])
off=lead+(len(A)/44100)+gap; words=[[n,round(a+lead,3),round(b+lead,3)] for n,a,b in wa]+[[n,round(a+off,3),round(b+off,3)] for n,a,b in wb]
o*=.7/np.abs(o).max(); sf.write('rhythm.wav',o,44100,subtype='PCM_16'); json.dump(words,open('rhythm_words.json','w'))
contour('rhythm.wav',words); print('dur',len(o)/44100)
