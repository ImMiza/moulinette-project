import os
HERE = os.path.dirname(os.path.abspath(__file__))
import json, collections, re
d = json.load(open(HERE+"/menus.json", encoding="utf-8"))
SH = {"confiance":"conf","communication":"comm","jalousie":"jal","autonomie_ilona":"auto","influence_theo":"inf","pression_stream":"pres","confidences_laplage":"conflap","interruptions_ilona":"int","interruptions_reparees":"rep","ilona_peut_finir_ses_phrases":"finir","evitements":"evit","controles":"ctrl","lien_jessy_ilona":"lien","ilonanium_points":"ILO"}
menus = collections.OrderedDict()
for o in d: menus.setdefault((o["file"], o["menu"]), []).append(o)
def arcname(f):
    m = re.search(r"arc_(\w+?)/", f)
    return "Prologue" if "prologue" in f.lower() else ("Arc " + m.group(1) if m else f)
out = []
summ = []
cur = None
for (f, n), opts in menus.items():
    a = arcname(f)
    if a != cur:
        out.append("\n### %s\n" % a); cur = a
    ms = [o["mean"] for o in opts]
    nz = max(ms) - min(ms)
    nbad = sum(1 for x in ms if x < -3); ngood = sum(1 for x in ms if x > 3); nneu = len(ms) - nbad - ngood
    summ.append((a, f, n, len(opts), ngood, nneu, nbad, max(ms), min(ms)))
    out.append("**%s:%d** (`%s`) - %d options : %d bonnes / %d neutres / %d mauvaises, spread %.0f\n" % (f, n, opts[0]["label"], len(opts), ngood, nneu, nbad, nz))
    out.append("| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for i, o in enumerate(opts):
        dv = " ".join("%s%+.1f" % (SH.get(k, k), v) for k, v in o["dv"].items())
        fl = " ".join(o["flags"].keys())
        ar = "; ".join(o["arc"].keys())
        out.append("| %d | %d | %s | %d | %+.1f | %+.0f..%+.0f | %s | %s | %s |" % (i + 1, o["opt_line"], o["txt"].replace("|", "/"), o["n"], o["mean"], o["mn"], o["mx"], dv, fl, ar))
    out.append("")
open(HERE+"/menus.md", "w", encoding="utf-8").write("\n".join(out))
# per arc summary
agg = collections.OrderedDict()
for a, f, n, k, g, ne, b, mx, mn in summ:
    r = agg.setdefault(a, [0, 0, 0, 0, 0, 0, 0, 0.0])
    r[0] += 1; r[1] += k; r[2] += g; r[3] += ne; r[4] += b
    r[5] += max(mx, 0); r[6] += min(mn, 0)
    r[7] += sum(1 for _ in [0])
rows = ["| Arc | menus | options | bonnes | neutres | mauvaises | max cumulé | min cumulé |", "|---|---|---|---|---|---|---|---|"]
for a, r in agg.items():
    rows.append("| %s | %d | %d | %d | %d | %d | %+.0f | %+.0f |" % (a, r[0], r[1], r[2], r[3], r[4], r[5], r[6]))
open(HERE+"/arcsum.md", "w", encoding="utf-8").write("\n".join(rows))
print("\n".join(rows))


