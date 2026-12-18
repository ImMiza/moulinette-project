import os
HERE = os.path.dirname(os.path.abspath(__file__))
import re, sys, random, copy, glob, os, json, collections
from types import SimpleNamespace

ROOT = os.environ.get("SIM_ROOT", r"C:\projects\allan\renpy\moulinette\game")
FILES = [os.path.join(ROOT, "script.rpy")] + sorted(glob.glob(ROOT + r"\arcs\**\*.rpy", recursive=True))
SKIP = ("generique", "outro")

G = {}

class Store:
    def __getattr__(self, k):
        try: return G[k]
        except KeyError: raise AttributeError(k)
    def __setattr__(self, k, v): G[k] = v

class Anything:
    def __getattr__(self, k): return Anything()
    def __call__(self, *a, **k): return Anything()
    def __iter__(self): return iter(())
    def __bool__(self): return False

G["store"] = Store()
G["renpy"] = Anything()
G["persistent"] = SimpleNamespace(retour_dans_le_passe=False)
G["im"] = Anything()
G["audio"] = Anything()

def lines_of(path):
    out = []
    for n, raw in enumerate(open(path, encoding="utf-8-sig").read().split("\n"), 1):
        raw = raw.rstrip("\r")
        st = raw.strip()
        if not st or st.startswith("#"): continue
        out.append((len(raw) - len(raw.lstrip()), st, n, raw))
    return out

def parse_block(L, i, indent):
    stmts = []
    while i < len(L) and L[i][0] >= indent:
        ind, st, n, raw = L[i]
        i += 1
        child = []
        if i < len(L) and L[i][0] > ind:
            child, i = parse_block(L, i, L[i][0])
        stmts.append([st, n, child])
    return stmts, i

# ---------- load files
LABELS = {}   # name -> (stmts, nextlabel)
order = []
raw_python = []
for f in FILES:
    base = os.path.basename(f)
    L = lines_of(f)
    tree, _ = parse_block(L, 0, 0)
    prev = None
    for st, n, child in tree:
        m = re.match(r"label\s+(\w+)", st)
        if m and not st.startswith("label splash") and not any(base.startswith(s) for s in SKIP):
            LABELS[m.group(1)] = (child, f)
            order.append(m.group(1))
        if re.match(r"init\b.*python.*:$", st) and not any(base.startswith(s) for s in SKIP):
            # re-extract raw text for the block
            raw_python.append((f, n))
    if not any(base.startswith(s) for s in SKIP):
        txt = open(f, encoding="utf-8-sig").read().split("\n")
        k = 0
        while k < len(txt):
            m = re.match(r"(default|define)\s+([\w.]+)\s*=\s*(.*)", txt[k].rstrip("\r"))
            if m:
                expr = m.group(3)
                while expr.count("(") + expr.count("[") + expr.count("{") > expr.count(")") + expr.count("]") + expr.count("}") and k + 1 < len(txt):
                    k += 1; expr += "\n" + txt[k].rstrip("\r")
                expr = re.sub(r"[ \t]+#[^\n\"']*$", "", expr)
                G.setdefault("_defs", []).append((m.group(1), m.group(2), expr))
            k += 1

NEXT = {a: b for a, b in zip(order, order[1:])}

# exec init python blocks
for f, n in raw_python:
    text = open(f, encoding="utf-8-sig").read().split("\n")
    i = n  # line index after the header (n is 1-based header line)
    block = []
    while i < len(text) and (not text[i].strip() or text[i].startswith(" ") or text[i].startswith("\t")):
        block.append(text[i].rstrip("\r")); i += 1
    import textwrap
    src = textwrap.dedent("\n".join(block))
    try:
        exec(src, G)
    except Exception as e:
        print("init python fail", f, n, e)

def init_defaults():
    saved = {}
    for kind, name, expr in G["_defs"]:
        if name.startswith("persistent."): continue
        try:
            v = eval(expr, G)
        except Exception:
            continue
        if kind == "define" or name not in G:
            G[name] = v
        if kind == "default":
            saved[name] = copy.deepcopy(v)
    return saved

DEFAULTS = init_defaults()

def reset():
    for k, v in DEFAULTS.items():
        G[k] = copy.deepcopy(v)
    G["persistent"].retour_dans_le_passe = False

# ---------- scoring helpers (pure, mirrors arc6_calcule_verdict)
def score():
    s = SimpleNamespace(**{k: G[k] for k in G if not k.startswith("_")})
    crep = s.interruptions_ilona - s.interruptions_reparees
    esp = (s.autonomie_ilona*4 + s.ilona_peut_finir_ses_phrases*6 + s.interruptions_reparees*6 + s.communication + s.confiance)
    det = (s.influence_theo*3 + max(0, crep)*8 + s.pression_stream*2 + s.jalousie*2 + s.confidences_laplage*4)
    so = s.souvenirs
    pos = 6*so["jessy_nomme_sa_peur"] + 8*so["jessy_repare"] + 5*so["ilona_libre_sans_abandon"] + 3*so["maison_respectee"] - 6*so["theo_utilise_une_verite"]
    rec = -6*max(0, s.controles-2) - 3*max(0, s.evitements-3)
    sc = esp + pos + rec - det
    if s.interruptions_reparees >= 2 and so["jessy_repare"]: sc += 20
    return sc

