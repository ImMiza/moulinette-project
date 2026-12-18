# Base narrative pour "moulinette".
# Source: game/agents/projet moulinette scenario.pdf + flow scenario.pdf


init -10 python:
    def speaker_callback(tag):
        def callback(event, interact=True, **kwargs):
            if event == "begin" and interact:
                store.current_speaker = tag or ""
        return callback

    def speaker_sprite(tag, path, width=None, height=None, crop_bottom=0):
        if width is not None and height is not None:
            base = im.Scale(path, width, height)
        else:
            base = path

        if crop_bottom:
            cropped_height = height - crop_bottom
            base = im.Crop(base, (0, 0, width, cropped_height))
            # On rescale ensuite pour retrouver la même hauteur (donc la même
            # taille apparente à l'écran que les autres persos, zoom 0.50
            # inclus) : le crop seul rendrait le perso plus petit puisque son
            # canvas serait réduit avant même d'appliquer char_*.
            scale = height / float(cropped_height)
            base = im.Scale(base, int(round(width * scale)), height)

        return ConditionSwitch(
            "current_speaker == '' or current_speaker == '{}'".format(tag), base,
            "True", Transform(base, alpha=0.45)
        )

# Taille fixe centralisée pour Ilona : ses cheveux longs comblent le cou/épaules
# (pas de creux visible comme chez les autres persos), ce qui la fait paraître
# plus "zoomée" à taille égale. On fige un canvas légèrement réduit (au lieu
# d'empiler un zoom par-dessus, ce qui provoquait un flash de taille native
# avant correction) pour un rendu identique et stable sur tous les arcs.
define ILONA_SIZE = (758, 1138)

# Rognage bas centralisé pour Théo : ses jambes occupent proportionnellement
# plus de hauteur que les autres persos (ligne d'entrejambe ~50% de la
# silhouette contre ~55-59% chez Jessy/Allan/Sofiane), ce qui le fait paraître
# "plus de jambes visibles" à taille égale. On rogne le bas du canvas (sans
# redimensionner, donc sans déformer la largeur) pour rapprocher la proportion
# buste/jambes de la moyenne des autres persos.
define THEO_CROP_BOTTOM = 110


# define j = Character("Jessy",who_outlines=[(2, "#8fb7ff", 1, 1)], color="#ffffff", callback=speaker_callback("jessy"))
# define i = Character("Ilona",who_outlines=[(2, "#ffb0d0", 1, 1)], color="#ffffff", callback=speaker_callback("ilona"))
# define t = Character("Théo",who_outlines=[(2, "#c8b6ff", 1, 1)], color="#ffffff", callback=speaker_callback("theo"))
# define a = Character("Allan",who_outlines=[(2, "#ffd08a", 1, 1)], color="#ffffff", callback=speaker_callback("allan"))
# define x = Character("Alexandre",who_outlines=[(2, "#b9f2c8", 1, 1)], color="#ffffff", callback=speaker_callback("alex"))
# define s = Character("Sofiane",who_outlines=[(2, "#d6d6d6", 1, 1)], color="#ffffff", callback=speaker_callback("sofiane"))
# define laplage = Character("Monsieur Laplage",who_outlines=[(2, "#f6e38d", 1, 1)], color="#ffffff", callback=speaker_callback("laplage"))
# define systeme = Character(None,who_outlines=[(2, "#000000", 1, 1)], color="#ffffff", what_italic=True, callback=speaker_callback(""))

define j = Character("Jessy", color="#8fb7ff", callback=speaker_callback("jessy"))
define i = Character("Ilona", color="#ffb0d0", callback=speaker_callback("ilona"))
define t = Character("Théo", color="#c8b6ff", callback=speaker_callback("theo"))
define a = Character("Allan", color="#ffd08a", callback=speaker_callback("allan"))
define x = Character("Alexandre", color="#b9f2c8", callback=speaker_callback("alex"))
define s = Character("Sofiane", color="#d6d6d6", callback=speaker_callback("sofiane"))
define laplage = Character("Monsieur Laplage", color="#f6e38d", callback=speaker_callback("laplage"))
define systeme = Character(None, color="#000000", what_italic=True, callback=speaker_callback(""))

