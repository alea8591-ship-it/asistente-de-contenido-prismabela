"""Música original sintetizada (caja de música + campanitas + fondo cálido) para las historias de año nuevo."""
import subprocess, sys
import numpy as np
SR, T = 48000, 7.0
N = lambda n: 440*2**((n-69)/12)  # MIDI -> Hz
def note(f, dur, amp=0.25, decay=2.4):
    t = np.arange(int(SR*dur))/SR
    w = np.sin(2*np.pi*f*t) + 0.18*np.sin(2*np.pi*2*f*t)*np.exp(-6*t) + 0.06*np.sin(2*np.pi*4.2*f*t)*np.exp(-12*t)
    env = np.exp(-decay*t)*np.minimum(1, t/0.008)
    return amp*w*env
def harp(f, dur, amp=0.07):
    t = np.arange(int(SR*dur))/SR
    w = np.sin(2*np.pi*f*t) + 0.3*np.sin(2*np.pi*2*f*t)*np.exp(-4*t)
    return amp*w*np.exp(-2.0*t)*np.minimum(1, t/0.01)
def pad(freqs, dur, amp=0.025):
    t = np.arange(int(SR*dur))/SR; env = np.minimum(1, t/1.5)*np.minimum(1, (dur-t)/1.2)
    return amp*env*sum(np.sin(2*np.pi*f*t + 0.2*np.sin(2*np.pi*0.2*t)) for f in freqs)
def reverb(x):
    ir_t = np.arange(int(SR*2.4))/SR; rng = np.random.default_rng(1)
    ir = rng.standard_normal(len(ir_t))*np.exp(-2.4*ir_t); ir[:int(SR*0.02)] = 0; ir /= np.abs(ir).sum()/8
    wet = np.convolve(x, ir)[:len(x)]; return 0.65*x + 0.45*wet
def song(melody, chords, beat, seed):
    out = np.zeros(int(SR*T)+3*SR); start = 0.35
    pos = start
    for n, d in melody:
        s = int(pos*SR); x = note(N(n), 2.8, 0.2); out[s:s+len(x)] += x; pos += d*beat
    cd = (T-0.6)/len(chords)
    for i, ch in enumerate(chords):  # arpa en arpegio suave + fondo lejano
        s0 = start + i*cd
        arp = [ch[0]-12, ch[1]-12, ch[2]-12, ch[1]]
        for j in range(6):
            s = int((s0 + j*cd/6)*SR); x = harp(N(arp[j % 4]), 2.0); out[s:s+len(x)] += x
        s = int(s0*SR); x = pad([N(c) for c in ch], cd+1.0); out[s:s+len(x)] += x
    rng = np.random.default_rng(seed)  # campanitas muy suaves
    for tt in np.sort(rng.uniform(0.8, T-1.2, 5)):
        s = int(tt*SR); x = note(N(int(rng.choice([96, 100, 103, 108]))), 1.2, 0.018, 5); out[s:s+len(x)] += x
    out = reverb(out[:int(SR*T)])
    t = np.arange(len(out))/SR; out *= np.minimum(1, t/0.4)*np.minimum(1, (T-t)/1.2)
    out /= np.abs(out).max()/0.7
    return np.stack([out, np.roll(out, 300)], 1)
SONGS = {
 'Clientas': ([(76,1),(79,1),(84,1),(83,2),(79,1),(81,1),(79,1),(76,1),(77,1),(81,1),(79,2),(76,1),(72,2)],
              [(60,64,67),(57,60,64),(53,57,60),(55,59,62)], 0.4, 1),
 'Artesanas': ([(72,1),(77,1),(81,2),(79,1),(77,1),(76,2),(74,1),(72,1),(77,3)],
               [(53,57,60),(58,62,65),(50,53,57),(53,57,60)], 0.48, 2),
 'Redes': ([(79,1),(83,1),(86,1),(91,2),(88,1),(86,1),(83,1),(84,1),(86,1),(83,1),(79,1),(81,1),(79,3)],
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
