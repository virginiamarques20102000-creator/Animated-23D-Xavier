from rosto import *
i,a=rosto('rico',0,medo=.9,vida=0);im=cv2.resize(np.clip(i,0,255).astype(np.uint8),(768,1344),interpolation=cv2.INTER_AREA)
sk=tuple(int(v) for v in im[420,340]);T=(16,12,16);L=lambda P,w:cv2.polylines(im,[np.array(P,np.int32)],False,T,w,cv2.LINE_AA)
cv2.ellipse(im,(411,530),(100,48),0,0,360,sk,-1,cv2.LINE_AA)
# boca tremendo, cantos para baixo, dentes cerrados
cv2.fillPoly(im,[np.array([(358,548),(375,522),(411,512),(447,522),(464,548),(440,542),(411,538),(382,542)],np.int32)],(236,240,244),cv2.LINE_AA);L([(350,556),(358,548),(375,522),(411,512),(447,522),(464,548),(472,556)],8);L([(358,548),(382,542),(411,538),(440,542),(464,548)],7)
for x in range(376,452,15): L([(x,522),(x,542)],2)
L([(385,565),(411,560),(437,565)],5)
# bigode, sobrancelhas de pavor
L([(350,505),(380,494),(411,496),(442,494),(472,505)],12)
for s in(1,-1):
    X=lambda x:411+s*(x-411);cv2.fillPoly(im,[np.array([(X(x),y) for x,y in[(290,318),(392,300),(392,250),(290,275)]],np.int32)],sk);cv2.fillPoly(im,[np.array([(X(x),y) for x,y in[(292,304),(330,280),(380,256),(388,268),(345,296),(296,318)]],np.int32)],T,cv2.LINE_AA)
    L([(X(300),238),(X(350),222),(X(400),230)],4)
for x,y in((300,215),(520,250),(285,400),(530,420),(470,205)): cv2.ellipse(im,(x,y),(8,13),0,0,360,(248,240,225),-1,cv2.LINE_AA);cv2.ellipse(im,(x,y),(8,13),0,0,360,T,3,cv2.LINE_AA)
cv2.imwrite(A6+'../medo_e.png',im)
import json;p='/tmp/claude-0/s/651813703852/scratchpad/p6/fila2.json';J=json.load(open(p));D='dark brown skin'
N=[["medo_1",f"front view of slim black man terrified, {D}, wide open eyes, worried eyebrows, clenched teeth, sweat drops, short curly hair, goatee, gold chain, beige suit",51,768,1344,"../p6/medo_e.png",.42],["filha_2",f"front view waist up of black teenage girl, 14 years old, {D}, curly black hair, white t-shirt, blue jacket, confused face, holding a door",52,768,1344,None,0],["corpo_f1",f"full body side view of slim black man running away in panic, {D}, looking back, screaming, short curly hair, goatee, beige suit, gold chain",53,768,1344,None,0]]
if not any(j[0]=='medo_1' for j in J): J[2:2]=N;json.dump(J,open(p,'w'))
