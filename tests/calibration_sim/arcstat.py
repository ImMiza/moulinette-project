import json, os, statistics, collections, sys
here = os.path.dirname(os.path.abspath(__file__))
fn = sys.argv[1] if len(sys.argv) > 1 else 'menus.json'
d = json.load(open(os.path.join(here, fn), encoding='utf-8'))
m = collections.defaultdict(list)
for o in d:
    m[(o['file'], o['menu'])].append(o)
arcs = collections.defaultdict(lambda: [0, 0, 0, 0])
for (f, ml), opts in m.items():
    k = f.split('/')[1]
    ds = [o['mean'] for o in opts]
    w = opts[0]['n'] / 250
    a = arcs[k]
    a[0] += max(ds) * w
    a[1] += statistics.mean(ds) * w
    a[2] += statistics.pvariance(ds) * w
    a[3] += 1
t = [0, 0, 0]
for k in sorted(arcs):
    a = arcs[k]
    print('%-9s menus %2d  max %5.0f  mean %6.1f  var %5.0f' % (k, a[3], a[0], a[1], a[2]))
    for i in range(3):
        t[i] += a[i]
print('TOTAL max %.0f mean %.1f var %.0f' % tuple(t))
