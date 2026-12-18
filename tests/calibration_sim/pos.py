import json, collections
d = json.load(open('menus.json', encoding='utf-8'))
g = collections.OrderedDict()
for o in d:
    g.setdefault((o['file'], o['menu']), []).append(o)
pos = collections.Counter()
for k, v in g.items():
    ms = [o['mean'] for o in v]
    if max(ms) - min(ms) < 1:
        continue
    b = max(ms)
    w = [i + 1 for i, m in enumerate(ms) if abs(m - b) < 0.5]
    if len(w) > 1:
        print('tie', k, w)
    pos[w[0]] += 1
print(sorted(pos.items()))
