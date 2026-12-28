import sys,subprocess,re,wave,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
for n in sys.argv[1:]:
    f=f"tr/{n}.wav"; wv=wave.open(f); a=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(np.float32)/32768
    # energy envelope 20ms
    hop=320; e=np.array([np.sqrt(np.mean(a[i:i+hop]**2)+1e-9) for i in range(0,len(a)-hop,hop)])
    db=20*np.log10(e); thr=-45
    on=db>thr; isl=[]; i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and (on[j] or (j+15<len(on) and on[j:j+15].any())): j+=1
            if j-i>8: isl.append((i*0.02,j*0.02))
            i=j
        else: i+=1
    print("==",n,f"thr={thr:.1f}")
    for s,t in isl:
        seg=a[int(s*16000):int(t*16000)]
        txt=' '.join(x.text for x in m.transcribe(seg,language="es")[0])
        pk=db[int(s/0.02):int(t/0.02)]
        # pitch estimate via autocorrelation median
        print(f"  {s:6.2f}-{t:6.2f} lvl={np.percentile(pk,90):5.1f} {txt}")
