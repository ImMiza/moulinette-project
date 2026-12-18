import sys, random, collections
sys.path.insert(0, ".")
import sim, run2, rep
from sim import G
random.seed(21)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 150
for p in (0.0, 0.25, 0.4, 0.5, 0.65):
    pol = sim.rand_policy if p == 0 else run2.make_policy(p)
    c = collections.Counter(); st = collections.defaultdict(list)
    for _ in range(N):
        r = sim.play(pol); tr = r["trace"]
        c["maid"] += "arc_4_5_maid_cafe" in tr
        c["theo45"] += "arc_4_5_theo" in tr
        c["cinema"] += bool(G["arc5_cinema_ensemble"])
        c["val_" + G["arc5_valentin_offre"]] += 1
        c["jessy"] += "arc_7_jessy" in tr
        c["theo_limite"] += G["arc4_limite_ilona"] == "demande_theo"
        for k in ("lien_jessy_ilona", "communication", "confiance", "influence_theo", "autonomie_ilona"):
            st[k].append(G[k])
    print("p", p, {k: round(100 * v / N) for k, v in sorted(c.items())}, flush=True)
