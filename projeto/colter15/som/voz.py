import asyncio, edge_tts, os, json, subprocess
P=os.environ["HTTPS_PROXY"]
FR=["Em 1808, o caçador John Colter foi capturado.",
    "Tiraram a roupa dele…",
    "e mandaram ele correr.",
    "Descalço, pelos espinhos,",
    "com centenas de guerreiros atrás dele.",
    "À noite, ele se escondeu…",
    "debaixo do rio."]
async def um(i,t):
    c=edge_tts.Communicate(t,"pt-BR-AntonioNeural",rate="-4%",proxy=P,boundary="WordBoundary")
    pal=[]
    with open(f"f{i}.mp3","wb") as f:
        async for ch in c.stream():
            if ch["type"]=="audio": f.write(ch["data"])
            elif ch["type"]=="WordBoundary": pal.append((ch["offset"]/1e7,(ch["offset"]+ch["duration"])/1e7,ch["text"]))
    return pal
async def main():
    out=[]
    for i,t in enumerate(FR): out.append(await um(i,t))
    json.dump(out,open("palavras.json","w"),ensure_ascii=False)
asyncio.run(main())
