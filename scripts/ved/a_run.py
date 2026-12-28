import sys,glob,json
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
out={}
for f in sorted(glob.glob(sys.argv[1]+"/*.wav")):
    import wave,numpy as np; wv=wave.open(f); a=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(np.float32)/32768; segs,_=m.transcribe(a,language="es",word_timestamps=True,vad_filter=False)
    L=[]
    for s in segs:
        L.append({"s":s.start,"e":s.end,"t":s.text,"w":[(w.start,w.end,w.word) for w in s.words]})
    out[f.split('/')[-1][:-4]]=L
    print("==",f, flush=True)
    for s in L: print(f"  {s['s']:6.2f}-{s['e']:6.2f} {s['t']}", flush=True)
json.dump(out,open(sys.argv[1]+"/tr.json","w"))