define m_inconnu = Character("???", color="#f6e38d", callback=speaker_callback("laplage"))


image bg minecraft = Solid("#18241d")
image bg prologue house afternoon = im.Scale("images/scenes/backgrounds/minecraft/bg_prologue_house_afternoon.png", 1920, 1080)
image bg prologue house entrance = im.Scale("images/scenes/backgrounds/minecraft/bg_prologue_house_entrance.png", 1920, 1080)
image bg prologue weird interior = im.Scale("images/scenes/backgrounds/minecraft/bg_prologue_weird_interior.png", 1920, 1080)
image bg prologue accident floor = im.Scale("images/scenes/backgrounds/minecraft/bg_prologue_accident_floor.png", 1920, 1080)
image bg prologue greenhouse branch = im.Scale("images/scenes/backgrounds/minecraft/bg_prologue_greenhouse_branch.jpg", 1920, 1080)
image bg prologue pool branch = im.Scale("images/scenes/backgrounds/minecraft/bg_prologue_pool_branch.png", 1920, 1080)
image bg prologue slide branch = im.Scale("images/scenes/backgrounds/minecraft/bg_prologue_slide_branch.png", 1920, 1080)
image bg prologue chicken roof branch = im.Scale("images/scenes/backgrounds/minecraft/bg_prologue_chicken_roof_branch.png", 1920, 1080)
image bg prologue secret room = im.Scale("images/scenes/backgrounds/minecraft/bg_prologue_secret_room.png", 1920, 1080)
image bg prologue roof night = im.Scale("images/scenes/backgrounds/minecraft/bg_prologue_roof_night.png", 1920, 1080)
image bg prologue river laplage = im.Scale("images/scenes/backgrounds/minecraft/bg_prologue_river_laplage.png", 1920, 1080)
image bg school = Solid("#1b2330")
image bg beach = Solid("#24445b")
image bg festival = Solid("#2b1b32")
image bg winter = Solid("#263142")
image bg library = Solid("#20202a")
image bg graduation = Solid("#25242b")
image bg mountain = Solid("#1d2c28")
image bg stream = Solid("#15151f")
image bg ending = Solid("#111217")
image bg shared school corridor = im.Scale("images/scenes/backgrounds/school/bg_shared_school_corridor.jpg", 1920, 1080)
image bg shared train inside = im.Scale("images/scenes/backgrounds/transport/bg_shared_train_inside.jpg", 1920, 1080)


image jessy minecraft = speaker_sprite("jessy", "images/personnages/Jessy/minecraft.png")
image jessy embarrassed = speaker_sprite("jessy", "images/personnages/Jessy/nervous_embarrassment.png")
image jessy neutral = speaker_sprite("jessy", "images/personnages/Jessy/neutral_attentiveness.png")
image jessy listening = speaker_sprite("jessy", "images/personnages/Jessy/regretful_listening.png")
image jessy smile = speaker_sprite("jessy", "images/personnages/Jessy/shy_warm_smile.png")
image jessy determined = speaker_sprite("jessy", "images/personnages/Jessy/vulnerable_determination.png")

image ilona minecraft = speaker_sprite("ilona", "images/personnages/Ilona/minecraft.png", ILONA_SIZE[0], ILONA_SIZE[1])
image ilona embarrassed = speaker_sprite("ilona", "images/personnages/Ilona/awkward_embarrassment.png", ILONA_SIZE[0], ILONA_SIZE[1])
image ilona determined = speaker_sprite("ilona", "images/personnages/Ilona/clear_determination.png", ILONA_SIZE[0], ILONA_SIZE[1])
image ilona frustrated = speaker_sprite("ilona", "images/personnages/Ilona/frustrated_restraint.png", ILONA_SIZE[0], ILONA_SIZE[1])
image ilona neutral = speaker_sprite("ilona", "images/personnages/Ilona/neutral.png", ILONA_SIZE[0], ILONA_SIZE[1])
image ilona smile = speaker_sprite("ilona", "images/personnages/Ilona/playful_warm_smile.png", ILONA_SIZE[0], ILONA_SIZE[1])
image ilona fatigue = speaker_sprite("ilona", "images/personnages/Ilona/quiet_fatigue.png", ILONA_SIZE[0], ILONA_SIZE[1])

