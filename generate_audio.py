import math, random, wave, array, os
random.seed(42)
rate=22050
length=24
samples=[0.0]*(rate*length)
for t in [0.7,1.2,2.8,4.6,5.1,5.5,8.3,10.2,10.6,13.4,15.8,16.2,18.7,21.4,22.0]:
    dur=random.uniform(.11,.34)
    f=random.uniform(1400,3200)
    phase=0
    for i in range(int(rate*dur)):
        x=i/(rate*dur)
        phase+=2*math.pi*(f+650*math.sin(math.pi*x)+200*math.sin(12*x))/rate
        j=int(t*rate)+i
        if j<len(samples): samples[j]+=.26*math.sin(math.pi*x)**2*(math.sin(phase)+.18*math.sin(2*phase))
os.makedirs('app/src/main/res/raw',exist_ok=True)
a=array.array('h',(int(max(-1,min(1,x))*32767) for x in samples))
with wave.open('app/src/main/res/raw/birds.wav','wb') as w:
    w.setparams((1,2,rate,0,'NONE','not compressed'));w.writeframes(a.tobytes())
