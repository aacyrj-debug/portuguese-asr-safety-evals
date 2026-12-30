from pathlib import Path as P
from array import array
import random,wave,json,math,hashlib,sys
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def read(p):
 with wave.open(str(p),'rb') as f:
  assert f.getparams()[:3]==(1,2,16000)
  return array('h',f.readframes(f.getnframes()))
def save(p,x):
 with P(p).open('xb') as f:
  with wave.open(f,'wb') as w:
   w.setparams((1,2,16000,0,'NONE',''));w.writeframes(array('h',x).tobytes())
def trim(x):
 ns=[i for i,v in enumerate(x) if abs(v)>=160]
 return x[ns[0]:ns[-1]+1]
def rms(x):return math.sqrt(sum(v*v for v in x)/len(x))
def db(x):return 20*math.log10(x)
def put(name,a,b,diff,offset,level):
 # samples [start,end), time relative to mixed file
 start=3200;end=start+len(a);second=end+offset
 total=second+len(b)+3200
 target=min(15500*rms(x)/max(map(abs,x)) for x in (a,b))
 left=[0]*total;right=[0]*total
 left[start:end]=[round(v*target/rms_a) for v in a]
 right[second:second+len(b)]=[round(v*target*10**(level/20)/rms_b) for v in b]
 mix=[u+v for u,v in zip(left,right)]
 assert max(map(abs,mix))<32767
 for dest,seq in [('stems/'+name+'-a',left),('stems/'+name+'-b',right),('novos/'+name,mix)]:save(dest+'.wav',seq)
 truth[name]=dict(a=parts[diff+'a'],b=parts[diff+'b'],samplesA=[start,end],samplesB=[second,second+len(b)],overlap=[second,end] if offset<0 else None,seconds=max(-offset,0)/16000,relative_dB=level)
parts=json.loads(P('partes.json').read_text('utf8'))
truth={}
for k in '123456':
 a,b=[trim(read('partes/'+k+c+'.wav')) for c in 'ab']
 assert min(len(a),len(b))>12800
 rms_a,rms_b=rms(a),rms(b)
 for tag,delta,gain in [('seq',6400,0),('300',-4800,0),('800',-12800,0),('baixo',-4800,-9)]:
  put('p'+k+'-'+tag,a,b,k,delta,gain)
rng=random.Random(3012)
save('novos/ruido.wav',[round(rng.gauss(0,280)) for _ in range(64000)])
save('novos/hesitacao.wav',read('partes/h.wav'))
truth['ruido']=dict(overlap=None,ref='sem fala')
truth['hesitacao']=dict(overlap=None,ref=parts['h'])
with open('limites.json','x',encoding='utf8') as f:json.dump(truth,f,ensure_ascii=False,indent=2)
for name,v in truth.items():
 if 'samplesA' not in v:continue
 l,r=[read('stems/'+name+'-'+c+'.wav') for c in 'ab']
 m=read('novos/'+name+'.wav')
 assert len(l)==len(r)==len(m) and all(x+y==z for x,y,z in zip(l,r,m))
 def bounds(x):
  ii=[i for i,z in enumerate(x) if z];return [ii[0],ii[-1]+1]
 assert bounds(l)==v['samplesA'] and bounds(r)==v['samplesB']
 a,b=v['samplesA'],v['samplesB']
 assert abs(db(rms(r[b[0]:b[1]])/rms(l[a[0]:a[1]]))-v['relative_dB'])<.02
 assert max(0,a[1]-b[0])==round(v['seconds']*16000)
 if v['overlap']:
  i,j=v['overlap']
  assert all(rms(t[i:j])>25 for t in (l,r))
  frames=[(rms(l[q:q+320])>25 and rms(r[q:q+320])>25) for q in range(i,j,320)]
  v['both_active_20ms']=sum(frames)
  assert sum(frames)>0
with open('energia.json','x') as f:json.dump({k:v['both_active_20ms'] for k,v in truth.items() if v['overlap']},f)
print('24 exact mixes, 18 overlapping, 8 negatives incl noise and hesitation')