image theo disappointed = speaker_sprite("theo", "images/personnages/Theo/cold_disappointment.png", 842, 1264, THEO_CROP_BOTTOM)
image theo annoyed = speaker_sprite("theo", "images/personnages/Theo/controlled_annoyance.png", 842, 1264, THEO_CROP_BOTTOM)
image theo defensive = speaker_sprite("theo", "images/personnages/Theo/defense_frustration.png", 842, 1264, THEO_CROP_BOTTOM)
image theo innocent = speaker_sprite("theo", "images/personnages/Theo/feigned_innocence.png", 842, 1264, THEO_CROP_BOTTOM)
image theo smirk = speaker_sprite("theo", "images/personnages/Theo/knowing_smirk.png", 842, 1264, THEO_CROP_BOTTOM)
image theo neutral = speaker_sprite("theo", "images/personnages/Theo/neutral.png", 842, 1264, THEO_CROP_BOTTOM)
image theo jealousy = speaker_sprite("theo", "images/personnages/Theo/quiet_jalousy.png", 842, 1264, THEO_CROP_BOTTOM)
image theo reassuring = speaker_sprite("theo", "images/personnages/Theo/reassuring_smile.png", 842, 1264, THEO_CROP_BOTTOM)

image allan embarrassed = speaker_sprite("allan", "images/personnages/Allan/awkward_embarrassment.png")
image allan excited = speaker_sprite("allan", "images/personnages/Allan/cheerful_excitement.png")
image allan neutral = speaker_sprite("allan", "images/personnages/Allan/neutral.png")
image allan smirk = speaker_sprite("allan", "images/personnages/Allan/playful_smirk.png")
image allan support = speaker_sprite("allan", "images/personnages/Allan/quiet_support.png")
image allan doubt = speaker_sprite("allan", "images/personnages/Allan/throughtful_doubt.png")
image allan silence = speaker_sprite("allan", "images/personnages/Allan/uncomfortable_silence.png")
image allan surprise = speaker_sprite("allan", "images/personnages/Allan/wide_eye_surprise.png")

image alex awkward = speaker_sprite("alex", "images/personnages/Alexandre/akward_realization.png")
image alex serious = speaker_sprite("alex", "images/personnages/Alexandre/blunt_seriousness.png")
image alex concerned = speaker_sprite("alex", "images/personnages/Alexandre/concerned_look.png")
image alex laugh = speaker_sprite("alex", "images/personnages/Alexandre/genuine_laughter.png")
image alex minecraft = speaker_sprite("alex", "images/personnages/Alexandre/minecraft.png")
image alex neutral = speaker_sprite("alex", "images/personnages/Alexandre/neutral.png")
image alex grin = speaker_sprite("alex", "images/personnages/Alexandre/playful_grin.png")
image alex support = speaker_sprite("alex", "images/personnages/Alexandre/supportive_encouragement.png")
image alex teasing = speaker_sprite("alex", "images/personnages/Alexandre/teasing_skepticism.png")

