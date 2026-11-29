import json, re, sys
src = open("src/tempos.js").read(); T = json.loads(src[src.index("{"):src.rindex("}")+1])
ids = [int(x) for x in sys.argv[1].split(",")]
print(",".join(f"{(T['partes'][i]['t0']+T['partes'][i]['t1'])/2:.2f}" for i in ids))
