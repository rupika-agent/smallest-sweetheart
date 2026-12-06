import json, glob, os, re, sys

W = re.compile(r"[^\W_]+")
S = "happy yay wonderful delighted celebrate glad sunshine|sad sorry hug comfort gentle tissues heart|tired rest nap cozy recharge cheer pillow|anxious breathe steady safe calm slowly grounded|angry vent unfair fuming rant frustrating steam|excited thrilling buzzing woohoo eager ecstatic hype|lonely company together friend beside alone visit|bored game puzzle adventure explore riddle quest"
M = {p.split()[0]: p.split()[1:] for p in S.split("|")}
ALL = {w for v in M.values() for w in v}
BAD = set("stupid idiot dumb pathetic loser whatever chatbot assistant".split())
F = ["i am here for you.", "i am listening.", "tell me more when you like."]


def words(s):
    return W.findall(s)


def is_name(w):
    return w != "I" and w[:1].isupper() and w[:1].isalpha()


def brought_up(hist, mw):
    rec = []
    for h in hist:
        if h.startswith("user: "):
            line = h[6:]
            if any(len(w) >= 3 and w.lower() in mw for w in words(line)):
                for w in words(line):
                    if is_name(w) and w not in rec:
                        rec.append(w)
    return rec


def hear(msg):
    for w in words(msg):
        if len(w) >= 3 and w.lower() not in ALL and w.lower() not in BAD and w.lower() not in ("user", "companion"):
            return w
    return None


def reply_for(name, mood, hist, msg):
    mw = {w.lower() for w in words(msg) if len(w) >= 3}
    rec = brought_up(hist, mw)
    r = name + ", " + M[mood][(len(msg) + len(hist)) % 6]
    if rec:
        r += ". i remember " + " and ".join(rec)
    w = hear(msg)
    if w:
        r += ". i hear you about " + w
    r += ". " + F[(len(msg) + len(hist)) % 3]
    last = [h[11:] for h in hist if h.startswith("companion: ")]
    if last and [w.lower() for w in words(r)] == [w.lower() for w in words(last[-1])]:
        r += " again"
    return r


def remember_for(msg):
    rem = []
    for w in words(msg):
        if is_name(w) and w not in [e[10:] for e in rem]:
            rem.append("mentioned " + w)
    return rem


def paths():
    src = dst = None
    if len(sys.argv) > 2:
        src, dst = sys.argv[1], sys.argv[2]
    elif len(sys.argv) > 1:
        src = sys.argv[1]
    if src is None:
        f = sorted(glob.glob("/input/*.in"))
        if f:
            src = f[0]
            dst = "/output/" + os.path.basename(src)[:-3] + ".out"
    return src, dst


def main():
    src, dst = paths()
    text = open(src, encoding="utf-8").read() if src else sys.stdin.read()
    c = json.loads(text)
    out = json.dumps({"reply": reply_for(c["name"], c["mood"], c["history"], c["message"]), "remember": remember_for(c["message"])}, ensure_ascii=False) + "\n"
    if dst:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "w", encoding="utf-8").write(out)
    os.makedirs("/output", exist_ok=True)
    open("/output/entry.txt", "w", encoding="utf-8").write(out)
    sys.stdout.write(out)


main()
