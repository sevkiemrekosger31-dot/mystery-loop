"""Baker's Trial voice, expressive timing and a fully local score. No web synthesis."""
import wave, re, math, subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
from PIL import ImageFont
R=24000
MIX=dict(am_michael=.44,am_fenrir=.39,am_puck=.17)

def record(story):
    from kokoro_onnx import Kokoro
    model=Kokoro('model.onnx','voices.bin')
    style=sum(model.get_voice_style(v)*weight for v,weight in MIX.items())
    # v0.5.0 rounds the speed tensor. Supply the actual fractional tempo to ONNX.
    session=model.sess
    dtype={'tensor(float)':np.float32,'tensor(int64)':np.int64,'tensor(int32)':np.int32}
    types={i.name:dtype[i.type] for i in session.get_inputs()}
    original=session.run
    def run(outputs,inputs,*args,**kwargs):
        inputs['speed']=np.asarray([speed],dtype=np.float32)
        return original(outputs,{k:np.asarray(v,dtype=types[k]) for k,v in inputs.items()},*args,**kwargs)
    session.run=run
    def say(line,rate):
        nonlocal speed
        speed=float(rate)
        samples,sr=model.create(line,voice=style,speed=speed,lang='en-us')
        if sr!=R: raise ValueError('Unexpected Kokoro sample rate')
        return samples
    speed=1.
    return perform(story,say)


def perform(story,say):
    """One continuous take for two camera angles within the same sentence."""
    result=[]
    shots=story['shots']
    for i in range(0,len(shots),2):
        a,b=shots[i:i+2]
        # A sentence ending or a storyboarded pause deserves a separate performance.
        if story['n']>=17 and a['pause']<=.12 and not re.search(r'[.?!…]["”’]*$',a['line'].strip()):
            clip=say(a['line'].strip()+' '+b['line'].strip(),(a['speed']+b['speed'])/2)
            if 1.1*R<len(clip)<6.8*R and np.isfinite(clip).all() and np.max(abs(clip))>.004:
                result.extend((clip,None))
                continue
        result.extend(say(s['line'],s['speed']) for s in (a,b))
    return result


