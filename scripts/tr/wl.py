import sys,wave,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
for n in sys.argv[1:]:
    wv=wave.open(f"tr/{n}.wav"); a=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(np.float32)/32768
    hop=320; db=20*np.log10(np.array([np.sqrt(np.mean(a[i:i+hop]**2)+1e-9) for i in range(0,len(a)-hop,hop)]))
    segs,_=m.transcribe(a,language="es",word_timestamps=True,condition_on_previous_text=False)
    print("==",n); line=[]
    for s in segs:
        for w in s.words:
            lv=np.percentile(db[int(w.start/0.02):max(int(w.end/0.02),int(w.start/0.02)+1)],90)
            tag='G' if lv>-30 else 'm'
            line.append(f"{w.word.strip()}[{w.start:.2f}-{w.end:.2f}{tag}{lv:.0f}]")
    print(' '.join(line))