GATE = {}
class Ret(Exception): pass
class Jump(Exception):
    def __init__(self, l): self.l = l
class End(Exception): pass

class Sim:
    def __init__(self, policy, rec=None):
        self.policy = policy; self.rec = rec; self.stack = []; self.steps = 0; self.trace = []
        self.menus = 0

    def run_label(self, name):
        while True:
            if name not in LABELS:
                raise End(name)
            self.trace.append(name)
            if name == "arc_6_diplomes":
                GATE.clear(); GATE.update(score=score(), vars={v: G[v] for v in TRACK}, so=dict(G["souvenirs"]),
                                          etat=G["etat_relation"]())
            body = LABELS[name][0]
            try:
                self.run(body)
                nxt = NEXT.get(name)
                if nxt is None: raise End("fallthrough-end")
                name = nxt
            except Jump as j:
                name = j.l
            except Ret:
                if self.stack: 
                    name = self.stack.pop()
                else:
                    raise End("return")

    def run(self, stmts):
        i = 0
        # if/elif/else chains
        while i < len(stmts):
            st, n, ch = stmts[i]
            self.steps += 1
            if self.steps > 200000: raise End("loop")
            m = re.match(r"if\s+(.*):$", st)
            if m:
                done = False
                if self.cond(m.group(1)):
                    self.run(ch); done = True
                i += 1
                while i < len(stmts):
                    st2, n2, ch2 = stmts[i]
                    me = re.match(r"elif\s+(.*):$", st2)
                    if me:
                        if not done and self.cond(me.group(1)):
                            self.run(ch2); done = True
                        i += 1; continue
                    if st2 == "else:":
                        if not done: self.run(ch2)
                        i += 1
                    break
                continue
            self.stmt(st, n, ch)
            i += 1

    def cond(self, expr):
        try: return bool(eval(expr, G))
        except Exception as e:
            raise RuntimeError("cond fail: %s (%s)" % (expr, e))

    def stmt(self, st, n, ch):
        if st.startswith("$ "):
            src = st[2:]
            if src.startswith("renpy."): return
            exec(src, G); return
        m = re.match(r"jump\s+(\w+)$", st)
        if m: raise Jump(m.group(1))
        m = re.match(r"call\s+(\w+)", st)
        if m:
            tgt = m.group(1)
            if tgt in LABELS:
                try: self.run_label_sub(tgt)
                except End as e:
                    if str(e) not in ("return",): raise
            return
        if st == "return": raise Ret()
        if st in ("menu:",) or re.match(r"menu\s+\w*:", st):
            self.menu(n, ch); return
        if st.startswith("python") and st.endswith(":"):
            import textwrap
            # reconstruct from child statements (single-line statements only)
            src = "\n".join(c[0] for c in ch)
            try: exec(src, G)
            except Exception: pass
            return
        # everything else (dialogue, show, scene, with, play, pause...) ignored

    def run_label_sub(self, name):
        sub = Sim(self.policy, self.rec); sub.menus = 0
        body = LABELS[name][0]
        self.trace.append(name)
        try:
            self.run(body)
        except Ret:
            return
        except Jump as j:
            raise

    def menu(self, n, ch):
        opts = []
        for st, nn, cc in ch:
            m = re.match(r'^(".*?")(?:\s+if\s+(.*))?:$', st)
            if not m: continue
            txt = eval(m.group(1))
            if m.group(2) and not self.cond(m.group(2)): continue
            opts.append((txt, nn, cc))
        if not opts: return
        k = self.policy(self, n, opts)
        txt, nn, cc = opts[k]
        s0 = score(); snap0 = {v: G[v] for v in TRACK}
        path = (os.path.basename(LABELS[self.trace[-1]][1]) if self.trace and self.trace[-1] in LABELS else "?", n)
        mine = dict(menu=n, opt=txt, idx=k, n=len(opts), file=path[0], label=self.trace[-1])
        if self.rec is not None: self.rec.append(mine)
        raise_after = None
        try:
            self.run(cc)
        except (Jump, Ret) as e:
            raise_after = e
        except End:
            mine["d"] = score() - s0; mine["dv"] = {}
            raise
        mine["d"] = score() - s0
        mine["dv"] = {v: G[v] - snap0[v] for v in TRACK}
        if raise_after: raise raise_after

TRACK = ["confiance","communication","jalousie","autonomie_ilona","influence_theo","pression_stream","confidences_laplage","interruptions_ilona","interruptions_reparees","ilona_peut_finir_ses_phrases","evitements","controles","lien_jessy_ilona"]

def play(policy, record=False):
    reset()
    rec = [] if record else None
    sim = Sim(policy, rec)
    info = {}
    try:
        sim.run_label("prologue_minecraft")
    except End as e:
        info["end"] = str(e)
    info["trace"] = sim.trace
    info["rec"] = rec
    return info

def rand_policy(sim, n, opts): return random.randrange(len(opts))


