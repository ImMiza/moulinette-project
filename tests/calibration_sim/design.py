"""Design des deltas par option (arcs 1-5). Cle: (fichier, ligne_menu_originale) -> bundles dans l'ordre des options.
Usage: python design.py  -> resume nominal par arc."""
import json, os, statistics, collections

STATS = ['autonomie_ilona', 'confiance', 'communication', 'influence_theo', 'jalousie',
         'lien_jessy_ilona', 'controles', 'evitements', 'pression_stream', 'ilona_peut_finir_ses_phrases']

B = {
    'S+': dict(autonomie_ilona=5, communication=2, confiance=2, pression_stream=-2, ilona_peut_finir_ses_phrases=1),
    'Sf': dict(autonomie_ilona=4, communication=2, confiance=2, pression_stream=-2, ilona_peut_finir_ses_phrases=1),
    'S': dict(autonomie_ilona=4, communication=2, confiance=2, pression_stream=-2),
    'Sm': dict(autonomie_ilona=3, communication=1, confiance=1, pression_stream=-1),
    'S½f': dict(autonomie_ilona=2, communication=1, confiance=1, pression_stream=-1, ilona_peut_finir_ses_phrases=1),
    'S½': dict(autonomie_ilona=2, communication=1, confiance=1, pression_stream=-1),
    'A+': dict(communication=6, confiance=3, lien_jessy_ilona=3, jalousie=-3),
    'A': dict(communication=4, confiance=2, lien_jessy_ilona=2, jalousie=-2),
    'A½': dict(communication=2, confiance=1, lien_jessy_ilona=1, jalousie=-1),
    'J6': dict(lien_jessy_ilona=6),
    'J4': dict(lien_jessy_ilona=4),
    'J2': dict(lien_jessy_ilona=2),
    'C½': dict(communication=-2, confiance=-1, pression_stream=1, evitements=1),
    'C': dict(communication=-4, confiance=-2, pression_stream=2, evitements=1),
    'C+': dict(communication=-6, confiance=-3, pression_stream=3, evitements=1),
    'D½': dict(autonomie_ilona=-2, confiance=-2, influence_theo=1, jalousie=3, lien_jessy_ilona=-1, controles=1),
    'Dm': dict(autonomie_ilona=-3, confiance=-3, influence_theo=1, jalousie=4, lien_jessy_ilona=-2, controles=1),
    'D3': dict(autonomie_ilona=-3, confiance=-3, influence_theo=2, jalousie=5, lien_jessy_ilona=-2, controles=1),
    'D': dict(autonomie_ilona=-4, confiance=-4, influence_theo=2, jalousie=6, lien_jessy_ilona=-2, controles=1),
}
BUNDLES = B

W = dict(autonomie_ilona=4, ilona_peut_finir_ses_phrases=6, communication=1.2, confiance=1.2, lien_jessy_ilona=0.8,
         influence_theo=-2.5, pression_stream=-1.5, jalousie=-1.5)


def nom(b):
    return sum(W.get(k, 0) * v for k, v in B[b].items())


F = 'arcs/%s'
A1 = F % 'arc_1/arc_1_printemps.rpy'
A2 = F % 'arc_2/arc_2_plage.rpy'
A3 = F % 'arc_3/arc_3_rentree.rpy'
A4 = F % 'arc_4/arc_4_noel.rpy'
A5 = F % 'arc_5/arc_5_examens.rpy'

DESIGN = {
    # ARC 1 : doux, mauvaises <= -15
    (A1, 130): ['J2', 'Sm', 'C', 'J4'],
    (A1, 228): ['C', 'Sm', 'J2'],
    (A1, 356): ['J2', 'S½', 'C½'],
    (A1, 441): ['A', 'J4', 'S½f', 'C'],
    (A1, 537): ['S½f', 'A½', 'C+', 'A'],
    # ARC 2 : mauvaises <= -26
    (A2, 111): ['J2', 'A+', 'Dm', 'C+'],
    (A2, 222): ['A+', 'J4', 'Dm'],
    (A2, 325): ['A+', 'A½', 'C+', 'C'],
    (A2, 408): ['C½', 'J2', 'A½', 'J4'],
    (A2, 530): ['S', 'Dm', 'C+', 'Sm', 'C'],
    (A2, 1009): ['C', 'A+', 'Dm', 'Sm'],
    # ARC 3 : mauvaises <= -30
    (A3, 219): ['Sf', 'C+', 'D', 'J4'],
    (A3, 384): ['A','S','C+','D'],
    (A3, 631): ['C+', 'A', 'Sf', 'D'],
    (A3, 800): ['S', 'A+', 'D', 'C+'],
    # ARC 4 : mauvaises <= -36
    (A4, 241): ['A+','A½','D','J4','Sm'],
    (A4, 391): ['A', 'Sf', 'C+', 'A½', 'D'],
    (A4, 694): ['A½', 'C½'],
    (A4, 812): ['D', 'C+', 'A', 'Sf', 'J6'],
    (A4, 1004): ['A','C+','S+','D','A½'],
    # ARC 5 : plus de tension, mauvaises <= -36
    (A5, 158): ['D½','C+','A+','C'],
    (A5, 296): ['C', 'C½', 'A+'],
    (A5, 526): ['C½','D','C+','S'],
    (A5, 771): ['D','C½','A+','D½'],
    (A5, 1007): ['Dm','C+','S','A+'],
    (A5, 1758): ['S', 'D', 'C+', 'A+'],
    (A5, 2142): ['D½', 'S', 'A½', 'A+'],
}

TEXT = {}
# nouvel ordre des options: indices d'origine dans l'ordre d'affichage
PERM = {
    (A2, 222): [1, 2, 0],
    (A2, 325): [1, 3, 2, 0],
    (A2, 530): [3, 1, 0, 4, 2],
    (A1, 537): [1, 3, 0, 2],
    (A3, 800): [1, 3, 0, 2],
    (A3, 219): [1, 2, 3, 0],
    (A4, 241): [2, 1, 3, 0, 4],
    (A4, 694): [1, 0],
    (A5, 1758): [3, 0, 1, 2],
    (A5, 771): [2, 0, 1, 3],
    (A5, 1007): [3, 2, 1, 0],
}

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    orig = json.load(open(os.path.join(here, 'menus_orig.json'), encoding='utf-8'))
    menus = collections.defaultdict(list)
    for o in orig:
        menus[(o['file'], o['menu'])].append(o)
    arcs = collections.defaultdict(lambda: [0, 0, 0, 0])
    for (f, ml), opts in sorted(menus.items()):
        arc = f.split('/')[1]
        if (f, ml) in DESIGN:
            d = [nom(b) for b in DESIGN[(f, ml)]]
            w = 1
        else:
            d = [o['mean'] for o in opts]
            w = opts[0]['n'] / 250
        m = statistics.mean(d)
        v = statistics.pvariance(d)
        a = arcs[arc]
        a[0] += max(d) * w if (f, ml) in DESIGN else max(o['mx'] for o in opts) * w
        a[1] += m * w
        a[2] += v * w
        a[3] += 1
        if (f, ml) in DESIGN:
            print(arc, ml, [round(x, 1) for x in d], 'mean %.1f var %.0f' % (m, v))
    tot = [0, 0, 0]
    for k, a in sorted(arcs.items()):
        print(k, 'max %.0f mean %.1f var %.0f' % tuple(a[:3]))
        if k in ('arc_1', 'arc_2', 'arc_3', 'arc_4', 'arc_5'):
            for i in range(3):
                tot[i] += a[i]
    print('A1-5 total max %.0f mean %.1f var %.0f' % tuple(tot))
