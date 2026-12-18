# Analyse des menus par arc (source : annexe §6 de rapport_calibration.md)

Date : 2026-12-15. Calculé par script sur l'annexe du rapport (sim, 250 parties). Pas de lecture directe des `.rpy`, pas de nouvelle sim. Confiance moyenne-haute.

Classification : **mauvaise** = Δscore moyen < -3, **neutre** = -3..+5, **bonne** = > +5.
(Le rapport utilisait bonne > +3 : les blagues `lien+4` = +3.2 tombaient en « bonne ». Corrigé ici, voir §4.)

## 1. Par arc

| Arc | menus | avec effet score | options | opt/menu | bonnes | neutres | mauvaises | %B | %M | Δ hasard | max cumulé | min cumulé | % variance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Prologue | 3 | 3 | 11 | 3.7 | 2 | 8 | 1 | 18 | 9 | +9 | +23 | -2 | ~2 % |
| Arc 1 | 5 | 5 | 18 | 3.6 | 8 | 6 | 4 | 44 | 22 | +30 | +88 | -29 | ~8 % |
| Arc 2 | 7 | 7 | 26 | 3.7 | 7 | 8 | 11 | 27 | 42 | -15 | +96 | -150 | ~17 % |
| Arc 3 | 5 | 5 | 18 | 3.6 | 9 | 2 | 7 | 50 | 39 | +5 | +111 | -144 | ~17 % |
| Arc 4 | 6 | 5 | 25 | 4.2 | 12 | 6 | 7 | 48 | 28 | +15 | +138 | -142 | ~19 % |
| Arc 5 | 11 | 8 | 41 | 3.7 | 12 | 12 | 17 | 29 | 41 | **-63** | +156 | **-256** | **~28 %** |
| Arc 6 | 5 | 4 | 19 | 3.8 | 6 | 6 | 7 | 32 | 37 | +17 | +97 | -50 | ~10 % |
| Arc 7 | 5 | 0 | 10 | 2.0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 % |
| **Total** | **47** | **37** | **168** | 3.6 | **56 (33 %)** | **58 (35 %)** | **54 (32 %)** | | | -0.5 | +709 | -772 | |

- Δ hasard = somme des Δ moyens d'un choix uniforme par menu. Arc 1 donne +30 gratuit, Arc 5 retire -63.
- P(meilleure option au hasard) ≈ 1/n ≈ 28-30 % par menu.

## 2. Structure (37 menus avec effet score)

- Menus à effet nul (10) : Arc 7 x5, Arc 5 valentine/white day x3 (l.1288/1312/1334), Arc 4 nourriture (l.694), Arc 6 l.1909.
- Patterns (seuil +5) : BBMM 5, BBBM 4, BMNN 3, BMMN 3, BMMM 3, BMN 2, BNN 2, BBMMM 2, puis cas uniques.
- Sans mauvaise option (6) : Arc 1 l.356, Arc 2 l.1177, Arc 3 l.1141, Arc 4 l.90, Prologue l.155 et l.273.
- Sans bonne option (4 avec seuil +5) : Arc 2 l.111 (+4.3 max), Arc 2 l.1177, Arc 6 l.470, Prologue l.273.

## 3. Biais positionnel

Position de la meilleure option (menus avec effet score) : pos1 = 13, pos2 = 9, pos3 = 11, pos4 = 3, pos5 = 1.
Soit 33/37 en position 1-3. Biais gonflé par les ex aequo (le script prend la première). À corriger au rework.

## 4. Blagues = neutres

Options « blague » = `lien` seul (+2..+4 -> Δ +1.5..+3.2). Avec le seuil du rapport (+3) certaines passent en « bonne » : Arc 2 l.340, Arc 3 l.282, Arc 4 l.295. Elles sont neutres narrativement.

## 5. Gros leviers (écart max-min)

| Menu | Pattern (seuil +3) | Écart | Pos. meilleure |
|---|---|---|---|
| Arc 2 l.530 | BMMBM | 102 | 1 |
| Arc 5 l.1758 | BMMB | 95 | 1 |
| Arc 4 l.812 | MMBBB | 90 | 4 |
| Arc 5 l.1007 | MMBB | 76 | 3 |
| Arc 4 l.1004 | BMBMB | 75 | 3 |
| Arc 6 l.1646 | BMBMM | 69 | 3 |
| Arc 5 l.526 | MMMB | 69 | 4 |
| Arc 4 l.391 | BBMBM | 67 | 2 |
| Arc 3 l.631 | MBBM | 66 | 3 |
| Arc 3 l.219 | BMMB | 66 | 1 |
| Arc 3 l.384 | BBBM | 60 | 2 |