image sofiane awkward = speaker_sprite("sofiane", "images/personnages/Sofiane/akward_silence.png")
image sofiane smirk = speaker_sprite("sofiane", "images/personnages/Sofiane/cryptic_smirk.png")
image sofiane intense = speaker_sprite("sofiane", "images/personnages/Sofiane/dramatic_intensity.png")
image sofiane maid = speaker_sprite("sofiane", "images/personnages/Sofiane/maid.png")
image sofiane observation = speaker_sprite("sofiane", "images/personnages/Sofiane/quiet_observation.png")
image sofiane smile = speaker_sprite("sofiane", "images/personnages/Sofiane/relieved_smile.png")
image sofiane neutral = speaker_sprite("sofiane", "images/personnages/Sofiane/reserved_neutral.png")
image sofiane shy = speaker_sprite("sofiane", "images/personnages/Sofiane/shy_embarrassment.png")

image laplage neutral = speaker_sprite("laplage", "images/personnages/Laplage/neutral.png")
image laplage thumb_up = speaker_sprite("laplage", "images/personnages/Laplage/thumb_up.png")
image laplage thumb_horizontal = speaker_sprite("laplage", "images/personnages/Laplage/thumb_horizontal.png")
image laplage thumb_down = speaker_sprite("laplage", "images/personnages/Laplage/thumb_down.png")
image laplage minecraft = speaker_sprite("laplage", "images/personnages/Laplage/minecraft.png")

init python:
    renpy.music.register_channel("ambiant1", mixer="sfx", loop=True)

init python:
    def fade_channel(channel, volume, time=2.0):
        renpy.music.set_volume(volume, delay=time, channel=channel)

define audio.ecole = "audio/music/ecole-music.ogg"
define audio.mcnight = "audio/music/Subwoofer-Lullaby.ogg"
define audio.ecoleroof = "audio/music/ecole-roof.ogg"
define audio.ecolenight = "audio/music/ecole-nuit.ogg"
define audio.sadPiano = "audio/music/sad-piano.ogg"
define audio.melanPiano = "audio/music/melancolique-piano.ogg"
define audio.tensePiano = "audio/music/tense-piano.ogg"
define audio.mornPiano = "audio/music/morning-piano.ogg"
define audio.maidcafe = "audio/music/maidCafe.ogg"
define audio.citynight = "audio/music/night-walk.ogg"
define audio.lib = "audio/music/library.ogg"
define audio.cityrain = "audio/music/city-rain.ogg"
define audio.cafe = "audio/music/cafe.ogg"
define audio.realLove = "audio/music/real-love.ogg"
define audio.love = "audio/music/love-piano.ogg"
define audio.springHope = "audio/music/spring-hope.ogg"
define audio.truth = "audio/music/truth-piano.ogg"

define audio.eating = "audio/fx/aaughmp3.mp3"
define audio.trainstop = "audio/fx/train-stop.mp3"
define audio.stonefall = "audio/fx/stones-falling.mp3"
define audio.laplage = "audio/fx/re-zero-return.mp3"
define audio.bell = "audio/fx/bell.mp3"
define audio.photo = "audio/fx/photo-taken.mp3"
define audio.trainPassing = "audio/fx/train-passing.mp3"
define audio.micka = "audio/fx/ApplauseClapping.mp3"
define audio.pianoslam = "audio/fx/piano-slam.mp3"

define audio.foule = "audio/ambience/crowd-noise.mp3"
define audio.rain = "audio/ambience/rain.mp3"
define audio.windBirds = "audio/ambience/breeze-birds.mp3"
define audio.trainInside = "audio/ambience/tram-inside.mp3"

transform char_left:
    xalign 0.18
    yalign 1.0
    zoom 0.50

transform char_midleft:
    xalign 0.34
    yalign 1.0
    zoom 0.50

transform char_center:
    xalign 0.50
    yalign 1.0
    zoom 0.50

transform char_midright:
    xalign 0.66
    yalign 1.0
    zoom 0.50

transform char_right:
    xalign 0.82
    yalign 1.0
    zoom 0.50


default lien_jessy_ilona = 0
default current_speaker = ""
default confiance = 0
default communication = 0
default jalousie = 0
default autonomie_ilona = 0
default lien_ilona_theo = 0
default influence_theo = 0
default pression_stream = 0
default jugement_laplage = 0
default confidences_laplage = 0
default ilonanium_points = 0

