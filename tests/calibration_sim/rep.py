import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys, random, collections, statistics, json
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

def one(policy):
    r = sim.play(policy, record=False)
    tr = r["trace"]
    route = "jessy" if "arc_7_jessy" in tr else ("theo" if "arc_7_theo" in tr else "?")
    fin = [l for l in tr if l.startswith(("ending_", "bad_ending"))]
    return dict(score=G["arc6_score"], route=route, fin=fin[0] if fin else None,
                rep6=G["arc6_reparations"], pal=G["arc6_ecoute_palier"], conv=G["arc6_conversation"],
                stylo=G["arc6_stylo"], ilo=G["ilonanium_points"], etat=G["etat_relation"](),
                crep=G["interruptions_ilona"] - G["interruptions_reparees"] - G["arc6_reparations"])

if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    random.seed(11)
    out = {}
    for p in (0.0, 0.25, 0.4, 0.5, 0.65, 0.8, 1.0):
        pol = sim.rand_policy if p == 0 else run2.make_policy(p)
        n = 1 if p == 1.0 else N
        rows = [one(pol) for _ in range(n)]
        out[str(p)] = rows
        sc = sorted(r["score"] for r in rows)
        rc = collections.Counter(r["route"] for r in rows)
        print("p", p, "n", len(rows), "score med", sc[len(sc)//2], "p10", sc[len(sc)//10], "p90", sc[9*len(sc)//10], "min", sc[0], "max", sc[-1],
              "Jessy %.1f%%" % (100*rc["jessy"]/len(rows)),
              dict(collections.Counter(r["fin"] for r in rows)),
              "etat", dict(collections.Counter(r["etat"] for r in rows)),
              "lock", sum(1 for r in rows if r["crep"] >= 4), flush=True)
    json.dump(out, open(HERE+"/rep.json", "w"))

