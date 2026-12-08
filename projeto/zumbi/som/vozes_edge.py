# Gera as falas com Edge TTS (Microsoft), voz pt-BR-AntonioNeural (protagonista) e pt-BR-FranciscaNeural (mulheres).
# uso: SSL_CERT_FILE=/root/.ccr/ca-bundle.crt python3 som/vozes_edge.py som/roteiro.json  (usa $HTTPS_PROXY)
import json, sys, os, asyncio, subprocess, edge_tts
VOZ = {"EU": "pt-BR-AntonioNeural", "MULHER": "pt-BR-FranciscaNeural"}
falas = json.load(open(sys.argv[1])); os.makedirs("som/edge", exist_ok=True)
async def main():
    for i, f in enumerate(falas):
        c = edge_tts.Communicate(f["texto"], VOZ[f["quem"]], rate=f.get("rate", "+12%"), pitch=f.get("pitch", "+10Hz"), volume="+0%", proxy=os.environ.get("HTTPS_PROXY"))
        await c.save(f"som/edge/{i:02d}.mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"som/edge/{i:02d}.mp3", "-ar", "48000", "-ac", "1", f"som/edge/{i:02d}.wav"], check=True)
        print("ok", i, f["texto"], flush=True)
asyncio.run(main())
