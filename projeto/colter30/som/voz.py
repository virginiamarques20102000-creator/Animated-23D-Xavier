import asyncio, edge_tts, os, json, subprocess
P=os.environ["HTTPS_PROXY"]
FR=["Em 1808, o caçador John Colter foi capturado.",
    "Tiraram a roupa dele…",
    "e mandaram ele correr.",
    "Descalço, pelos espinhos,",
    "com centenas de guerreiros atrás dele.",
    "O sangue escorria do nariz.",
    "Um guerreiro chegou perto demais…",
    "e Colter virou o jogo.",
    "À noite, se escondeu debaixo dos troncos, no rio gelado.",
    "Por onze dias, andou sozinho até o forte.",
    "E sobreviveu."]
async def um(i,t):
    c=edge_tts.Communicate(t,"pt-BR-AntonioNeural",rate="-2%",proxy=P,boundary="WordBoundary")
    pal=[]
    with open(f"f{i}.mp3","wb") as f:
        async for ch in c.stream():
            if ch["type"]=="audio": f.write(ch["data"])
            elif ch["type"]=="WordBoundary": pal.append((ch["offset"]/1e7,(ch["offset"]+ch["duration"])/1e7,ch["text"]))
    return pal
async def main():
    out=[await um(i,t) for i,t in enumerate(FR)]
    json.dump(out,open("palavras.json","w"),ensure_ascii=False)
asyncio.run(main())
