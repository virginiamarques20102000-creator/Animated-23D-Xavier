# Câmera 3D numa imagem parada: desloca cada pixel conforme a profundidade (perto anda mais) + dolly. Saída: frames PNG via ffmpeg.
import sys, numpy as np, cv2, subprocess
def clipe(img_path, out, dur=3.0, fps=24, dx=(0, 0), dy=(0, 0), zoom=(1.0, 1.1), forca=40, W=1080, H=1920):
    im = cv2.imread(img_path); d = cv2.imread(img_path.replace(".png", "_prof.png"), 0).astype(np.float32) / 255
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); d = cv2.resize(d, (W, H)); d = cv2.GaussianBlur(d, (0, 0), 6)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = int(dur * fps)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        u = i / (n - 1); e = u * u * (3 - 2 * u)
        z = zoom[0] + (zoom[1] - zoom[0]) * e; ox = dx[0] + (dx[1] - dx[0]) * e; oy = dy[0] + (dy[1] - dy[0]) * e
        # perto (d=1) move mais e aproxima mais que o fundo
        zz = 1 + (z - 1) * (0.4 + 0.9 * d)
        mx = (xx - W / 2) / zz + W / 2 - ox * forca * (d - 0.3)
        my = (yy - H * 0.55) / zz + H * 0.55 - oy * forca * (d - 0.3)
        fr = cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
if __name__ == "__main__":
    S = "/tmp/claude-0/s/787531288776/scratchpad/"
    clipe("../cenas/t2_ip.png", S + "px1.mp4", 3.5, dx=(-1, 1), zoom=(1.08, 1.18), forca=35)
    clipe("../cenas/t3_ip.png", S + "px2.mp4", 3.5, dx=(1, -1), zoom=(1.05, 1.15), forca=45)
    clipe("../cenas/t1_ip.png", S + "px3.mp4", 3.5, dx=(0.5, -0.5), dy=(0.3, -0.3), zoom=(1.05, 1.2), forca=40)
    print("ok")