default interruptions_ilona = 0
default interruptions_reconnues = 0
default interruptions_reparees = 0
default ilona_peut_finir_ses_phrases = 0

# Compteurs de recidive : incrementes par les choix de tier C (evitement)
# et de tier D (controle). Lus uniquement par la porte de l'arc 6.
default evitements = 0
default controles = 0

# Tracker état maison Minecraft pour cohérence arcs futurs
default maison_minecraft_destructions = []
default maison_minecraft_ajouts = []

default souvenirs = {
    "ilona_libre_sans_abandon": False,
    "jessy_nomme_sa_peur": False,
    "jessy_repare": False,
    "theo_utilise_une_verite": False,
    "ilona_pose_une_limite": False,
    "maison_respectee": False,
    "ilona_veut_streamer_serieusement": False,
}

default endings_seen = []
default persistent.retour_dans_le_passe = False

default maison_minecraft_transformation = ""


init python:
    def migrate_souvenirs():
        """Complete les anciennes sauvegardes sans ecraser leurs souvenirs."""
        keys = (
            "ilona_libre_sans_abandon",
            "jessy_nomme_sa_peur",
            "jessy_repare",
            "theo_utilise_une_verite",
            "ilona_pose_une_limite",
            "maison_respectee",
            "ilona_veut_streamer_serieusement",
        )
        for key in keys:
            store.souvenirs.setdefault(key, False)

    def remember(key):
        store.souvenirs[key] = True

    def record_ending(key):
        if key not in store.endings_seen:
            store.endings_seen.append(key)

    # Hors sauvegarde de partie : survit au "Nouveau jeu".
    def boucle_passe():
        """True si la bad ending a deja ete vue : Laplage est le Theo revenu."""
        return bool(persistent.retour_dans_le_passe)

    def enregistrer_boucle():
        persistent.retour_dans_le_passe = True
        renpy.save_persistent()

    def etat_relation():
        """Etat narratif de la relation : "proche", "fragile" ou "distant".

        Lecture unique partagee par toutes les scenes conditionnelles des
        arcs 5 et 6. Avant, chaque scene avait son propre test (tantot
        ilona_peut_finir_ses_phrases >= 6, tantot lien + confiance), ce qui
        laissait deux scenes voisines se contredire : chocolats ambigus a la
        Saint-Valentin, puis « qu'on me foute la paix » trois jours plus tard.

        Formule d'espace / dette identique a la porte de l'arc 6
        (label arc_6_calcul), sans posture ni recidive : on veut une lecture
        stable en cours de partie, pas le score final.

        proche  : Ilona a de la place ET quelqu'un qui l'ecoute vraiment
        fragile : il y a du lien, mais l'espace n'est pas encore fiable
        distant : la dette a pris le dessus
        """
        s = store
        ecoute = s.ilona_peut_finir_ses_phrases + s.interruptions_reparees
        controle = max(0, s.interruptions_ilona - s.interruptions_reparees)
        espace = (s.autonomie_ilona * 4
                  + s.ilona_peut_finir_ses_phrases * 6
                  + s.interruptions_reparees * 6
                  + s.communication
                  + s.confiance)
        dette = (s.influence_theo * 3
                 + controle * 8
                 + s.pression_stream * 2
                 + s.jalousie * 2
                 + s.confidences_laplage * 4)
        indice = espace - dette
        # Meme verrou dur que la porte de l'arc 6 : couper trois fois sans
        # jamais reparer disqualifie, quel que soit le reste.
        if controle >= 3:
            return "distant"
        # La complicite seule ne suffit pas : il faut de l'ecoute reelle.
        if indice >= SEUIL_ETAT_PROCHE and ecoute >= SEUIL_ETAT_ECOUTE:
            return "proche"
        if indice >= SEUIL_ETAT_FRAGILE:
            return "fragile"
        return "distant"

