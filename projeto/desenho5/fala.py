import re,sys
src=open('fala4.py').read();i=src.index('def tts');pre=src[:i];corpo=src[i:].split('\n');f=[corpo[0]]
for l in corpo[1:]:
    if l and not l[0].isspace(): break
    f.append(l)
exec('\n'.join(x for x in pre.split('\n') if x.startswith(('import','from')))+'\n'+'\n'.join(f))
for i in range(2): tts("Faz quarenta e um dias... que eu não olho pro céu.","4d72497e3ceb4c75a7c5563900975afd",f"ia/f{i}.mp3")
