"""Applique un design de deltas par option aux .rpy. Usage: apply.py [--write] [arc ...]
Chaque option: remplace le bloc d'en-tete (commentaire Tier + lignes stat) par le bundle."""
import re, sys, json, os, subprocess
from design import DESIGN, BUNDLES, STATS, TEXT, PERM

ROOT = os.path.join(os.path.dirname(__file__), '..', '..', 'game')
STAT_RE = re.compile(r'^\s*\$ (%s) (\+=|-=|=) ' % '|'.join(STATS))
DEC_MAX = {'jalousie', 'pression_stream', 'influence_theo'}


def fmt(ind, stat, v):
    if v > 0:
        return f'{ind}$ {stat} += {v}'
    if stat in DEC_MAX:
        return f'{ind}$ {stat} = max(0, {stat} - {-v})'
    return f'{ind}$ {stat} -= {-v}'


def block_end(lines, i, ind):
    j = i + 1
    while j < len(lines):
        l = lines[j]
        if l.strip() and (len(l) - len(l.lstrip())) <= ind:
            break
        j += 1
    return j


def apply_edits(lines, edits, lens):
    f = None
    for ln, b, o in sorted(edits, reverse=True):
        ind = len(lines[ln]) - len(lines[ln].lstrip())
        end = block_end(lines, ln, ind)
        bi = ' ' * (ind + 4)
        bd = BUNDLES[b] if isinstance(b, str) else b
        name = b if isinstance(b, str) else 'custom'
        new_hdr = [f'{bi}# Tier {name}'] + [fmt(bi, s, bd[s]) for s in STATS if bd.get(s)]
        keep, first = [], None
        for k in range(ln + 1, end):
            l = lines[k]
            top = l.startswith(bi) and not l[len(bi):].startswith(' ')
            if top and (STAT_RE.match(l) or l.strip().startswith('# Tier')):
                if first is None:
                    first = len(keep)
                continue
            keep.append(l)
        if first is None:
            first = 0
        nested = [l for l in keep if STAT_RE.match(l)]
        if nested:
            print('nested stat kept', f, o['opt_line'], [x.strip() for x in nested][:3])
        lines[ln + 1:end] = keep[:first] + new_hdr + keep[first:]
        lens[ln] = len(new_hdr) + len(keep) + 1


def main():
    write = '--write' in sys.argv
    menus = json.load(open(os.path.join(os.path.dirname(__file__), 'menus_orig.json'), encoding='utf-8'))
    by = {}
    for m in menus:
        by.setdefault((m['file'], m['menu']), []).append(m)
    files = {}
    for (f, ml), spec in DESIGN.items():
        files.setdefault(f, []).append((ml, spec))
    for f, items in files.items():
        p = os.path.join(ROOT, f)
        raw = subprocess.run(['git', 'show', 'HEAD:game/' + f], capture_output=True, check=True).stdout.decode('utf-8')
        crlf = True
        lines = raw.replace('\r\n', '\n').split('\n')
        nedits = 0
        for ml, spec in sorted(items, reverse=True):
            opts = by[(f, ml)]
            assert len(opts) == len(spec), (f, ml, len(opts), len(spec))
            edits = [(o['opt_line'] - 1, b, o) for o, b in zip(opts, spec)]
            nedits += len(edits)
            start0 = edits[0][0]
            lens = {}
            apply_edits(lines, edits, lens)
            perm = PERM.get((f, ml))
            if perm:
                blocks, pos = [], start0
                for k in range(len(opts)):
                    L = lens[opts[k]['opt_line'] - 1]
                    assert lines[pos].rstrip().endswith(':') and lines[pos].lstrip()[0] == '"', (f, ml, k, lines[pos])
                    blocks.append(lines[pos:pos + L])
                    pos += L
                lines[start0:pos] = [l for i in perm for l in blocks[i]]
        out = '\n'.join(lines)
        if crlf:
            out = out.replace('\n', '\r\n')
        if write:
            open(p, 'wb').write(out.encode('utf-8'))
        print('ok', f, nedits, 'options', 'WRITTEN' if write else 'dry')


if __name__ == '__main__':
    main()
