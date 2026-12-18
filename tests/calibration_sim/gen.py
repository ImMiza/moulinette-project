import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys, random, collections, statistics, json, os, copy
sys.path.insert(0, HERE)
import sim, run2
from sim import G

def real_score():
    keep = {k: G.get(k) for k in ("arc6_score", "arc6_route", "arc6_reparations")}
    G["arc6_calcule_verdict"]()
    sc = G["arc6_score"]
    G.update(keep)
    return sc
sim.score = real_score

TR = sim.TRACK + ["ilonanium_points"]
LOG = collections.defaultdict(list)
META = {}

def pol(sm, n, opts):
    snap = run2.snapshot()
    f = os.path.relpath(sim.LABELS[sm.trace[-1]][1], sim.ROOT).replace("\\", "/") if sm.trace and sm.trace[-1] in sim.LABELS else "?"
    s0 = real_score(); v0 = {v: G[v] for v in TR}; so0 = dict(G["souvenirs"])
    a0 = {k: G[k] for k in ("arc6_stylo", "arc6_gateau_planete", "arc6_ecoute_palier", "arc6_conversation")}
    for txt, nn, cc in opts:
        sub = sim.Sim(sim.rand_policy, None); sub.trace = list(sm.trace)
        try: sub.run(cc)
        except (sim.Jump, sim.Ret, sim.End): pass
        d = real_score() - s0
        dv = {v: G[v] - v0[v] for v in TR if G[v] != v0[v]}
        fl = [k for k, x in G["souvenirs"].items() if x != so0.get(k)]
        ar = {k: G[k] for k in a0 if G[k] != a0[k]}
        LOG[(f, n, nn, txt)].append((d, dv, fl, ar))
        run2.restore(snap)
    META[(f, n)] = sm.trace[-1]
    return random.randrange(len(opts))

if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    random.seed(5)
    for i in range(N):
        sim.play(pol)
    out = []
    for (f, n, nn, txt), rows in LOG.items():
        ds = [r[0] for r in rows]
        dvm = collections.defaultdict(float)
        for r in rows:
            for k, x in r[1].items(): dvm[k] += x
        fl = collections.Counter(x for r in rows for x in r[2])
        ar = collections.Counter(json.dumps(r[3]) for r in rows if r[3])
        out.append(dict(file=f, menu=n, opt_line=nn, txt=txt, label=META[(f, n)], n=len(rows),
                        mean=statistics.mean(ds), mn=min(ds), mx=max(ds),
                        dv={k: round(x / len(rows), 2) for k, x in dvm.items()},
                        flags={k: round(v / len(rows), 2) for k, v in fl.items()},
                        arc=dict(ar)))
    out.sort(key=lambda o: (o["file"], o["menu"], o["opt_line"]))
    json.dump(out, open(HERE+"/menus.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("menus", len({(o["file"], o["menu"]) for o in out}), "options", len(out))

