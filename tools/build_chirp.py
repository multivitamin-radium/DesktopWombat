"""Synthesize a small two-syllable coo. No samples or speech engine."""
from math import sin, pi, exp
from pathlib import Path
import wave, struct

def build():
    dst=Path(__file__).resolve().parents[1]/'app'/'sounds'/'coo.wav'
    dst.parent.mkdir(exist_ok=True)
    rate=44100
    data=bytearray()
    for duration,base,rise,gain in [(.118,355,122,.28),(.023,0,0,0),(.239,430,164,.36)]:
        phase=0
        n=round(rate*duration)
        for i in range(n):
            t=i/(n-1)
            freq=base+rise*sin(pi*t**.72)-124*t*t+6*sin(5*pi*t)
            phase+=2*pi*freq/rate
            env=sin(pi*t**.68)**1.45
            v=sin(phase)+.31*sin(2*phase+.4)+.14*sin(3*phase)+.055*sin(5*phase)
            data.extend(struct.pack('<h',round(32767*gain*v*env)))
    with wave.open(str(dst),'wb') as w:
        w.setparams((1,2,rate,0,'NONE','NONE'))
        w.writeframes(data)

if __name__=='__main__':
    build()
