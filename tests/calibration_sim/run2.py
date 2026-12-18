import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys, random, collections, statistics, json, time, copy
sys.path.insert(0, HERE)
import sim
from sim import G

SIMPLE = (int, str, bool, float, list, dict, type(None), tuple, set)

def snapshot():
    return {k: copy.deepcopy(v) for k, v in G.items() if isinstance(v, SIMPLE) and not k.startswith("_")} | {"__p": G["persistent"].retour_dans_le_passe}

def restore(s):
    for k, v in s.items():
        if k == "__p": G["persistent"].retour_dans_le_passe = v
        else: G[k] = copy.deepcopy(v)

def deltas(sm, opts):
    snap = snapshot(); out = []
    s0 = sim.score()
    for txt, nn, cc in opts:
        sub = sim.Sim(sim.rand_policy, None)
        sub.trace = list(sm.trace)
        try: sub.run(cc)
        except (sim.Jump, sim.Ret, sim.End): pass
        out.append(sim.score() - s0)
        restore(snap)
    return out

def make_policy(p, mode="best"):
    # with prob p choose best (or worst) delta option (random tiebreak), otherwise uniform random
    def pol(sm, n, opts):
        if random.random() < p:
            d = deltas(sm, opts)
            tgt = max(d) if mode == "best" else min(d)
            c = [i for i, x in enumerate(d) if x == tgt]
            return random.choice(c)
        return random.randrange(len(opts))
    return pol

def rank_policy(rank):
    def pol(sm, n, opts):
        d = deltas(sm, opts)
        order = sorted(range(len(opts)), key=lambda i: -d[i])
        return order[min(rank, len(order) - 1)]
    return pol

def first(sm, n, opts): return 0
def last(sm, n, opts): return len(opts) - 1

def one(policy):
    r = sim.play(policy, record=False)
    g = dict(sim.GATE); tr = r["trace"]
    route = "jessy" if "arc_7_jessy" in tr else ("theo" if "arc_7_theo" in tr else "?")
    fin = [l for l in tr if l.startswith(("ending_", "bad_ending"))]
    return dict(score=g["score"], route=route, etat=g["etat"], fin=fin[0] if fin else None,
                crep=g["vars"]["interruptions_ilona"] - g["vars"]["interruptions_reparees"], vars=g["vars"], so=g["so"],
                ilo=sim.G["ilonanium_points"])

if __name__ == "__main__":
    random.seed(7)
    res = {}
    for name, pol, n in [("first", first, 1), ("last", last, 1), ("best", make_policy(1.0), 40), ("worst", make_policy(1.0, "worst"), 40),
                         ("rank1", rank_policy(1), 40), ("rank2", rank_policy(2), 40)]:
        rows = [one(pol) for _ in range(n)]
        res[name] = rows
        sc = [r["score"] for r in rows]
        print(name, "score min/mean/max", min(sc), round(statistics.mean(sc), 1), max(sc), collections.Counter(r["route"] for r in rows), collections.Counter(r["etat"] for r in rows), collections.Counter(r["fin"] for r in rows), flush=True)
    for p in (0.25, 0.5, 0.65, 0.8, 0.9, 0.95):
        rows = [one(make_policy(p)) for _ in range(400)]
        res["p%s" % p] = rows
        sc = sorted(r["score"] for r in rows)
        print("p", p, "median", sc[len(sc)//2], "p10", sc[len(sc)//10], "p90", sc[9*len(sc)//10], "max", sc[-1],
              "access180 %.1f%%" % (100 * sum(1 for r in rows if r["score"] >= 180 and r["crep"] < 3) / len(rows)),
              "access45 %.1f%%" % (100 * sum(1 for r in rows if r["score"] >= 45 and r["crep"] < 3) / len(rows)),
              collections.Counter(r["etat"] for r in rows), collections.Counter(r["fin"] for r in rows), flush=True)
    json.dump(res, open(HERE+"/out2.json", "w"), ensure_ascii=False)


