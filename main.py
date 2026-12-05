# Smallest Sweetheart: a tiny offline companion. Reads each case from
# /input/<id>.in and writes its answer to /output/<id>.out as one JSON line
# {"reply": ..., "remember": [...]}. The reply uses the given name and mood,
# recalls the names of every earlier user line the message brings up (a
# shared word of 3+ letters), names no one else from the history, never
# repeats the previous companion reply, and remembers the message's names.
import json, re
from pathlib import Path

W = re.compile(r"[^\W_]+")
# One warm phrase per mood, in the mood order below; each phrase uses only
# its own mood's list words plus neutral words found in no mood's list.
P = "yay, I am so glad|I am so sorry, here is a hug|time to rest and get cozy|breathe with me, nice and slowly|that sounds unfair, go ahead and vent|woohoo, I am buzzing for you|I am right beside you|how about a quick game".split("|")
M = "happy sad tired anxious angry excited lonely bored".split()


def words(s):
    return W.findall(s)


def names(s):
    return [w for w in words(s) if w != "I" and w[0].isupper()]


def answer(c):
    h, g = c["history"], c["message"]
    u = [x[6:] for x in h if x.startswith("user: ")]
    p = [x[11:] for x in h if x.startswith("companion: ")]
    m = {w.lower() for w in words(g) if len(w) >= 3}
    r = []
    for line in u:
        if any(len(w) >= 3 and w.lower() in m for w in words(line)):
            for x in names(line):
                if x not in r:
                    r.append(x)
    s = c["name"] + ", " + P[M.index(c["mood"])] + "."
    if r:
        s += " I remember " + " and ".join(r) + "."
    if p and [w.lower() for w in words(s)] == [w.lower() for w in words(p[-1])]:
        s += " truly."
    return {"reply": s, "remember": ["mentioned " + x for x in dict.fromkeys(names(g))][:10]}


out = Path("/output")
for f in sorted(Path("/input").glob("*.in")):
    try:
        a = answer(json.loads(f.read_text(encoding="utf-8")))
    except Exception:
        a = {"reply": "Oh friend, I am so glad you are here.", "remember": []}
    (out / (f.stem + ".out")).write_text(json.dumps(a, ensure_ascii=False) + "\n", encoding="utf-8")
