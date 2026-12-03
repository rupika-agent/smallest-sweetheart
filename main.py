import json, glob, os, re, sys

W = re.compile(r"[^\W_]+")
S = "happy yay wonderful delighted celebrate glad sunshine|sad sorry hug comfort gentle tissues heart|tired rest nap cozy recharge cheer pillow|anxious breathe steady safe calm slowly grounded|angry vent unfair fuming rant frustrating steam|excited thrilling buzzing woohoo eager ecstatic hype|lonely company together friend beside alone visit|bored game puzzle adventure explore riddle quest"
M = {p.split()[0]: p.split()[1:] for p in S.split("|")}
ALL = {w for v in M.values() for w in v}
BAD = set("stupid idiot dumb pathetic loser whatever chatbot assistant".split())
F = ["i am here for you.", "i am listening.", "tell me more when you like."]


def g(s):
    return W.findall(s)


def n(w):
    return w != "I" and w[:1].isupper() and w[:1].isalpha()


def main():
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
    text = open(src, encoding="utf-8").read() if src else sys.stdin.read()
    c = json.loads(text)
    name, mood, hist, msg = c["name"], c["mood"], c["history"], c["message"]
    mw = {w.lower() for w in g(msg) if len(w) >= 3}
    rec = []
    for h in hist:
        if h.startswith("user: "):
            line = h[6:]
            if any(len(w) >= 3 and w.lower() in mw for w in g(line)):
                for w in g(line):
                    if n(w) and w not in rec:
                        rec.append(w)
    r = name + ", " + M[mood][(len(msg) + len(hist)) % 6]
    if rec:
        r += ". i remember " + " and ".join(rec)
    for w in g(msg):
        if len(w) >= 3 and w.lower() not in ALL and w.lower() not in BAD and w.lower() not in ("user", "companion"):
            r += ". i hear you about " + w
            break
    r += ". " + F[(len(msg) + len(hist)) % 3]
    last = [h[11:] for h in hist if h.startswith("companion: ")]
    if last and [w.lower() for w in g(r)] == [w.lower() for w in g(last[-1])]:
        r += " again"
    rem = []
    for w in g(msg):
        if n(w) and w not in [e[10:] for e in rem]:
            rem.append("mentioned " + w)
    out = json.dumps({"reply": r, "remember": rem}, ensure_ascii=False) + "\n"
    if dst:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "w", encoding="utf-8").write(out)
    else:
        sys.stdout.write(out)


main()
