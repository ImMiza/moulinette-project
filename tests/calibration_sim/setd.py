import re, sys
# usage: python setd.py "A3,384=A|S|C+|D" ...
s = open('design.py', encoding='utf-8').read()
for a in sys.argv[1:]:
    k, v = a.split('=')
    arc, ln = k.split(',')
    lst = "[" + ",".join("'%s'" % x for x in v.split('|')) + "]"
    s, n = re.subn(r"\(%s, %s\): \[[^\]]*\]" % (arc, ln), "(%s, %s): %s" % (arc, ln, lst), s)
    assert n == 1, a
open('design.py', 'w', encoding='utf-8').write(s)