def camera_cut(a,first,second):
    # The samples remain continuous. Only the visual edit moves near a breath.
    def weight(line):
        return sum(1.8+len(re.findall('[aeiouy]+',w.lower()))*2+len(w)*.43 for w in line.split())
    fraction=np.clip(weight(first)/(weight(first)+weight(second)),.32,.63)
    peak=np.sqrt(np.mean(a[:len(a)//240*240].reshape(-1,240)**2,axis=1))
    target=round(fraction*len(peak))
    radius=min(23,max(4,len(peak)//12))
    idx=np.arange(max(28,target-radius),min(len(peak)-28,target+radius+1))
    if not len(idx):return len(a)//2
    score=gaussian_filter1d(peak,1.35)[idx]+.052*((idx-target)/radius)**2
    return int(idx[np.argmin(score)])*240


def music_level(voice):
    """Leave space under speech. Ease back over short breaths, without pumping."""
    frames=voice.reshape(-1,800)
    activity=np.clip(np.sqrt((frames**2).mean(axis=1))/.048,0,1)
    envelope=gaussian_filter1d(maximum_filter1d(activity,7),1.8)
    return np.interp(np.arange(len(voice))/800,np.arange(len(envelope)),1-.39*envelope)


def clean(a):
    a=sosfilt(butter(2,76,fs=R,btype='highpass',output='sos'),a)
    idx=np.flatnonzero(abs(a)>.004)
    if not len(idx):raise ValueError("Missing narration")
    a=a[max(0,idx[0]-600):idx[-1]+1100]
    if not .16*R<len(a)<7*R or not np.isfinite(a).all():raise ValueError('Check spoken phrase')
    a=a*min(.122/(1e-6+np.mean(a**2)**.5),.9/max(abs(a)))
    a[:144]*=np.linspace(0,1,144)
    a[-280:]*=np.linspace(1,0,280)
    return a

def caption(line,a):
    # More weight on stressed syllables. Prefer a real gap in the audio for each cut.
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',42)
    groups=[]
    for w in line.split():
        if not groups or len(groups[-1])==3 or groups[-1][-1][-1] in ',.!?' or font.getlength(' '.join(groups[-1]+[w]))>405:
            groups.append([])
        groups[-1].append(w)
    weights=[sum(1.8+len(re.findall('[aeiouy]+',w.lower()))*2+len(w)*.43+1.5*(w[-1] in ',.!?') for w in g) for g in groups]
    energy=np.sqrt((a[:len(a)//240*240].reshape(-1,240)**2).mean(axis=1)+1e-12)
    energy=np.convolve(energy,np.ones(5)/5,mode='same')
    starts=[0]
    for j in range(1,len(groups)):
        target=len(energy)*sum(weights[:j])/sum(weights)
        radius=min(16,max(3,len(energy)/len(groups)*.35))
        loc=np.arange(max(starts[-1]+10,int(target-radius)),min(int(target+radius),len(energy)-9*(len(groups)-j)))
        if not len(loc):raise ValueError('Spoken words too fast for captions')
        starts.append(int(loc[(energy[loc]+.07*((loc-target)/radius)**2).argmin()]))
    return [[round(t/100,3),' '.join(g),round(min(43,415*42/max(1,font.getlength(' '.join(g)))),2)] for t,g in zip(starts,groups)]

def tempo(a,speed):
    # Adjust exceptional timings with overlap-add, keeping the same voice pitch.
    cmd=['ffmpeg','-v','error','-f','f32le','-ar',str(R),'-ac','1','-i','pipe:0',
         '-af',f'atempo={speed:.6f}','-f','f32le','pipe:1']
    buf=subprocess.check_output(cmd,input=np.pad(a,(0,2400)).astype('<f4').tobytes())
    return np.frombuffer(buf,dtype='<f4')[:round(len(a)/speed)]

def mix(story,raw,path):
    if len(raw)!=24:raise ValueError('24 narration beats required')
    lines=story['shots']
    # A None is the second angle of a single Kokoro take. Normalize and
    # time-stretch that take exactly once to preserve the middle consonants.
    groups=[(i,clean(a)) for i,a in enumerate(raw) if a is not None]
    if any(a is None and i%2==0 for i,a in enumerate(raw)):
        raise ValueError('Missing first shot of a beat')
    pauses=[0 if i+1<len(raw) and raw[i+1] is None else round(s['pause']*R)
            for i,s in enumerate(lines)]
    spoken=sum(len(a) for _,a in groups)
    normal=(spoken+sum(pauses))/R
    if normal<39.2:
        add=min(round((39.4-normal)*R/len(groups)),round(.16*R))
        pauses=[w+add if w else 0 for w in pauses]
    ratio=np.clip(spoken/(np.clip((spoken+sum(pauses))/R,39,56)*R-sum(pauses)),.938,1.087)
    parts=[]
    for i,a in groups:
        if abs(ratio-1)>.001:
            a=tempo(a,ratio)
        if i+1<len(raw) and raw[i+1] is None:
            cut=camera_cut(a,lines[i]['line'],lines[i+1]['line'])
            parts.extend((a[:cut],a[cut:]))
        else:
            parts.append(a)
    count=550
    for s,a,pause in zip(lines,parts,pauses):
        s.update(start=count/R,length=len(a)/R,caps=caption(s['line'],a))
        count+=len(a)+pause
    frames=math.ceil(count/800)
    if not 38*30<=frames<=59*30: raise ValueError('Narration outside duration range')
    story['frames']=frames
    S=[s['start'] for s in lines]; D=[s['length'] for s in lines]
    N=frames*800
    rng=np.random.default_rng(378+story['n'])
    transpose=(story['n']-14)%5

    T=np.arange(N)/R
    def clock(d):return np.arange(int(R*d))/R
    def unit(a):return a/max(.00001,np.max(np.abs(a)))
    def put(dest,t,signal,amp=1):
     a=int(t*R);b=min(a+len(signal),len(dest))
     if b>a:dest[a:b]+=signal[:b-a]*amp
    def note(mid):return 440*2**((mid+transpose-69)/12)
    def sin(x):return np.sin(x*2*np.pi)
    def en(x,d):return np.minimum(1,x/d)
    def filt(a,fr,mode='lowpass',order=2):return sosfilt(butter(order,fr,fs=R,btype=mode,output='sos'),a)
    def noise(x):return rng.normal(0,1,len(x))
    voice=np.zeros(N);bed=voice.copy();foley=voice.copy()
    for i,(tm,d,line) in enumerate(zip(S,D,lines)):
     a=parts[i]
     # Preserve the narrator's natural pitch and timbre across camera cuts.
     start=round(tm*R)
     voice[start:start+len(a)]=a*.93
    levels=[round(min(1,np.sqrt((v**2).mean())*6.15),2) for v in np.split(voice,N//800)]
    def pluck(t,m,amp,d=.54,soft=False):
     x=clock(d);freq=note(m);y=x*freq+.0019*sin(4.3*x)
     a=(sin(y)+.57*sin(2*y+.23)*np.exp(-7*x)+.34*sin(3*y+.04)+.16*sin(4.002*y))*np.exp(-(3 if soft else 5)*x/d)*en(x,.008)
     a*=en(d-x,.053)
     put(bed,t,unit(a),amp)
    def layer(t,keys,d,amp):
     x=clock(d)
     for m in keys:
      y=note(m)*x+.007*sin(5.1*x)
      a=(sin(y)+.42*sin(2*y)+.19*sin(3*y+.12)+.39*sin(y*1.004+.37))
      a*=en(x,.17)*en(d-x,.29)
      put(bed,t,unit(a),amp)
    def bell(t,m,amp=.062):
     x=clock(1.4);y=note(m)*x
     a=(sin(y)*np.exp(-3*x)+.4*sin(y*2.003)*np.exp(-4*x)+.2*sin(y*4.69)*np.exp(-11*x))*en(x,.004)*en(1.4-x,.2)
     put(foley,t,unit(a),amp)
    def drum(t,amp=.09):
     x=clock(.62);a=sin(65*x-1.92*np.exp(-39*x))*np.exp(-11*x)*en(x,.006)+.13*filt(noise(x),470)*np.exp(-35*x)
     put(foley,t,unit(a),amp)
    def swish(t,d=.25,g=.043):
     x=clock(d);a=filt(noise(x),[290,3000],'bandpass')*np.sin(np.pi*x/d)**2
     put(foley,t,unit(a),g)
    def scratch(t,d=.18,g=.052):
     x=clock(d);a=filt(noise(x),[1700,7100],'bandpass')*np.sin(np.pi*x/d)**.69*(.58+.24*sin(16*x)+.13*sin(29*x))
     put(foley,t,unit(a),g)
    def pizz(start,end,prog,bars,vol=1):
     dt=(end-start)/(bars*3)
     for b in range(bars):
      m=prog[b%len(prog)]
      s=start+3*b*dt
      layer(s,[m[0],m[1],m[2]],dt*3.35,.0088*vol)
      pluck(s,m[0]-12,.049*vol,.72)
      for j in [1,2]:
       for ii,ch in enumerate(m[1:]):pluck(s+dt*j+.013*ii,ch,.015*vol,.44)
      if b%2==0:
       pluck(s+dt*1.5,m[2]+12,.017*vol,.46);pluck(s+dt*2.5,m[1]+12,.016*vol,.46)
    warm=story['theme']=='warm'
    motifs=[(50,57,65),(46,53,62),(43,58,62),(45,57,64),(50,53,69),(48,55,64),(46,53,62),(45,52,61)]
    if warm: motifs=[(50,57,66),(47,54,62),(43,55,59),(45,52,61),(47,54,62),(43,55,59)]
    pizz(0,S[7]-.05,motifs, max(6,round(S[7]/1.62)),.78 if warm else 1)
    layer(S[7],[38,57,65],S[10]-S[7]+.25,.013)
    pluck(S[7],50,.036,2,True)
    for j in range(7):pluck(S[8]+j*.31,[62,65,69,74,73,69,65][j],.023,.6)
    pizz(S[10],S[14]-.14,motifs,4,.85)
    pizz(S[15],S[18],[(43,55,58),(45,52,61),(50,57,65)],3,.92)
    layer(S[18],[38,50,57,65],S[19]-S[18]+.3,.011)
    for i in range(6):pluck(S[18]+i*(S[19]-S[18])/6,[50,53,57,62,65,67][i],.024,.55)
    resolve=19 if story['n']==14 else 20
    for i,m in enumerate([50,57,62,66,69,74,78]):pluck(S[resolve]+i*.072,m,.035,1.34,True)
    layer(S[resolve],[50,57,62,66,69],2.1,.013)
    pluck(S[22],43,.044,.87);pluck(S[22]+.31,59,.039,.5)
    for i,m in enumerate([38,50,57,62,66,69]):pluck(S[23]+D[23]*.68+i*.041,m,.039,1.02,True)
    for i in (0,1,4,7,9,14,19,21):drum(S[i],.075 if i in(0,9,19,21) else .044)
    for i in (1,2,4,7,10,12,14,16,19,21):swish(max(0,S[i]-.16),.256,.042)
    for i,s in enumerate(lines):
        if s['show'] in ('stub','type','send','credit','scan','film','proof1','proof2','proof3','play'):
            bell(S[i]+.16,79 if i<18 else 86,.055)
        if s['show'] in ('work','stain','crop','paper','letter','case','pen'):
            for delay in [0,.24,.48]:scratch(S[i]+delay,.19,.046)
        if s['show']=='typing':
            for j in range(3):pluck(S[i]+.13+.25*j,68+j*2,.033,.22)
    for x in (bed,foley):
        for dt,gain in ((.054,.18),(.09,.14),(.166,.078),(.228,.055)):
            off=int(dt*R);x[off:]+=x[:-off]*gain
    fx=(bed+foley)*music_level(voice)*en(N/R-T,.27)
    audio=np.tanh(1.22*(voice+fx*.96))*.963
    if not np.isfinite(audio).all():raise ValueError("Bad mix")
    with wave.open(str(path),'wb') as w:
        w.setparams((1,2,R,0,'NONE',''))
        w.writeframes((np.clip(audio,-1,1)*32760).astype('<i2').tobytes())
    return levels
