"""Música original sintetizada (caja de música + campanitas + fondo cálido) para las historias de año nuevo."""
import subprocess, sys
import numpy as np
SR, T = 48000, 7.0
N = lambda n: 440*2**((n-69)/12)  # MIDI -> Hz
def note(f, dur, amp=0.25, decay=3.2):
    t = np.arange(int(SR*dur))/SR
    w = np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*2*f*t) + 0.12*np.sin(2*np.pi*3.01*f*t) + 0.05*np.sin(2*np.pi*5.4*f*t)
    env = np.exp(-decay*t)*np.minimum(1, t/0.004)
    return amp*w*env
def pad(freqs, dur, amp=0.05):
    t = np.arange(int(SR*dur))/SR; env = np.minimum(1, t/1.2)*np.minimum(1, (dur-t)/1.0)
    return amp*env*sum(np.sin(2*np.pi*f*t + 0.3*np.sin(2*np.pi*0.25*t)) for f in freqs)
def reverb(x):
    ir_t = np.arange(int(SR*1.6))/SR; rng = np.random.default_rng(1)
    ir = rng.standard_normal(len(ir_t))*np.exp(-3.5*ir_t); ir[0] = 0; ir /= np.abs(ir).sum()/6
    wet = np.convolve(x, ir)[:len(x)]; return 0.75*x + 0.35*wet
def song(melody, chords, beat, seed):
    out = np.zeros(int(SR*T)+SR)
    for i, (n, d) in enumerate(melody):
        if n is None: continue
        s = int(i and sum(m[1] for m in melody[:i])*beat*SR); x = note(N(n), 2.2, 0.22)
        out[s:s+len(x)] += x
        out[s:s+len(x)] += note(N(n+12), 2.2, 0.05, 4.5)[:len(x)]
    cd = T/len(chords)
    for i, ch in enumerate(chords):
        s = int(i*cd*SR); x = pad([N(c) for c in ch], cd+0.8); out[s:s+len(x)] += x
        b = note(N(ch[0]-12), 2.5, 0.12, 1.6); out[s:s+len(b)] += b
    rng = np.random.default_rng(seed)  # campanitas sueltas
    for tt in np.sort(rng.uniform(0.3, T-0.8, 9)):
        s = int(tt*SR); x = note(N(int(rng.choice([96, 98, 100, 103, 105]))), 1.0, 0.03, 6); out[s:s+len(x)] += x
    out = reverb(out[:int(SR*T)])
    t = np.arange(len(out))/SR; out *= np.minimum(1, t/0.3)*np.minimum(1, (T-t)/1.0)
    out /= np.abs(out).max()/0.8
    return np.stack([out, np.roll(out, 240)], 1)
SONGS = {
 # clientas: tierna, en Do mayor
 'Clientas': ([(72,1),(76,1),(79,1),(84,2),(83,1),(79,1),(81,1),(77,1),(79,2),(76,1),(74,1),(72,3)],
              [(60,64,67),(57,60,64),(53,57,60),(55,59,62)], 0.42, 1),
 # artesanas: cálida, en Fa mayor, más lenta
 'Artesanas': ([(69,1),(72,1),(77,2),(76,1),(74,1),(72,2),(70,1),(69,1),(67,1),(65,3)],
               [(53,57,60),(58,62,65),(50,53,57),(48,52,55)], 0.5, 2),
 # redes: festiva, en Sol mayor, más alegre
 'Redes': ([(74,.5),(79,.5),(83,.5),(86,1),(83,.5),(81,.5),(79,.5),(81,.5),(83,1),(79,.5),(76,.5),(78,.5),(79,.5),(83,.5),(86,1.5),(91,2)],
           [(55,59,62),(52,55,59),(48,52,55),(50,54,57)], 0.36, 3),
}
if __name__ == '__main__':
    tmp = sys.argv[1]
    for name, (mel, ch, beat, seed) in SONGS.items():
        a = (song(mel, ch, beat, seed)*32767).astype('<i2'); wav = f'{tmp}/{name}.raw'; a.tofile(wav)
        src = f'/home/user/Prismabela_Historia_AnoNuevo_{name}.mp4'; out = f'/home/user/Prismabela_Historia_AnoNuevo_{name}_musica.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', wav,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
        print(out)
