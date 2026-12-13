from shotkit import *
from rbx import story, skins
from rbx.story import *
V = Video(__file__); story.bind(V)
V.end = 2.0

@V.shot(1, 0.0, 2.0, "lineup")
def s01():
    W.sky(1.0)
    plane("g", 200, 200, (0, 0, 0), mat("g", hexc("#7b5cd6"), 0.5))
    for k, key in enumerate(["host"] + skins.ORDER):
        ch = skins.host() if key == "host" else skins.make(key)
        story._live(ch, 0, 2, "happy")
        ch.pose(0, loc=(-16.5 + k * 3.3, 0, 0), rot=-10)
    cam = Cam()
    cam.key(0, (0, -30, 6), (0, 0, 3.4), lens=36)
    cam.key(2, (0, -29.5, 6), (0, 0, 3.4), lens=36)
