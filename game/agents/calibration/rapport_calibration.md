# Rapport calibration choix / verdict Jessy-Théo (état après compromis)

Date : 2026-12-15. Destiné à l'agent qui va retravailler le nombre de bonnes/mauvaises réponses par menu et les poids de chaque choix **en conservant la distribution de probabilité d'accès à la route Jessy** (cible ci-dessous).

Niveau de confiance global : moyenne-haute. Tout vient d'une sim Python maison (mini-interpréteur Ren'Py), jamais de Ren'Py réel. Rien n'est commité.

## 1. Objectif produit (décision utilisateur)

- Route Théo = route « normale / sanction », **pas la route par défaut** d'un joueur qui joue bien. Elle ne doit pas non plus devenir quasi inatteignable.
- Le joueur doit pouvoir réparer ses erreurs jusqu'à la fin de l'arc 6 sans déformer le sens narratif.
- Cible de probabilité à **préserver** (profil `p` = proba de choisir la meilleure option d'un menu, sinon hasard uniforme) :

| Profil | Jessy visé | Mesuré (250 parties, sim, vrai code) |
|---|---|---|
| Hasard pur | ~1 % | 1,2 % |
| p = .25 | ~33-35 % | 32,8 % |
| p = .40 | ~60-70 % | 70,4 % |
| p = .50 | ~87 % | 87,2 % |
| p = .65 | ~97 % | 97,2 % |
| p = .80 | 100 % | 100 % |
| Parfait | Jessy | score 619 |

Marge d'échantillon ±3 points. Après tout rework de menus, **réajuster `SEUIL_JESSY`** (bisection avec `rep.py`) pour retrouver ces chiffres.

## 2. Mécanique actuelle (vérifiée dans le code)

Fichiers :
- `game/script.rpy` : `default` des variables, `etat_relation()`, `SEUIL_JESSY = 220`, `SEUIL_ETAT_PROCHE/FRAGILE/ECOUTE = 200/40/4` (inchangés).
- `game/arcs/arc_6/arc_6_diplomes.rpy` : `arc6_calcule_verdict()` appelé dans `label arc_6_calcul` (avant `arc_6_decision`), plus à l'entrée de l'arc.
- `game/arcs/arc_7/arc_7_theo.rpy` : recalcule `controle_repetitif` (avec `arc6_reparations`) et le rappel d'ouverture.

Formule du verdict :

```
bonus_arc6 : stylo   rendu_explique +15 / rendu +5 / blague -5 / garde -10
             gateau  non "planete" (garder pour plus tard) +5
             palier  laisser +15 / excuse +15 (+1 réparation) / peur +10 / theo -15
             conv.   que_veux_tu +30 / aveu_interruptions +30 (+1 réparation) / continuer -5 / eviter -15 / partir -20
reparations_totales = interruptions_reparees + rep_arc6
controle_repetitif  = interruptions_ilona - reparations_totales
a_repare = souvenirs["jessy_repare"] or rep_arc6 > 0
espace  = autonomie*4 + ilona_peut_finir_ses_phrases*6 + reparations_totales*6
          + communication*1.2 + confiance*1.2 + lien_jessy_ilona*0.8
dette   = influence_theo*2.5 + max(0,controle_repetitif)*7 + pression_stream*1.5
          + jalousie*1.5 + confidences_laplage*3
posture = 8*jessy_nomme_sa_peur + 10*a_repare + 7*ilona_libre_sans_abandon
          + 4*maison_respectee + 4*ilona_pose_une_limite - 6*theo_utilise_une_verite
recidive = -4*max(0,controles-3) - 2*max(0,evitements-4)
score = round(espace + posture + recidive - dette + bonus_arc6)   (+15 si reparations_totales>=2 et a_repare)
route = theo si controle_repetitif >= 4 ; sinon jessy si score >= SEUIL_JESSY (220) ; sinon theo
```

Faits utiles :
- Max théorique cumulé des menus ≈ +709, min ≈ -784 (somme des max/min par menu ci-dessous).
- `interruptions_ilona` n'augmente qu'à 3 endroits (arc_2_plage:556, arc_4_noel:987, arc_5_examens:182, max 3). `interruptions_reparees +1` : arc_2_plage:1039, arc_3_rentree:831, arc_4_noel:1053 (conditionnel). Le verrou dur `>= 4` est donc **inatteignable** (0 cas sur 1 501 parties) : il ne sert plus que de garde-fou.
- Arc 4.5 : deux sous-arcs exclusifs appelés en fin de `arc_4_noel.rpy` (maid cafe si `lien_jessy_ilona>=10` et `communication>=25` et `confiance>=15`, `arc_4_5_theo` si `arc4_ilona_avec_theo`). Le sous-arc Théo ajoute un score fixe d'environ -32..-35 et `influence_theo` +4.6, `autonomie` -2.8 ; aucune partie « Théo seul » n'atteint Jessy.
- Fins Jessy : `ending_ilonanium` seulement si `ilonanium_points == 6` (sources : arc1:371, arc2:1182, arc3:1159, arc4:699, arc6:437, arc7_jessy:414) ET `arc7_jessy_fruit == 'goute'` ; sinon `ending_friend` / `ending_family` selon `arc7_jessy_relation`. Mesuré : 0 % hasard, ~2 % à p=.4-.5.
- Fins Théo : un seul menu non pondéré dans `arc_7_theo.rpy:~1335` (`bad_ending` vs `ending_neutre`) → 50/50. Hors scope du verdict.
- Menus Arc 7 (Jessy et Théo), valentine/white day Arc 5 (3 menus 1288/1312/1334) et Arc 4 nourriture (694) n'ont **aucun** effet sur le score.

## 3. Structure des menus (ce qui sera retravaillé)

Tiers observés dans les arcs 1-5 (cartographies `game/agents/cartographies/arc_5.md`) :
- S : autonomie +4, communication +2, confiance +2, pression -2.
- A : communication +4/+2, confiance +2/+1, jalousie -2/-1, lien +2/+1.
- C : communication -4/-2, confiance -2/-1, pression +2/+1, evitements +1.
- D : autonomie -4, confiance -4, influence +2, jalousie +6, lien -2, controles +1.

Constats chiffrés (random play, ancienne formule, tendance toujours valable) :
- Presque chaque menu a 1 option « évidente bonne » et 1 « évidente mauvaise » ; les options « blague » sont neutres (≈ +1.5 maintenant à cause de `lien +2 * 0.8`).
- Arc 5 porte l'essentiel de la variance (min -256 / max +156, 11 menus dont 3 neutres).
- Plus gros leviers (spread ≥ 90) : Arc 2 `arc_2_plage.rpy:530`, Arc 4 `arc_4_noel.rpy:812`, Arc 5 `arc_5_examens.rpy:1758`. Menus D à -40/-65 : Arc 2 530, Arc 3 219/384/631/800, Arc 4 391/812/1004, Arc 5 526/771/1007/1758.
- Position de la bonne option dans la liste : à vérifier (biais positionnel non mesuré). L'ordre source est donné dans les tableaux ci-dessous.

Résumé par arc (mots du tableau : bonne = Δ moyen > +3, mauvaise < -3, neutre sinon) :

| Arc | menus | options | bonnes | neutres | mauvaises | max cumulé | min cumulé |
|---|---|---|---|---|---|---|---|
| Arc 1 | 5 | 18 | 9 | 5 | 4 | +88 | -31 |
| Arc 2 | 7 | 26 | 10 | 5 | 11 | +96 | -150 |
| Arc 3 | 5 | 18 | 11 | 0 | 7 | +111 | -148 |
| Arc 4 | 6 | 25 | 14 | 4 | 7 | +138 | -144 |
| Arc 5 | 11 | 41 | 12 | 12 | 17 | +156 | -256 |
| Arc 6 | 5 | 19 | 7 | 5 | 7 | +97 | -50 |
| Arc 7 | 5 | 10 | 0 | 10 | 0 | +0 | +0 |
| Prologue | 3 | 11 | 4 | 6 | 1 | +23 | -5 |

## 4. Contraintes pour le rework

1. Garder la courbe Jessy% vs `p` du §1. Variables de réglage : nombre d'options bonnes/neutres/mauvaises par menu (change la proba d'une bonne option au hasard), poids Δ par option, `SEUIL_JESSY`.
2. Changer le nombre de bonnes réponses par menu change aussi le profil « hasard » : réajuster le seuil après chaque lot.
3. Le profil `p` de la sim choisit « la meilleure » par **Δ du verdict**. Si plusieurs options ont le même Δ max, tirage aléatoire entre elles.
4. Les menus de l'arc 6 comptent maintenant (via `bonus_arc6` : max +65, min -45 hors réparations/posture) ; leur impact total max cumulé ≈ +97 / min ≈ -50.
5. Ne pas casser : `etat_relation()` (seuils 200/40/4, gating d'options Arc 5 lignes ~1894/1918 via `arc5_etat_relation`), `souvenirs` flags (posture), `ilonanium_points`.
6. `arc6_ecoute_palier` est posé dans le menu d'écoute de l'arc 6 (4 options). Les anciens menus de l'arc 6 (stylo, gâteau, conversation) posent déjà `arc6_stylo`, `arc6_gateau_planete`, `arc6_conversation`.
7. Ne pas copier wholesale le fichier modifié de l'ami (`Downloads\analyse\code\arc_6_diplomes.rpy`) : régression de texte (« Ça pourrait autre chose »).
8. Règle utilisateur : pas de commit sans demande, pas de reformatage massif, fichiers `.rpy` en CRLF (le script.rpy a un warning LF/CRLF connu).

## 5. Outils de simulation (dans le repo : `tests/calibration_sim/`)

Python 3, aucun package externe. Scripts autonomes (chemins relatifs au dossier).
- `sim.py` : mini-interpréteur Ren'Py (parse tous les `.rpy` de `game/`, exécute `init python`, `default`, labels, menus, `if`, `$`, `jump`, `call`). Part de `label prologue_minecraft`. `sim.TRACK` liste les variables suivies. `sim.GATE` = snapshot à l'entrée de `arc_6_diplomes` (score pré-verdict). `sim.play(policy)` renvoie `trace` (labels visités → route/fin).
- `run2.py` : `make_policy(p)` (proba p de meilleure option par Δ du score, sinon hasard), `rank_policy`, `deltas()` (essaie chaque option dans un sous-run puis restaure l'état).
- `rep.py [N]` : monkeypatch `sim.score` pour utiliser le **vrai** `arc6_calcule_verdict` et sort pour p ∈ {0,.25,.4,.5,.65,.8,1} : score médian/p10/p90, % Jessy, fins, états, verrou. Commande :
  `python tests/calibration_sim/rep.py 250`. Après modif du code `.rpy`, les résultats suivent automatiquement (le sim relit les `.rpy`).
- `gen.py [N]` : 250 parties aléatoires, mesure par menu et par option le Δ du verdict, les Δ de variables, les flags `souvenirs` posés ; écrit `menus.json`. `mk.py` génère `menus.md` + `arcsum.md`.
- Limites connues : la sim ne couvre pas les `renpy.*` d'affichage ; les conditions d'options sont évaluées, donc `n` varie ; profils `p` ≠ joueur réel ; seed fixée pour la reproductibilité (`random.seed(11)` dans `rep.py`).

Procédure recommandée pour le rework :
1. Modifier les deltas de variables dans les `.rpy` (ou les coefficients du verdict).
2. `python tests/calibration_sim/gen.py 250 && python tests/calibration_sim/mk.py` pour vérifier le nombre de bonnes/neutres/mauvaises par menu.
3. `python tests/calibration_sim/rep.py 250`, comparer au tableau §1 ; ajuster `SEUIL_JESSY` (`game/script.rpy`) par bisection.
4. Valider par test manuel Ren'Py du menu d'excuses de l'arc 6 et d'un run complet.

## 6. Annexe : tous les menus (Δ du verdict, 250 parties, jeu de départ aléatoire)

Lecture : `n` = nombre de fois où l'option était disponible ; `Δscore moy` = effet moyen immédiat sur `arc6_score` si on la choisit ; `Δ vars` = variation moyenne des variables ; `flags` = souvenirs posés ; `état arc6` = variables arc 6 posées. Les lignes sont les lignes sources des options.


### Arc 1

**arcs/arc_1/arc_1_printemps.rpy:130** (`arc_1_printemps`) - 4 options : 1 bonnes / 2 neutres / 1 mauvaises, spread 16

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 133 | Accepter et partager ses biscuits. | 250 | +1.5 | +1..+2 | lien+2.0 |  |  |
| 2 | 143 | Lui demander si elle en a vraiment envie. | 250 | +10.7 | +10..+12 | conf+1.0 comm+1.0 auto+2.0 pres-0.2 |  |  |
| 3 | 155 | Refuser trop vite. | 250 | -5.0 | -5..-5 | conf-1.0 comm-2.0 pres+1.0 evit+1.0 |  |  |
| 4 | 170 | Faire une blague sur Minecraft. | 250 | +1.5 | +1..+2 | lien+2.0 |  |  |

**arcs/arc_1/arc_1_printemps.rpy:228** (`arc_1_printemps`) - 3 options : 1 bonnes / 1 neutres / 1 mauvaises, spread 16

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 231 | Lui demander de supprimer. | 250 | -5.1 | -6..-5 | conf-1.0 comm-2.0 pres+1.0 evit+1.0 |  |  |
| 2 | 244 | Lui demander de la garder si elle l'aime bien. | 250 | +10.8 | +10..+12 | conf+1.0 comm+1.0 auto+2.0 pres-0.3 |  |  |
| 3 | 256 | Poser pour une deuxième photo. | 250 | +1.6 | +1..+2 | lien+2.0 |  |  |

**arcs/arc_1/arc_1_printemps.rpy:356** (`arc_1_printemps`) - 3 options : 1 bonnes / 2 neutres / 0 mauvaises, spread 9

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 359 | Proposer de la garder pour la maison Minecraft. | 250 | +1.6 | +1..+2 | lien+2.0 |  |  |
| 2 | 370 | La laisser manger l'étoile. | 250 | +11.1 | +10..+12 | conf+1.0 comm+1.0 auto+2.0 ILO+1.0 pres-0.4 |  |  |
| 3 | 385 | Mentionner Monsieur Laplage. | 250 | +1.6 | +1..+2 | lien+2.0 |  |  |

**arcs/arc_1/arc_1_printemps.rpy:441** (`arc_1_printemps`) - 4 options : 3 bonnes / 0 neutres / 1 mauvaises, spread 38

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 444 | Répondre sincèrement : « J'aimerais bien. » | 250 | +8.8 | +8..+9 | conf+2.0 comm+4.0 lien+2.0 |  |  |
| 2 | 464 | Faire une blague pour détendre l'atmosphère. | 250 | +3.1 | +3..+4 | lien+4.0 |  |  |
| 3 | 476 | Laisser Ilona répondre. | 250 | +27.5 | +26..+30 | conf+2.0 comm+2.0 auto+4.0 finir+1.0 pres-0.5 |  |  |
| 4 | 490 | Nier trop vite. | 250 | -10.2 | -11..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |

**arcs/arc_1/arc_1_printemps.rpy:537** (`arc_1_printemps`) - 4 options : 3 bonnes / 0 neutres / 1 mauvaises, spread 38

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 540 | Lui demander ce qui l'aiderait. | 250 | +27.9 | +26..+30 | conf+2.0 comm+2.0 auto+4.0 finir+1.0 pres-0.7 |  |  |
| 2 | 553 | Faire une petite blague, puis répondre vraiment. | 250 | +8.8 | +8..+9 | conf+2.0 comm+4.0 lien+2.0 |  |  |
| 3 | 568 | Se défendre. | 250 | -10.2 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |
| 4 | 580 | Lui dire qu'elle peut prendre son temps. | 250 | +27.9 | +26..+30 | conf+2.0 comm+2.0 auto+4.0 finir+1.0 pres-0.7 |  |  |


### Arc 2

**arcs/arc_2/arc_2_plage.rpy:111** (`arc_2_plage`) - 4 options : 1 bonnes / 1 neutres / 2 mauvaises, spread 23

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 114 | Faire une blague sur le château de sable impossible. | 250 | +1.5 | +1..+2 | lien+2.0 |  |  |
| 2 | 120 | Demander simplement qui vient. | 250 | +4.3 | +4..+5 | conf+1.0 comm+2.0 lien+1.0 |  |  |
| 3 | 130 | Répondre trop vite à propos de Théo. | 250 | -18.3 | -19..-18 | conf-2.0 jal+3.0 auto-2.0 inf+1.0 ctrl+1.0 lien-1.0 |  |  |
| 4 | 146 | Se taire. | 250 | -5.2 | -7..-5 | conf-1.0 comm-2.0 pres+1.0 evit+1.0 |  |  |

**arcs/arc_2/arc_2_plage.rpy:222** (`arc_2_plage`) - 3 options : 1 bonnes / 1 neutres / 1 mauvaises, spread 29

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 225 | L'aider sans commenter son désordre. | 250 | +11.2 | +10..+12 | conf+1.0 comm+1.0 auto+2.0 pres-0.5 |  |  |
| 2 | 234 | Faire une blague sur la zone Ilona. | 250 | +1.6 | +1..+2 | lien+2.0 |  |  |
| 3 | 242 | Regarder surtout ce que fait Théo. | 250 | -18.2 | -19..-18 | conf-2.0 jal+3.0 auto-2.0 inf+1.0 ctrl+1.0 lien-1.0 |  |  |

**arcs/arc_2/arc_2_plage.rpy:325** (`arc_2_plage`) - 4 options : 2 bonnes / 0 neutres / 2 mauvaises, spread 21

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 328 | Le remercier sincèrement. | 250 | +10.4 | +8..+12 | conf+2.0 comm+4.0 lien+2.0 jal-1.1 |  |  |
| 2 | 340 | Chercher aussi et trouver autre chose. | 250 | +3.2 | +3..+4 | lien+4.0 |  |  |
| 3 | 352 | Faire une blague pour masquer sa blessure. | 250 | -10.3 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |
| 4 | 365 | Se taire et encaisser. | 250 | -10.3 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |

**arcs/arc_2/arc_2_plage.rpy:408** (`arc_2_plage`) - 4 options : 1 bonnes / 2 neutres / 1 mauvaises, spread 11

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 411 | Se taire et garder pour soi. | 250 | -5.4 | -8..-5 | conf-1.0 comm-2.0 pres+1.0 evit+1.0 |  |  |
| 2 | 423 | Proposer de refaire la photo, avec légèreté. | 250 | -0.3 | -1..+0 | comm+1.0 jal+1.0 |  |  |
| 3 | 436 | Dire que la composition est bizarre, sans insister. | 250 | +5.2 | +4..+6 | conf+1.0 comm+2.0 lien+1.0 jal-0.5 |  |  |
| 4 | 448 | Accepter la photo et complimenter Ilona. | 250 | +1.6 | +1..+2 | lien+2.0 |  |  |

**arcs/arc_2/arc_2_plage.rpy:530** (`arc_2_plage`) - 5 options : 2 bonnes / 0 neutres / 3 mauvaises, spread 103

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 533 | Lui faire confiance et proposer d'en parler au retour. | 250 | +40.9 | +38..+43 | conf+3.0 comm+3.0 auto+6.0 pres-1.8 | ilona_libre_sans_abandon |  |
| 2 | 551 | Dire oui, puis les suivre discrètement. | 250 | -61.6 | -62..-61 | conf-6.0 jal+9.0 auto-6.0 inf+3.0 int+1.0 ctrl+1.0 lien-3.0 |  |  |
| 3 | 576 | Cacher sa jalousie derrière une blague. | 250 | -18.7 | -21..-18 | conf-3.0 comm-6.0 jal+2.0 pres+3.0 evit+1.0 |  |  |
| 4 | 594 | Dire qu'il a besoin de dix minutes pour respirer. | 250 | +23.2 | +21..+26 | conf+3.0 comm+6.0 jal-1.4 lien+3.0 | jessy_nomme_sa_peur |  |
| 5 | 615 | Partir sans répondre. | 250 | -15.7 | -18..-15 | conf-3.0 comm-6.0 pres+3.0 evit+1.0 |  |  |

**arcs/arc_2/arc_2_plage.rpy:1009** (`arc_2_plage`) - 4 options : 2 bonnes / 0 neutres / 2 mauvaises, spread 56

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1012 | Se taire trop longtemps. | 250 | -10.7 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |
| 2 | 1029 | Reconnaître précisément son erreur. | 250 | +19.2 | +8..+35 | conf+2.0 comm+4.0 lien+2.0 jal-1.2 rep+0.2 | jessy_repare |  |
| 3 | 1074 | Demander ce qui s'est passé avec Théo. | 250 | -36.5 | -41..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 |  |  |
| 4 | 1096 | Nommer sa peur sans accuser. | 250 | +17.0 | +8..+20 | conf+2.0 comm+4.0 lien+2.0 jal-1.2 | jessy_nomme_sa_peur |  |

**arcs/arc_2/arc_2_plage.rpy:1177** (`arc_2_plage`) - 2 options : 1 bonnes / 1 neutres / 0 mauvaises, spread 4

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1180 | La laisser manger la gelée lumineuse avant d'en construire une version Minecraft. | 85 | +4.5 | +1..+6 | lien+2.0 ILO+1.0 | maison_respectee |  |
| 2 | 1193 | Poser un bloc lumineux dehors sans rien dire. | 250 | +0.0 | +0..+0 |  |  |  |


### Arc 3

**arcs/arc_3/arc_3_rentree.rpy:219** (`arc_3_rentree`) - 4 options : 2 bonnes / 0 neutres / 2 mauvaises, spread 66

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 222 | Regarder Ilona d'abord. | 250 | +29.3 | +26..+30 | conf+2.0 comm+2.0 auto+4.0 pres-1.7 finir+1.0 |  |  |
| 2 | 245 | Se taire et laisser passer. | 250 | -10.8 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |
| 3 | 259 | Défendre Ilona immédiatement. | 250 | -36.6 | -41..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 |  |  |
| 4 | 282 | Faire une blague pour désamorcer. | 250 | +3.2 | +3..+4 | lien+4.0 |  |  |

**arcs/arc_3/arc_3_rentree.rpy:384** (`arc_3_rentree`) - 4 options : 3 bonnes / 0 neutres / 1 mauvaises, spread 60

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 387 | Annoncer qu'il a besoin d'air, et revenir. | 250 | +15.3 | +8..+20 | conf+2.0 comm+4.0 lien+2.0 jal-1.3 | jessy_nomme_sa_peur |  |
| 2 | 406 | Aider sans se mettre au centre. | 250 | +23.4 | +20..+24 | conf+2.0 comm+2.0 auto+4.0 pres-1.7 |  |  |
| 3 | 420 | Demander franchement ce qu'elle ressent. | 250 | +23.4 | +20..+24 | conf+2.0 comm+2.0 auto+4.0 pres-1.7 |  |  |
| 4 | 439 | Faire une blague acide pour cacher sa blessure. | 250 | -36.8 | -41..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 |  |  |

**arcs/arc_3/arc_3_rentree.rpy:631** (`arc_3_rentree`) - 4 options : 2 bonnes / 0 neutres / 2 mauvaises, spread 66

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 634 | Se taire pour ne pas exploser. | 250 | -11.0 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |
| 2 | 657 | Admettre la blessure sans baisser les yeux. | 250 | +11.0 | +8..+12 | conf+2.0 comm+4.0 lien+2.0 jal-1.4 |  |  |
| 3 | 672 | Refuser le duel, mais pas la colère. | 250 | +29.1 | +26..+30 | conf+2.0 comm+2.0 auto+4.0 pres-1.5 finir+1.0 |  |  |
| 4 | 688 | Lui rentrer dedans. | 250 | -37.0 | -41..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 |  |  |

**arcs/arc_3/arc_3_rentree.rpy:800** (`arc_3_rentree`) - 4 options : 2 bonnes / 0 neutres / 2 mauvaises, spread 54

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 803 | Lui dire qu'il l'aime trop pour faire semblant. | 250 | +17.1 | +14..+18 | conf+2.0 comm+4.0 jal-1.6 finir+1.0 lien+2.0 |  |  |
| 2 | 821 | S'excuser sans se rendre petit. | 250 | +16.9 | +8..+35 | conf+2.0 comm+4.0 jal-1.6 lien+2.0 rep+0.2 | jessy_repare |  |
| 3 | 844 | Demander une réponse sur ses sentiments. | 250 | -37.3 | -41..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 |  |  |
| 4 | 865 | Promettre que Théo ne compte pas. | 250 | -11.2 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |

**arcs/arc_3/arc_3_rentree.rpy:1141** (`arc_3_rentree`) - 2 options : 2 bonnes / 0 neutres / 0 mauvaises, spread 7

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1144 | Proposer d'en garder une trace dans la salle secrète. | 187 | +4.2 | +1..+6 | lien+2.0 | maison_respectee |  |
| 2 | 1155 | La laisser la manger pendant qu'elle réfléchit. | 187 | +11.7 | +10..+12 | conf+1.0 comm+1.0 auto+2.0 ILO+1.0 pres-0.9 |  |  |


### Arc 4

**arcs/arc_4/arc_4_5_maid_cafe.rpy:90** (`arc_4_5_maid_cafe`) - 3 options : 1 bonnes / 2 neutres / 0 mauvaises, spread 10

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 93 | Accepter avec curiosité honnête. | 16 | +1.6 | +1..+2 | lien+2.0 |  |  |
| 2 | 103 | Faire une blague pour désamorcer la gêne. | 16 | +1.6 | +1..+2 | lien+2.0 |  |  |
| 3 | 113 | Demander si Ilona est sûre. | 16 | +11.1 | +10..+12 | conf+1.0 comm+1.0 auto+2.0 pres-0.4 |  |  |

**arcs/arc_4/arc_4_noel.rpy:241** (`arc_4_noel`) - 5 options : 4 bonnes / 0 neutres / 1 mauvaises, spread 38

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 244 | Préparer un aveu pour accompagner la miniature. | 250 | +13.2 | +8..+16 | conf+2.0 comm+4.0 jal-1.6 lien+2.0 | maison_respectee |  |
| 2 | 261 | Prévoir de lui offrir la miniature comme un souvenir, avec ses erreurs. | 250 | +13.2 | +8..+16 | conf+2.0 comm+4.0 jal-1.6 lien+2.0 | maison_respectee |  |
| 3 | 278 | Paniquer et acheter un cadeau neutre à la place. | 250 | -11.3 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |
| 4 | 295 | Ajouter une blague à la miniature pour désamorcer le poids. | 250 | +3.2 | +3..+4 | lien+4.0 |  |  |
| 5 | 309 | Ne rien offrir ce soir et miser sur la conversation seule. | 250 | +26.5 | +20..+32 | conf+2.0 comm+2.0 auto+4.0 pres-1.7 | jessy_nomme_sa_peur |  |

**arcs/arc_4/arc_4_noel.rpy:391** (`arc_4_noel`) - 5 options : 3 bonnes / 0 neutres / 2 mauvaises, spread 67

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 394 | Reconnaître le cadeau mais nommer sa propre douleur. | 250 | +11.2 | +8..+12 | conf+2.0 comm+4.0 jal-1.6 lien+2.0 |  |  |
| 2 | 412 | Poser une question simple à Ilona. | 250 | +29.5 | +26..+30 | conf+2.0 comm+2.0 auto+4.0 pres-1.8 finir+1.0 |  |  |
| 3 | 430 | Rester silencieux et encaisser seul. | 250 | -11.4 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |
| 4 | 447 | Dire une vérité crue sans filtre. | 250 | +8.8 | +8..+9 | conf+2.0 comm+4.0 lien+2.0 |  |  |
| 5 | 462 | Faire une remarque acide qui déborde. | 250 | -37.6 | -41..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 |  |  |

**arcs/arc_4/arc_4_noel.rpy:694** (`arc_4_noel`) - 2 options : 0 bonnes / 2 neutres / 0 mauvaises, spread 0

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 697 | Le manger pour gagner du temps. | 250 | +0.0 | +0..+0 | ILO+1.0 |  |  |
| 2 | 704 | Le garder pour plus tard. | 250 | +0.0 | +0..+0 |  |  |  |

**arcs/arc_4/arc_4_noel.rpy:812** (`arc_4_noel`) - 5 options : 3 bonnes / 0 neutres / 2 mauvaises, spread 90

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 815 | Demander ce que le cadeau de Théo signifie vraiment pour elle. | 250 | -56.1 | -59..-54 | conf-6.0 jal+9.0 auto-6.0 inf+3.0 ctrl+1.0 lien-3.0 |  |  |
| 2 | 840 | Offrir le cadeau neutre en essayant de sauver la face. | 51 | -16.9 | -18..-15 | conf-3.0 comm-6.0 pres+3.0 evit+1.0 |  |  |
| 3 | 862 | Offrir la miniature en avouant qu'elle porte trop de sens. | 169 | +17.6 | +13..+22 | conf+3.0 comm+6.0 jal-2.3 lien+3.0 | maison_respectee |  |
| 4 | 919 | Ne rien offrir et avouer la peur sans filtre. | 30 | +34.1 | +31..+36 | conf+3.0 comm+3.0 auto+6.0 pres-2.0 |  |  |
| 5 | 947 | Proposer de marcher ensemble sans parler de cadeaux. | 250 | +4.8 | +4..+5 | lien+6.0 |  |  |

**arcs/arc_4/arc_4_noel.rpy:1004** (`arc_4_noel`) - 5 options : 3 bonnes / 0 neutres / 2 mauvaises, spread 75

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1007 | Demander ce qu'elle attend de lui, concrètement. | 250 | +23.4 | +20..+24 | conf+2.0 comm+2.0 auto+4.0 pres-1.7 |  |  |
| 2 | 1024 | Accepter la limite en silence, juste acquiescer. | 250 | -11.5 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |
| 3 | 1044 | Accueillir la limite sans se défendre. | 250 | +36.9 | +26..+68 | conf+2.0 comm+2.0 auto+4.0 pres-1.7 finir+1.0 rep+0.3 | jessy_repare |  |
| 4 | 1066 | Dire qu'elle a raison mais que Théo joue quand même. | 250 | -38.5 | -41..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 |  |  |
| 5 | 1085 | Nommer sa peur sans s'effondrer. | 250 | +14.2 | +8..+20 | conf+2.0 comm+4.0 jal-1.7 lien+2.0 | jessy_nomme_sa_peur |  |


### Arc 5

**arcs/arc_5/arc_5_examens.rpy:158** (`arc_5_examens`) - 4 options : 1 bonnes / 0 neutres / 3 mauvaises, spread 57

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 161 | Demander à Ilona si elle voulait vraiment ce thé-là. | 250 | -45.7 | -48..-43 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 int+1.0 ctrl+1.0 lien-2.0 |  |  |
| 2 | 184 | Proposer d'aller chercher autre chose, quelque chose de personnel. | 250 | -38.7 | -41..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 |  |  |
| 3 | 206 | Remercier Théo sincèrement. | 250 | +11.4 | +8..+12 | conf+2.0 comm+4.0 jal-1.7 lien+2.0 |  |  |
| 4 | 223 | Ne rien dire. Avaler la pilule. | 250 | -11.6 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |

**arcs/arc_5/arc_5_examens.rpy:296** (`arc_5_examens`) - 3 options : 1 bonnes / 0 neutres / 2 mauvaises, spread 12

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 299 | Changer de sujet. Parler des examens. | 250 | -6.6 | -8..-5 | conf-1.0 comm-2.0 pres+1.0 evit+1.0 |  |  |
| 2 | 318 | Dire qu'il lui fait confiance pour gérer. | 250 | -6.6 | -8..-5 | conf-1.0 comm-2.0 pres+1.0 evit+1.0 |  |  |
| 3 | 332 | Admettre qu'il ne lui a pas demandé parce qu'il avait peur de la réponse. | 250 | +5.7 | +4..+6 | conf+1.0 comm+2.0 jal-0.9 lien+1.0 |  |  |

**arcs/arc_5/arc_5_examens.rpy:526** (`arc_5_examens`) - 4 options : 1 bonnes / 0 neutres / 3 mauvaises, spread 69

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 529 | Ne pas répondre tout de suite. Attendre. Réfléchir. | 231 | -11.9 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |
| 2 | 553 | « Tu es sûre que ça va ? Tu annules beaucoup ces derniers temps. » | 231 | -39.3 | -41..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 |  |  |
| 3 | 573 | « C'est la troisième fois ce mois-ci. Je commence à me demander si c'est vraiment la fatigue. » | 231 | -39.3 | -41..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 |  |  |
| 4 | 594 | « D'accord. Repose-toi bien. Je suis là si tu as besoin. » | 231 | +29.3 | +21..+31 | conf+2.0 comm+2.0 auto+4.0 pres-1.9 | ilona_libre_sans_abandon |  |

**arcs/arc_5/arc_5_examens.rpy:610** (`arc_5_examens`) - 2 options : 1 bonnes / 0 neutres / 1 mauvaises, spread 13

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 613 | « Que je comprends. Et que ça me fait chier quand même. » | 57 | +5.8 | +4..+6 | conf+1.0 comm+2.0 jal-0.9 lien+1.0 |  |  |
| 2 | 631 | « Rien de spécial. Repose-toi bien. » | 57 | -7.1 | -8..-5 | conf-1.0 comm-2.0 pres+1.0 evit+1.0 |  |  |

**arcs/arc_5/arc_5_examens.rpy:771** (`arc_5_examens`) - 4 options : 1 bonnes / 0 neutres / 3 mauvaises, spread 51

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 774 | « Elle t'a demandé à toi ? » | 231 | -39.6 | -41..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 |  |  |
| 2 | 797 | Rester silencieux. Observer Théo. | 231 | -11.9 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |
| 3 | 813 | « Tant mieux qu'elle ait quelqu'un pour l'aider. » | 231 | +11.7 | +8..+12 | conf+2.0 comm+4.0 jal-1.9 lien+2.0 |  |  |
| 4 | 830 | « Tu passes beaucoup de temps avec elle ces derniers temps. » | 231 | -39.6 | -41..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 |  |  |

**arcs/arc_5/arc_5_examens.rpy:1007** (`arc_5_scene_3`) - 4 options : 2 bonnes / 0 neutres / 2 mauvaises, spread 76

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1010 | Accepter partiellement. Certaines choses peuvent être gérées. | 250 | -39.7 | -42..-36 | conf-4.0 jal+6.0 auto-4.0 inf+2.0 ctrl+1.0 lien-2.0 pres+0.1 |  |  |
| 2 | 1035 | Accepter. Laisser Théo gérer. | 250 | -47.7 | -50..-44 | conf-4.0 jal+6.0 auto-4.0 inf+4.0 pres+2.1 ctrl+1.0 lien-2.0 |  |  |
| 3 | 1062 | Refuser net. Ce n'est pas à eux de décider pour elle. | 250 | +28.6 | +24..+29 | conf+2.0 comm+2.0 auto+4.0 inf-2.0 pres-1.9 |  |  |
| 4 | 1092 | Demander pourquoi il ne propose pas à Ilona directement. | 250 | +26.1 | +23..+27 | conf+2.0 comm+2.0 auto+4.0 inf-1.0 pres-1.9 |  |  |

**arcs/arc_5/arc_5_examens.rpy:1288** (`arc_5_scene_3`) - 4 options : 0 bonnes / 4 neutres / 0 mauvaises, spread 0

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1291 | Rester figé. Il a trop peur de comprendre de travers. | 19 | +0.0 | +0..+0 |  |  |  |
| 2 | 1294 | Faire une blague sur leurs blocs. Laisser le moment respirer. | 19 | +0.0 | +0..+0 |  |  |  |
| 3 | 1297 | La remercier. Sans chercher de réponse cachée. | 19 | +0.0 | +0..+0 |  |  |  |
| 4 | 1300 | Lui demander ce qu'elle veut que ce geste signifie. | 19 | +0.0 | +0..+0 |  |  |  |

**arcs/arc_5/arc_5_examens.rpy:1312** (`arc_5_scene_3`) - 4 options : 0 bonnes / 4 neutres / 0 mauvaises, spread 0

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1315 | Cacher sa déception derrière un « pas grave ». | 15 | +0.0 | +0..+0 |  |  |  |
| 2 | 1318 | Faire une blague sur l'étiquette « amitié ». | 15 | +0.0 | +0..+0 |  |  |  |
| 3 | 1321 | La remercier et accepter le geste pour ce qu'il est. | 15 | +0.0 | +0..+0 |  |  |  |
| 4 | 1324 | Lui dire qu'il tient aussi à leur amitié, sans réclamer davantage. | 15 | +0.0 | +0..+0 |  |  |  |

**arcs/arc_5/arc_5_examens.rpy:1334** (`arc_5_scene_3`) - 4 options : 0 bonnes / 4 neutres / 0 mauvaises, spread 0

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1337 | Prétendre que ça ne lui fait rien. Fermer la conversation. | 216 | +0.0 | +0..+0 |  |  |  |
| 2 | 1340 | Désamorcer avec une blague sur les chocolats d'Alexandre. | 216 | +0.0 | +0..+0 |  |  |  |
| 3 | 1343 | Lui dire qu'il est content de la voir, cadeau ou non. | 216 | +0.0 | +0..+0 |  |  |  |
| 4 | 1346 | Lui demander ce dont elle a envie maintenant. | 216 | +0.0 | +0..+0 |  |  |  |

**arcs/arc_5/arc_5_examens.rpy:1758** (`arc_5_scene_3`) - 4 options : 2 bonnes / 0 neutres / 2 mauvaises, spread 95

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1761 | « J'ai peur. Mais ma peur ne devrait pas devenir ton problème. » | 250 | +37.4 | +31..+44 | conf+3.0 comm+3.0 auto+6.0 pres-2.6 | jessy_nomme_sa_peur |  |
| 2 | 1826 | « Bien sûr que je te fais confiance. C'est Théo le problème. » | 250 | -58.0 | -59..-54 | conf-6.0 jal+9.0 auto-6.0 inf+3.0 ctrl+1.0 lien-3.0 |  |  |
| 3 | 1857 | « Je ne sais pas. J'ai besoin de temps pour réfléchir. » | 250 | -17.0 | -18..-15 | conf-3.0 comm-6.0 pres+3.0 evit+1.0 |  |  |
| 4 | 1918 | « J'ai peur. Et je ne sais pas si je te fais confiance. Les deux sont vrais. » | 250 | +19.7 | +13..+26 | conf+3.0 comm+6.0 jal-2.9 lien+3.0 | jessy_nomme_sa_peur |  |

**arcs/arc_5/arc_5_examens.rpy:2142** (`arc_5_scene_3`) - 4 options : 3 bonnes / 0 neutres / 1 mauvaises, spread 39

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 2145 | Tenter de réparer avec un grand geste. Parce qu'il ne sait pas faire autrement. | 250 | -12.0 | -13..-10 | conf-2.0 comm-4.0 pres+2.0 evit+1.0 |  |  |
| 2 | 2177 | Lui offrir de l'espace. Vraiment. Sans condition. | 250 | +26.6 | +20..+31 | conf+2.0 comm+2.0 auto+4.0 pres-1.8 | ilona_libre_sans_abandon |  |
| 3 | 2216 | Lui poser la question en retour. Parce qu'il a le droit de savoir aussi. | 250 | +10.6 | +4..+15 | conf+1.1 comm+4.0 jal-1.9 lien+2.0 |  |  |
| 4 | 2253 | Lui dire ce qu'il a compris. Sans cadeau. Avec des mots. | 250 | +11.7 | +8..+12 | conf+2.0 comm+4.0 jal-1.9 lien+2.0 |  |  |


### Arc 6

**arcs/arc_6/arc_6_diplomes.rpy:276** (`arc_6_diplomes`) - 4 options : 2 bonnes / 0 neutres / 2 mauvaises, spread 25

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 278 | Le rendre, et dire pourquoi tu l'as gardé. | 250 | +15.0 | +14..+16 |  |  | {"arc6_stylo": "rendu_explique"} |
| 2 | 329 | Le garder encore un peu. | 250 | -10.0 | -10..-10 |  |  | {"arc6_stylo": "garde"} |
| 3 | 350 | Le rendre, sans rien ajouter. | 250 | +5.0 | +4..+6 |  |  | {"arc6_stylo": "rendu"} |
| 4 | 364 | En faire une blague. | 250 | -5.0 | -6..-4 |  |  | {"arc6_stylo": "blague"} |

**arcs/arc_6/arc_6_diplomes.rpy:470** (`arc_6_diplomes`) - 2 options : 0 bonnes / 1 neutres / 1 mauvaises, spread 5

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 473 | La garder pour plus tard. | 250 | +0.0 | +0..+0 |  |  |  |
| 2 | 482 | La manger maintenant. | 250 | -5.0 | -6..-4 | ILO+1.0 |  | {"arc6_gateau_planete": true} |

**arcs/arc_6/arc_6_diplomes.rpy:1165** (`arc_6_diplomes`) - 4 options : 3 bonnes / 0 neutres / 1 mauvaises, spread 48

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1167 | La laisser continuer. | 250 | +15.0 | +14..+16 |  |  | {"arc6_ecoute_palier": "laisser"} |
| 2 | 1176 | Lui demander si elle parle de Théo. | 250 | -15.0 | -16..-14 |  |  | {"arc6_ecoute_palier": "theo"} |
| 3 | 1189 | S'excuser, précisément. | 250 | +33.2 | +20..+53 |  |  | {"arc6_ecoute_palier": "excuse"} |
| 4 | 1205 | Dire qu'il a peur de la perdre, sans le poser sur elle. | 250 | +10.0 | +10..+10 |  |  | {"arc6_ecoute_palier": "peur"} |

**arcs/arc_6/arc_6_diplomes.rpy:1646** (`arc_6_diplomes`) - 5 options : 2 bonnes / 0 neutres / 3 mauvaises, spread 69

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1649 | « Je veux que tu restes. Mais pas pour me porter. » | 250 | +30.0 | +30..+30 |  |  | {"arc6_conversation": "que_veux_tu"} |
| 2 | 1661 | « Théo veut une place dans ton futur. » | 250 | -15.0 | -16..-14 |  |  | {"arc6_conversation": "eviter"} |
| 3 | 1675 | « Je t'ai coupée toute l'année. Je veux apprendre à te laisser finir. » | 250 | +48.7 | +36..+68 |  |  | {"arc6_conversation": "aveu_interruptions"} |
| 4 | 1684 | Ne pas répondre. | 250 | -20.0 | -20..-20 |  |  | {"arc6_conversation": "partir"} |
| 5 | 1693 | « J'ai rien à mettre en face de Tokyo. » | 250 | -5.0 | -6..-4 |  |  | {"arc6_conversation": "continuer"} |

**arcs/arc_6/arc_6_diplomes.rpy:1909** (`arc_6_decision_jessy`) - 4 options : 0 bonnes / 4 neutres / 0 mauvaises, spread 0

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1912 | Une porte qui donne sur l'extérieur, sans mur autour. | 14 | +0.0 | +0..+0 |  |  |  |
| 2 | 1919 | Deux panneaux : « finir ses phrases » et « droit de partir ». | 14 | +0.0 | +0..+0 |  |  |  |
| 3 | 1925 | Rien. Juste rester connectés en silence. | 14 | +0.0 | +0..+0 |  |  |  |
| 4 | 1931 | Un cadenas sur le coffre commun. | 14 | +0.0 | +0..+0 |  |  |  |


### Arc 7

**arcs/arc_7/arc_7_jessy.rpy:410** (`arc_7_jessy_scene_3`) - 2 options : 0 bonnes / 2 neutres / 0 mauvaises, spread 0

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 412 | La laisser goûter. | 14 | +0.0 | +0..+0 | ILO+1.0 |  |  |
| 2 | 423 | Le laisser à la montagne. | 14 | +0.0 | +0..+0 |  |  |  |

**arcs/arc_7/arc_7_jessy.rpy:442** (`arc_7_jessy_scene_3`) - 2 options : 0 bonnes / 2 neutres / 0 mauvaises, spread 0

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 444 | Dire qu'il tient à leur amitié. | 14 | +0.0 | +0..+0 |  |  |  |
| 2 | 452 | Lui avouer ce qu'il ressent. | 14 | +0.0 | +0..+0 |  |  |  |

**arcs/arc_7/arc_7_jessy.rpy:696** (`arc_7_jessy_scene_5`) - 2 options : 0 bonnes / 2 neutres / 0 mauvaises, spread 0

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 698 | Il tient à elle, mais veut rester son ami. | 14 | +0.0 | +0..+0 |  |  |  |
| 2 | 723 | Il l'aime aussi et veut essayer. | 14 | +0.0 | +0..+0 |  |  |  |

**arcs/arc_7/arc_7_jessy.rpy:749** (`arc_7_jessy_scene_5`) - 2 options : 0 bonnes / 2 neutres / 0 mauvaises, spread 0

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 751 | Garder son hamac et prendre leur temps. | 4 | +0.0 | +0..+0 |  |  |  |
| 2 | 758 | Rejoindre Ilona dans la tente après en avoir parlé. | 4 | +0.0 | +0..+0 |  |  |  |

**arcs/arc_7/arc_7_theo.rpy:1335** (`arc_7_theo`) - 2 options : 0 bonnes / 2 neutres / 0 mauvaises, spread 0

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1338 | Proposer de décaler les sponsors et d'annuler le live. | 236 | +0.0 | +0..+0 |  |  |  |
| 2 | 1408 | Maintenir le live, alléger le reste. | 236 | +0.0 | +0..+0 |  |  |  |


### Prologue

**arcs/prologue/prologue_minecraft.rpy:101** (`prologue_minecraft`) - 4 options : 1 bonnes / 2 neutres / 1 mauvaises, spread 13

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 104 | Déclarer une guerre de poulets. | 250 | +2.0 | +2..+2 | lien+2.0 |  |  |
| 2 | 114 | Réagir trop vite. | 250 | -5.0 | -5..-5 | conf-1.0 comm-2.0 pres+1.0 evit+1.0 |  |  |
| 3 | 130 | Faire une blague avant de regarder les dégâts. | 250 | +2.0 | +2..+2 | lien+2.0 |  |  |
| 4 | 137 | Réparer ensemble. | 250 | +8.0 | +8..+8 | conf+1.0 comm+2.0 lien+1.0 | maison_respectee |  |

**arcs/prologue/prologue_minecraft.rpy:155** (`prologue_minecraft`) - 4 options : 1 bonnes / 3 neutres / 0 mauvaises, spread 9

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 158 | La laisser essayer son idée de serre. | 250 | +10.8 | +10..+12 | conf+1.0 comm+1.0 auto+2.0 pres-0.3 |  |  |
| 2 | 178 | Répondre par une idée encore plus stupide. | 250 | +1.5 | +1..+2 | lien+2.0 |  |  |
| 3 | 196 | Chercher avec elle une solution franchement inutile. | 250 | +1.5 | +1..+2 | lien+2.0 |  |  |
| 4 | 212 | Proposer d'assumer le désastre jusqu'au bout. | 250 | +1.5 | +1..+2 | lien+2.0 |  |  |

**arcs/prologue/prologue_minecraft.rpy:273** (`prologue_minecraft`) - 3 options : 2 bonnes / 1 neutres / 0 mauvaises, spread 3

| # | ligne | option | n | Δscore moy | min..max | Δ vars moy | flags | état arc6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 276 | Accepter tout de suite. | 250 | +4.4 | +4..+5 | conf+1.0 comm+2.0 lien+1.0 |  |  |
| 2 | 284 | Faire une blague avant d'accepter. | 250 | +1.6 | +1..+2 | lien+2.0 |  |  |
| 3 | 290 | Demander une minute pour se préparer. | 250 | +4.4 | +4..+5 | conf+1.0 comm+2.0 lien+1.0 |  |  |