## 4bis. Ex aequo sur le meilleur Δ

Arc 1 l.537 (+27.9 x2), Arc 3 l.384 (+23.4 x2), Arc 3 l.800 (+17.1/+16.9), Prologue l.273 (+4.4 x2).

## 6. Problèmes

1. Ex aequo : gonflent la proba d'une « bonne » au hasard.
2. Prologue et Arc 1 : peu de pièges (9 % / 22 % de mauvaises) ; Arc 1 +30 vs Arc 5 -63 au hasard.
3. Arc 5 : 3 menus cosmétiques + 12 options neutres.
4. Arc 7 : aucun effet sur le score (normal, verdict calculé en arc 6).
5. Biais positionnel (§3).

## 7. Limites

Δ = effet immédiat moyen sur `arc6_score`, pas l'effet marginal sur la route (seuil 220 non linéaire). Les `n` varient quand des conditions d'options s'appliquent.

## 8. Analyse sans seuil binaire (6 paliers de Δ)

Une blague « désamorcer » (`lien+4`, Δ +3,2) est ni neutre ni vraiment bonne : positive faible. Le même mot « blague » est mauvais quand il sert à masquer (Arc 2 l.325 -10, Arc 2 l.530 -19, Arc 3 l.384 -37). Donc paliers au lieu de B/N/M.

| Arc | T1 forte >=+15 | T2 bonne +5..15 | T3 légère +0,5..5 | T4 nulle ~0 | T5 mauv. légère -0,5..-12 | T6 mauv. forte <-12 | total |
|---|---|---|---|---|---|---|---|
| Prologue | 0 | 2 | 8 | 0 | 1 | 0 | 11 |
| Arc 1 | 3 | 5 | 6 | 0 | 4 | 0 | 18 |
| Arc 2 | 4 | 3 | 6 | 2 | 5 | 6 | 26 |
| Arc 3 | 7 | 2 | 2 | 0 | 3 | 4 | 18 |
| Arc 4 | 6 | 6 | 4 | 2 | 3 | 4 | 25 |
| Arc 5 | 6 | 6 | 0 | 12 | 6 | 11 | 41 |
| Arc 6 | 5 | 2 | 0 | 5 | 4 | 3 | 19 |
| Arc 7 | 0 | 0 | 0 | 10 | 0 | 0 | 10 |
| **Total** | **31** | **26** | **26** | **31** | **26** | **28** | **168** |

Options blague / `lien` seul (30) : tous les `lien+2` valent +1,5 ; `lien+4` +3,2 ; `lien+6` +4,8. Écart avec la meilleure option du menu : de -6 (Arc 2 l.111, Prologue l.273) à -26 (Arc 3 l.219, Arc 1 l.441, Arc 4 l.241).


## 9. Rework appliqué (arcs 1-5)

Outils: 	ests/calibration_sim/design.py (DESIGN bundles + PERM ordre), pply.py --write (repart de HEAD), setd.py, rcstat.py, pos.py. Arc 6, 7, prologue inchangés. SEUIL_JESSY inchangé (220).

| Arc | Σmax avant → après | Σmean | Σvar |
|---|---|---|---|
| 1 | 88 → 76 | +30.3 → +15.6 | 527 → 475 |
| 2 | 93 → 103 | -16.1 → -7.8 | 2122 → 1710 |
| 3 | 108 → 115 | +2.9 → -7.7 | 2331 → 2527 |
| 4 | 128 → 125 | +11.0 → -0.6 | 2380 → 2286 |
| 5 | 149 → 158 | -59.7 → -28.4 | 4514 → 2851 |
| total | 685 → 696 | -5.2 → -2.8 | 13033 → 10991 |

Rampe: max croissant A1→A5, mauvaise forte plafonnée par arc (A1 -15, A2 -26, A3-A5 -36), plus de D+ (-55/-62), égalités du meilleur Δ supprimées (reste prologue l.273, inchangé), meilleure option répartie sur pos 1-5 (7/12/13/5/1 au lieu de 33/37 en pos 1-3). Options réordonnées dans 11 menus (PERM).

Courbe Jessy% (200 parties): p0 1.5% (cible ~1) · p.25 31.5% (33-35) · p.4 69.5% (60-70) · p.5 88% (~87) · p.65 97.5% (~97) · p.8 100%.