screen studio_intro():

    # La vidéo prend tout l'écran
    add Movie(
        play="videos/intro.webm",
        loop=False
    )

    # Empêche toute interaction avec le screen
    key "dismiss" action NullAction()
    key "game_menu" action NullAction()
    key "rollback" action NullAction()
    key "rollforward" action NullAction()
    key "skip" action NullAction()
    key "hide_windows" action NullAction()


label splashscreen:

    scene black

    show screen studio_intro
    $ renpy.pause(19.0, hard=True)
    hide screen studio_intro

    # ========================================================
    # AVERTISSEMENT
    # ========================================================

    scene black

    show text "<< Toute ressemblance avec des faits\n\net des personnages existants ou\n\nayant existé serait purement fortuite\n\net ne pourrait être que le fruit d'une\n\npure coïncidence >>":
        xalign 0.5
        yalign 0.5
    $ renpy.pause(5.0, hard=True)

    # Le joueur doit appuyer pour continuer
    pause

    return


label after_load:
    $ migrate_souvenirs()
    return


label start:
    stop music
    scene bg minecraft
    with fade

    systeme "Une année scolaire, une maison Minecraft beaucoup trop grande, et des choix qui ne classent personne en bon ou mauvais."
    systeme "La base actuelle pose les arcs, les variables et les embranchements majeurs. Les scènes pourront ensuite être enrichies dialogue par dialogue."

    jump prologue_minecraft

# Arc IV complet : arcs/arc_4/arc_4_noel.rpy
# Arc V complet : arcs/arc_5/arc_5_examens.rpy


# =============================================================================
# ARC VI - REMISE DES DIPLOMES
# Le contenu complet est dans arcs/arc_6/arc_6_diplomes.rpy
# (labels arc_6_diplomes, arc_6_calcul, arc_6_debug_score)
# =============================================================================

# Seuils du turning point de l'arc 6.
# Calibres empiriquement sur le code reel (38 menus, prologue -> arc 6).
# Reperes de mesure :
#   score max theorique  572   (que du tier S, lien 18)
#   run "premiere option" 246  (lien 46)
#   run "derniere option" -395
#   parties aleatoires    mediane -104, p95 92 (formule d'origine)
# Formule du verdict assouplie + bonus des choix de l'arc 6 (arc6_calcule_verdict,
# appele dans arc_6_calcul) : sim 36 menus, profil "p" = proba de choisir la
# meilleure option sinon aleatoire -> Jessy ~35% a p=.25, ~61% a p=.4, ~87% a p=.5.
define SEUIL_JESSY = 220     # sous ce score -> arc_7_theo

# Seuils de etat_relation() : conditionnent le TON des scenes des arcs 5 et 6,
# pas la route finale. Cales sur les parcours de reference, mesures deux fois
# (arc 5 scene 5 « confidence a Laplage », puis arc 6 scene « Laplage cerisier ») :
#   que du tier S       432 / 514   -> proche
#   complicite seule    121 / 148   -> fragile
#   parcours tiede       80 / 107   -> fragile
#   premiere option     -56 /  -4   -> distant
#   derniere option    -125 / -156  -> distant
#   pire choix partout -688 / -806  -> distant
# L'indice bouge peu entre les deux points de mesure : un meme jeu de seuils
# tient pour les deux arcs, donc aucune scene ne change de ton sans raison.
define SEUIL_ETAT_PROCHE = 200
define SEUIL_ETAT_FRAGILE = 40
define SEUIL_ETAT_ECOUTE = 4   # ilona_peut_finir_ses_phrases + interruptions_reparees


# =============================================================================
# ARC VII - DEUX ARCS DISTINCTS
# La bascule est calculee en fin d'arc 6 (label arc_6_calcul).
#
#   arc_7_jessy = Ilona reste dans un endroit ou elle peut parler.
#   arc_7_theo  = Ilona part vers un endroit ou on lui epargne de parler.
#
# Le contenu des routes est dans arcs/arc_7/arc_7_jessy.rpy et
# arcs/arc_7/arc_7_theo.rpy.
# =============================================================================
