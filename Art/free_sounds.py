"""Real recordings that are free to share, cut and fitted to the names the game uses. Fetches them, writes Art/Sounds/*.wav and Art/Sounds/CREDITS.md.
  python3 Art/free_sounds.py [name ...]      (needs numpy and ffmpeg; no names does them all)
Four sources: cc0/, red/ and fs/ (freesound.org) are public domain (CC0). esc/ are single clips each marked CC0 by whoever recorded them. oap/ is Oculus Audio Pack 01,
which is CC BY 4.0: free to use and share, but its credit line has to stay with the game. A recording of Flick's in Art/MySounds still wins over any of these."""
import json, os, re, subprocess, sys, tempfile, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import held_sounds as H
from held_sounds import R, low, high, noise, at
OUT, RAW = H.OUT, "https://raw.githubusercontent.com/"
CACHE = os.environ.get("FREE_SOUNDS_CACHE") or os.path.join(tempfile.gettempdir(), "delvers_free_sounds")
LIB, OAP, ESC = RAW + "Robj1925/free-sfx-library/HEAD/sounds/", RAW + "facebookincubator/Meta-open-sound/HEAD/corpora/oculus-audio-pack/", RAW + "karolpiczak/ESC-50/master/"
# recordings from freesound.org, each checked to be CC0 on its own page: where the file is, who made it, what they called it
FS = {"22417": ('22/22417_120830-hq.mp3', 'Lunardrive', 'Single Heartbeat HQ_BeatSmith.wav'),
      "107589": ('107/107589_1855536-hq.mp3', 'Qat', 'unsheath_sword.wav'),
      "278203": ('278/278203_1499685-hq.mp3', 'ThePriest909', 'Bear Trap'),
      "581594": ('581/581594_5487341-hq.mp3', 'SamsterBirdies', 'Sword draw unsheathe'),
      "644245": ('644/644245_13422217-hq.mp3', 'fractionalist', 'Steel Spring Bear Trap'),
      "171336": ('171/171336_2507856-hq.mp3', 'brlproductions', 'Gargle Then Spit.wav'),
      "377786": ('377/377786_4817223-hq.mp3', 'johanwestling', 'gun_.22mm_7.5mm_9mm_close_single_shots_m10.wav'),
      "379977": ('379/379977_5937039-hq.mp3', 'morganpurkis', 'Inserting Magazine.wav'),
      "385811": ('385/385811_5937039-hq.mp3', 'morganpurkis', 'Single Pistol Gunshot 3.wav'),
      "388054": ('388/388054_5937039-hq.mp3', 'morganpurkis', 'Single Gunshot 6.wav'),
      "392226": ('392/392226_5937039-hq.mp3', 'morganpurkis', 'Single Gunshot 6.2 HP.wav'),
      "400093": ('400/400093_7681954-hq.mp3', 'Radio_fragola_gorizia', 'train-braking.wav'),
      "466310": ('466/466310_9395330-hq.mp3', 'Fission9', 'Air Rifle'),
      "468854": ('468/468854_9934055-hq.mp3', 'ChristianAnd', '29_Disparo_Arpon.wav'),
      "473846": ('473/473846_6142149-hq.mp3', 'LilMati', 'Shotgun Shot 03.wav'),
      "52202": ('52/52202_626508-hq.mp3', 'sentryx86', 'Single Barreled Shotgun Loading.wav'),
      "547906": ('547/547906_4920550-hq.mp3', 'abrmy', 'Quick deep breath'),
      "564480": ('564/564480_11870622-hq.mp3', 'lumikon', 'Shotgun Shot sfx'),
      "623817": ('623/623817_12923717-hq.mp3', 'birdOfTheNorth', 'single steam train chuff'),
      "632821": ('632/632821_10403690-hq.mp3', 'Cloud-10', 'Gunshot.wav'),
      "660299": ('660/660299_13432509-hq.mp3', 'hyperix6', 'Shotgun Fire'),
      "660975": ('660/660975_14428325-hq.mp3', 'mchrpt', 'load_gun_slow.ogg'),
      "674568": ('674/674568_7157894-hq.mp3', 'serøutōnin--deprivəd', '9mm Handgun Being Dry Fired'),
      "675769": ('675/675769_2524442-hq.mp3', 'craigsmith', 'S22-09 Fuse burning.wav'),
      "683175": ('683/683175_3692246-hq.mp3', 'Shark_Anthony', '357 Magnum Revolver Gunshot with Tail'),
      "795313": ('795/795313_2825355-hq.mp3', 'Guy_Personface', 'Revolver Cylinder Spin - Remington 1875'),
      "802673": ('802/802673_4835746-hq.mp3', 'Walking.With.Microphones', 'Mauser 98k - bolt-action mechanism sound'),
      "854370": ('854/854370_5233408-hq.mp3', 'Hockinfinger', 'Train Whistle 3-chime e-flat minor'),
      "854460": ('854/854460_7157894-hq.mp3', 'serøutōnin--deprivəd', 'A Glock handgun having its magazine removed and re-inserted ')}
ESC_BY = {"4-173865-A-9": ("ANML_M_Ext_Crows_Flock_Angry2", "173865"), "1-87565-A-29": ("gulps", "87565")}
W, A, S2, B, M, RPG, C1, C2 = ("cc0/" + d for d in ("40-cc0-water-splash-slime-sfx/", "100-CC0-SFX/", "100-cc0-sfx-2/sfx100v2_", "75-cc0-breaking-falling-hit-sfx/bfh1_", "25-CC0-mud-sfx/mud_", "80-CC0-RPG-SFX/", "80-CC0-creature-SFX/", "80-CC0-creature-sfx-2/"))
K, WM, BEAST = "cc0/kenney_rpgaudio/Audio/", "cc0/100-CC0-wood-metal-SFX/", "cc0/beast_or_animal/"


def L(src, a=0., b=None, rate=1., g=1., t=0., lo=None, hi=None, hall=0.):
    """One layer: from a to b seconds of a recording, slowed or quickened by rate, at t seconds in. lo: nothing above this pitch. hi: nothing below it."""
    return dict(src=src, a=a, b=b, rate=rate, g=g, t=t, lo=lo, hi=hi, hall=hall)


SPEC = {}                                                              # name: (loudest, seconds or None, loops, layers)
def put(name, peak, *layers, sec=None, loop=0.): SPEC[name] = (peak, sec, loop, layers)

# ---- feet
for k in range(4):
    n = k + 1
    put("Step_Wood_%d" % k, .45, L("oap/footsteps_shoe_wood_walk_0%d" % n), L(S2 + "footstep_wood_0%d.ogg" % n, g=.35, hi=150))
    put("Step_Metal_%d" % k, .42, L("oap/footsteps_shoe_metal_walk_0%d" % n), L("oap/footsteps_shoe_metal_run_0%d" % n, g=.4, hi=250))
    put("Step_Earth_%d" % k, .40, L("oap/footsteps_shoe_dirt_walk_0%d" % n))
    put("Step_Tile_%d" % k, .38, L("oap/footsteps_shoe_concrete_walk_0%d" % (1, 2, 4, 5)[k], b=.24, rate=1.12), L("cc0/kenney_impactsounds/Audio/footstep_concrete_00%d.ogg" % k, g=.4, hi=300))
    put("Step_Cloth_%d" % k, .26, L("cc0/kenney_impactsounds/Audio/footstep_carpet_00%d.ogg" % (0, 1, 3, 0)[k], rate=(1., 1., 1., .9)[k]), L(K + "cloth%d.ogg" % n, b=.3, g=.12))
    put("Step_Flesh_%d" % k, .42, L(M + ("13", "08", "12", "15")[k] + ".ogg", rate=.92), L("oap/footsteps_shoe_dirt_walk_0%d" % n, g=.5, lo=300))
    put("Wade_%d" % k, .50, L(W + "splash_%s.ogg" % ("02", "15", "13", "14")[k], rate=.88), L(W + "splash_%s.ogg" % ("12", "03", "12", "03")[k], g=.3, rate=.9, t=.12))
for k in range(3): put("Pad_%d" % k, .50, L(S2 + "footstep_wet_0%d.ogg" % (k + 1), rate=.85, lo=5000), L("oap/footsteps_shoe_dirt_walk_0%d" % (k + 1), g=.5, lo=260))
put("Wade_In", .60, L(W + "splash_05.ogg"), L(W + "splash_04.ogg", g=.7))
put("Splash", .70, L(W + "splash_07.ogg", rate=.9), L(W + "splash_04.ogg", g=.9), L(A + "splash_01.ogg", g=.5, rate=.8), sec=1.6)

# ---- what bullets hit, and things that break
put("Hit_Stone", .70, L(B + "rock_hit_01.ogg"), L(S2 + "stones_02.ogg", g=.45, t=.02), L("oap/impact_punch_harder_02", g=.4, b=.3)); put("Hit_Stone_b", .70, L(B + "rock_hit_01.ogg", rate=.9), L(RPG + "stones_04.ogg", g=.5, t=.02), L("oap/impact_punch_harder_03", g=.4, b=.3))
put("Hit_Wood", .70, L(B + "wood_hit_01.ogg"), L(WM + "wood_cracking_01.ogg", g=.4)); put("Hit_Wood_b", .70, L(B + "wood_hit_02.ogg"), L(WM + "wood_cracking_02.ogg", g=.4))
put("Hit_Metal", .70, L("oap/impact_metal_hit_surface_03", b=1.)); put("Hit_Metal_b", .70, L("oap/impact_metal_hit_surface_05", b=1.))
put("Hit_Glass", .60, L("oap/action_small_window_pane_break", b=1.4)); put("Hit_Glass_b", .60, L(B + "glass_breaking_02.ogg"), L(B + "glass_falling_02.ogg", g=.4, t=.1))
put("Hit_Soft", .60, L("oap/impact_punch_regular_01", b=.45), L(M + "06.ogg", g=.4)); put("Hit_Soft_b", .60, L("oap/impact_punch_regular_04", b=.45), L(M + "10.ogg", g=.4))
put("Hit_Water", .60, L(W + "splash_03.ogg", rate=1.1)); put("Glance", .50, L("cc0/warfork-cc0/sounds/weapons/ric2.ogg", rate=.9))
put("Glass_0", .55, L(B + "glass_falling_01.ogg")); put("Glass_1", .55, L(B + "glass_falling_03.ogg"))
put("Creak_0", .50, L("oap/creepy_creaks_01", .1, 1.2)); put("Creak_1", .50, L("oap/creepy_creaks_02", .02, 1.2))
put("Blast", .95, L("cc0/warfork-cc0/sounds/weapons/gren_strong_explosion1.ogg", rate=.55), L("cc0/25-CC0-bang-sfx/cannon_02.ogg", rate=.6, g=.8, hall=.5), L("oap/creepy_impacts_reverb_02", g=.5), L(RPG + "stones_03.ogg", g=.18, t=.7, rate=.8), sec=4.4)

# ---- you and what you carry
put("Search_0", .40, L("oap/interaction_knapsack_leather_open", .12, 1.1)); put("Search_1", .40, L("oap/interaction_knapsack_leather_close"), L("oap/body_movement_withGear_02", g=.5, t=.2))
put("Take", .40, L(K + "handleSmallLeather.ogg"), L(K + "cloth3.ogg", g=.4)); put("Coins", .40, L(RPG + "item_coins_02.ogg"), L(K + "handleCoins.ogg", g=.5, t=.1))
put("Bandage", .35, L(K + "cloth1.ogg", t=.05), L(K + "cloth2.ogg", t=.5), L(K + "cloth4.ogg", t=.95), L(K + "cloth3.ogg", t=1.4), L("oap/action_tear_paper", b=.6, g=.4, t=1.8, lo=5000), sec=2.5)
put("Drink", .28, L("esc/1-87565-A-29", 1.12, 1.75, hi=60), L("esc/1-87565-A-29", 2.62, 3.25, hi=60, t=.62)); put("Pant", .40, L("oap/voice_male_breathing_01", 0., 2.15, rate=1.35))
put("Stab", .50, L(K + "knifeSlice.ogg", .05, .45), L("oap/impact_punch_regular_03", b=.3, g=.6, t=.08), L(M + "06.ogg", g=.5, t=.1)); put("Unlock", .55, L("oap/door_unlock_key_02", .15, 1.6))

put("Trap_Set", .50, L("fs/795313", .80, 1.50, g=.6), L("fs/644245", 3.95, 4.9, rate=.9, g=.7, t=.55), sec=1.5); put("Trap_Snap", .90, L("fs/278203"), L("fs/644245", .82, 1.7, g=.8, t=.01), sec=1.1)
put("Hurl", .45, L("oap/interaction_whoosh_medium_01", rate=1.1)); put("Draw", .34, L("fs/581594", .32, 1.35), L("fs/107589", g=.4), sec=1.1)

# ---- the Hollowed (a man's groans and a creature's, slowed) and the Verger
put("Hollow_Breath", .50, L("oap/voice_male_breathing_01", 0., 2.2, rate=.72, lo=3500), L(BEAST + "Growl.wav", g=.35, b=2.6), sec=3.)
put("Hollow_Call", .80, L("oap/creepy_groan_male_01", .5, 3.6, rate=.88, hall=.5), sec=3.8)
put("Hollow_Hurt", .80, L("oap/voice_troll_hurt_02", rate=.72, hall=.2), L(C2 + "monster_12.ogg", g=.5))
put("Hollow_Die", .45, L("fs/171336", .30, 1.30, rate=.74, lo=1900), L("fs/171336", 2.0, 2.75, rate=.68, lo=1500, g=.55, t=1.24), L("fs/171336", 3.6, 4.05, rate=.62, lo=1100, g=.28, t=2.24), L("oap/creepy_blood_squish_slimy_01", b=.5, g=.15, t=.05), sec=2.95)   # a throat full of it, three times, each weaker

# ---- a Delver, hit and dying. The death is what the Hollowed's used to be; the _Far ones are for the next district (Content/Python/carry.py)
for k, (v, p) in enumerate((("voice_male_01_hurt_01", "1"), ("voice_male_02_hurt_01", "2"), ("voice_male_01_hurt_03", "3"))): put("Delver_Hurt" + ("", "_b", "_c")[k], .75, L("oap/" + v), L("oap/impact_punch_regular_0" + p, b=.35, g=.45))
DIES = L("oap/voice_troll_deathscream_01", rate=.72, hall=.35), L("oap/creepy_bones_breaking_01", g=.25, t=1.6)
put("Delver_Die", .80, *DIES, sec=3.4); put("Delver_Die_Far", .80, L("oap/voice_troll_deathscream_01", rate=.72, lo=1100, hall=.9), sec=4.2)
put("Shot_Far", .80, L("fs/683175", .05, lo=650, hall=.8), L("fs/632821", g=.4, lo=400), sec=3.); put("Blast_Far", .85, L("cc0/25-CC0-bang-sfx/cannon_02.ogg", rate=.5, lo=350, hall=.9), sec=4.4)
put("Hollow_Strike", .90, L("oap/interaction_whoosh_medium_03", g=.5), L("oap/impact_punch_harder_01", b=.6, t=.1), L("oap/creepy_blood_squish_slimy_01", b=.4, g=.3, t=.13)); put("Hollow_Wind", .75, L("oap/creepy_creature_02", .1, .7, rate=1.1))
put("Hollow_Roar", .95, L(C2 + "roar_05.ogg", rate=.42, hall=.6), L(BEAST + "Voice 3.wav", g=.7, rate=.85), L("oap/creepy_creature_reverb_02", g=.6, rate=.7), sec=4.6)
put("Hollow_Crash", .90, L("oap/creepy_impacts_reverb_01"), L("oap/action_large_wood_drop", g=.6), sec=3.4)

# ---- the Turnkey, of the Gaol: huge, slow, plated in iron
put("Turnkey_Breath", .60, L("oap/voice_male_breathing_01", 2.2, 4.6, rate=.52, lo=1800), L(BEAST + "Growl 1.wav", g=.5, rate=.7), sec=4.)
put("Turnkey_Roar", .95, L("oap/voice_giant_deaths_03", rate=.85), L("oap/voice_giant_effort_01", g=.6, t=.05), L("oap/creepy_creature_reverb_02", g=.4, rate=.6), sec=4.4)
put("Turnkey_Hurt", .85, L("oap/voice_giant_hurts_01", b=1.6), L("oap/impact_metal_hit_surface_01", b=.8, g=.4)); put("Turnkey_Die", .90, L("oap/voice_giant_deathscream_01", rate=.92), L("oap/creepy_chains_02", g=.35, t=2.2), L("oap/creepy_impacts_reverb_02", g=.8, t=2.9), sec=6.4)
put("Turnkey_Strike", .95, L("oap/interaction_whoosh_medium_02", g=.6, rate=.7), L("oap/impact_punch_hardest_01", t=.12), L("oap/impact_metal_hit_surface_03", b=1., g=.5, t=.12)); put("Turnkey_Wind", .75, L("oap/voice_giant_effort_01", 0., 1.2, rate=1.05), L("oap/creepy_chains_01", .1, .9, g=.25))
put("Turnkey_Crash", .95, L("oap/creepy_impacts_reverb_03"), L(WM + "metal_slam_01.ogg", g=.7, rate=.7), L(RPG + "stones_03.ogg", g=.35, t=.12, rate=.85), sec=3.6); put("Turnkey_Keys", .40, L(WM + "keys_03.ogg", rate=.9), L(WM + "keys_01.ogg", g=.5, t=.12))

# ---- the Lighterman, drowned in the dock basin
BUB = "oap/ambient_water_bubbles_lp"
put("Lighterman_Breath", .55, L("oap/voice_male_breathing_01", 4.6, 6.8, rate=.6, lo=2200), L(BUB, 3., 6., g=.5, rate=.8), L(C1 + "burble_01.ogg", g=.5, rate=.6, t=1.), sec=3.6)
put("Lighterman_Roar", .95, L("oap/voice_ogre_deathscream_01", rate=.58, hall=.5), L(C1 + "burble_02.ogg", g=.7, rate=.5), L(BUB, 8., 11., g=.45), L("oap/creepy_creature_03", g=.5, rate=.7), sec=4.2)
put("Lighterman_Hurt", .85, L("oap/voice_ogre_hurt_01", rate=.7), L(M + "04.ogg", g=.5), L(C1 + "burble_01.ogg", b=.6, g=.4)); put("Lighterman_Die", .85, L("oap/voice_ogre_death_01", rate=.62, hall=.3), L(BUB, 12., 16., g=.7, t=1.2), L("oap/creepy_blood_squish_slimy_04", b=2., g=.35, t=.6), sec=5.)
put("Lighterman_Strike", .95, L("oap/interaction_whoosh_medium_01", g=.5, rate=.8), L("oap/impact_punch_harder_04", b=.8, t=.1), L("oap/creepy_blood_squish_slimy_02", .15, 1., g=.6, t=.1), L(W + "splash_02.ogg", g=.4, t=.1)); put("Lighterman_Wind", .75, L(C1 + "burble_02.ogg", rate=.8), L("oap/creepy_creature_02", .1, 1., g=.7, rate=.85), sec=1.1)
put("Lighterman_Surface", .95, L(W + "splash_04.ogg", rate=.55), L(W + "splash_07.ogg", rate=.65, g=.9), L(W + "splash_11.ogg", rate=.7, g=.6, t=.35), L("oap/ambient_water_waterfall_lp", 2., 4., g=.35, t=.1), sec=2.6); put("Lighterman_Swim", .45, L("oap/ambient_water_lapping_01_lp", 3., 5., rate=.8, lo=700), L("oap/ambient_water_underwater_lp", 5., 7., g=.5, lo=200), L(BUB, 1., 3., g=.3, lo=900), sec=1.9)

# ---- the Surgeon, of the Infirmary: wet, fat and short of breath, with a blade that scrapes along the floor
put("Surgeon_Breath", .55, L("oap/voice_male_breathing_01", .3, 3.0, rate=.62, lo=2400), L("oap/creepy_blood_squish_slimy_01", g=.25, rate=.6, t=1.4), L(C1 + "burble_01.ogg", g=.3, rate=.75, t=.4), sec=3.8)
put("Surgeon_Roar", .95, L("oap/voice_ogre_deathscream_01", rate=.74, hall=.4), L("oap/voice_giant_effort_01", g=.6, rate=.8, t=.05), L("oap/creepy_creature_reverb_02", g=.4, rate=.8), L(C1 + "burble_02.ogg", g=.4, rate=.7), sec=4.2)
put("Surgeon_Hurt", .85, L("oap/voice_ogre_hurt_01", rate=.84), L("oap/creepy_blood_squish_slimy_04", b=.9, g=.6)); put("Surgeon_Die", .90, L("oap/voice_ogre_death_01", rate=.78, hall=.3), L("oap/creepy_blood_squish_slimy_02", g=.6, t=1.5), L("oap/creepy_impacts_reverb_02", g=.6, t=2.1), sec=5.4)
put("Surgeon_Strike", .95, L("oap/interaction_whoosh_medium_02", g=.7, rate=.85), L(K + "knifeSlice.ogg", .05, .45, g=.8, rate=.7, t=.05), L("oap/impact_punch_harder_01", b=.8, t=.12), L("oap/creepy_blood_squish_slimy_01", b=.5, g=.5, t=.14)); put("Surgeon_Wind", .75, L("oap/voice_giant_effort_01", 0., 1.2, rate=1.25), L(K + "knifeSlice2.ogg", g=.5, rate=.5, t=.1))
put("Surgeon_Crash", .90, L("oap/interaction_whoosh_medium_01", rate=.7), L("oap/impact_metal_hit_surface_01", b=1.2, g=.6, t=.16, rate=.9), L("oap/creepy_impacts_reverb_01", g=.6, t=.16), sec=3.)
put("Surgeon_Swell", .80, L("oap/creepy_creature_02", .1, 1., rate=.7), L(C1 + "burble_02.ogg", g=.7, rate=.9), L("oap/creepy_blood_squish_slimy_04", g=.5, rate=.7), sec=1.2); put("Surgeon_Burst", .95, L("oap/creepy_blood_squish_slimy_02", g=.9, rate=.75), L(W + "splash_07.ogg", rate=.6, g=.8), L("oap/impact_punch_hardest_01", b=1., g=.9), L("oap/creepy_blood_squish_slimy_01", g=.7, rate=.6, t=.1), sec=2.2)

# ---- guns (Flick's own Martini, flintlock and volley gun are in Art/MySounds and are left alone)
put("Shot_Crack", .85, L("fs/377786", .24, 2.1), L("fs/385811", g=.45, lo=1200, t=.04), sec=1.8); put("Shot_Crack_b", .85, L("fs/377786", 3.50, 5.4), L("fs/385811", g=.45, lo=1200, t=.04), sec=1.8); put("Shot_Crack_c", .85, L("fs/377786", 6.88, 8.8), L("fs/385811", g=.45, lo=1200, t=.04), sec=1.8)
put("Shot_Heavy", .92, L("fs/683175", .05), L("fs/632821", g=.4)); put("Shot_Heavy_b", .92, L("fs/385811"), L("fs/632821", g=.4, rate=.95))
put("Shot_Shotgun", .95, L("fs/660299", 0., 2.8), L("fs/564480", b=.9, g=.5, lo=900)); put("Shot_Shotgun_b", .95, L("fs/660299", 0., 2.8, rate=.94), L("fs/473846", b=1.2, g=.5, lo=1200))
put("Shot_Rifle2", .93, L("fs/392226", 0., 2.8), L("fs/632821", g=.35)); put("Shot_Rifle2_b", .93, L("fs/388054"), L("fs/632821", g=.35))
put("Shot_Harpoon", .70, L("fs/468854", .08), L("fs/466310", b=.6, g=.5), L(S2 + "air_02.ogg", g=.35, t=.05), sec=1.)
put("Mag_Out", .42, L("fs/854460", 3.46, 3.80)); put("Mag_In", .50, L("fs/379977", b=.42)); put("Bolt", .55, L("fs/802673", 1.02, 1.55)); put("Shells", .30, L("fs/660975", .60, .95)); put("Round_In", .35, L("fs/660975", 3.60, 3.90))
put("Break", .50, L("fs/52202", .33, .75)); put("Crank", .40, L("fs/795313", .80, 1.50)); put("Ratchet", .30, L("fs/795313", 2.74, 3.05)); put("Clunk", .55, L("oap/indoor_lever_pull_05", b=.45)); put("Dry", .30, L("fs/674568")); put("Case_Small", .16, L("oap/action_shell_casing_on_concrete_01", b=.9))
put("Hiss", .22, L(S2 + "air_02.ogg")); put("Hiss_Small", .16, L(S2 + "air_03.ogg")); put("Fuse", .30, L("fs/675769", 1., 2.5)); put("Heart", .80, L("fs/22417", b=.8), L("fs/22417", b=.8, rate=1.9, g=.35)); put("Gasp", .45, L("fs/547906", 1.35, 2.3))
put("Train_Whistle", .80, L("fs/854370", .98, 5.6, hall=.35), sec=5.4); put("Train_Chuff_0", .75, L("fs/623817")); put("Train_Chuff_1", .75, L("fs/623817", rate=.92)); put("Train_Brakes", .65, L("fs/400093", 9.0, 15.4), sec=6.3)

# ---- the lift and the train
put("Chain", .55, L("oap/creepy_chains_02", .15, 2.6)); put("Winch", .60, L("oap/creepy_chains_01", .1, 4.3, g=.7), L("oap/indoor_machine_generic_01_lp", 5., 9.2), sec=4.2); put("Bell", .60, L(A + "bell_01.ogg", rate=.8, t=0.), L(A + "bell_01.ogg", rate=.8, t=.45), sec=2.2)
put("Train_Lever", .70, L("oap/indoor_lever_pull_01", rate=.85), L("oap/interaction_hatch_close", g=.7, t=.9)); put("Train_Steam", .50, L(S2 + "air_01.ogg", rate=.8), sec=3.); put("Train_Rumble", .70, L("oap/ambient_train_passby_01", 12., 15., lo=420), sec=3.); put("Crows", .75, L("esc/4-173865-A-9", 0., 3.4))

# ---- places. The third number is how long the end runs into the beginning, so that it goes round without a join
put("River", .85, L("oap/ambient_water_river_01_lp", 0., 22.), loop=2.); put("Cave_Air", .50, L("red/eerie_wind.ogg", 0., 34., g=.7), L("oap/creepy_drone_01", 0., 34., g=.4, lo=500), loop=4.)
put("Square_Air", .40, L("oap/ambient_restaurant_lp", 0., 32., lo=2200), L("oap/ambient_light_wind_through_trees_with_birds_01_lp", 0., 32., g=.3, hi=120), loop=3.); put("Menu_Music", .60, L("oap/creepy_pipe_organ_01", t=3.), L("oap/creepy_drone_01", 0., 40., g=.3, lo=900), L("oap/creepy_strings_01", g=.35, t=28., hall=.5), loop=4.)
for k in range(3): put("Drip_%d" % k, .40, L("cc0b/jinglescript-sfx/water-drop.wav", rate=(1., .82, 1.2)[k], hall=.7), sec=2.2)
put("Horse", .45, L("oap/ambient_horse_neigh_01", hall=.3)); put("Far_Groan", .45, L("oap/creepy_groan_female_01", .5, 3.9, rate=.7, lo=900, hall=.9), sec=6.5)


MANIFEST = {}
def fetch(url, name):
    os.makedirs(CACHE, exist_ok=True); f = os.path.join(CACHE, re.sub(r"[^\w.\-]", "_", name))
    if not os.path.exists(f):
        d = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
        with open(f + ".part", "wb") as o: o.write(d)
        os.replace(f + ".part", f)
    return f

def source(src):
    """The recording itself, from 0 to 1 and one channel."""
    kind, rest = src.split("/", 1)
    if kind == "oap":
        if not MANIFEST: MANIFEST.update({os.path.basename(s["original_name"])[:-4].strip(): s["file"] for s in json.load(open(fetch(OAP + "manifest.json", "oap_manifest.json")))["samples"]})
        f = MANIFEST[rest][:-4] + ".ogg"; url = OAP + "ogg/" + f
    elif kind == "fs": url = "https://cdn.freesound.org/previews/" + FS[rest][0]
    elif kind == "esc": url = ESC + "audio/" + rest + ".wav"
    else: url = LIB + {"cc0": "lavender-cc0-sounds/", "cc0b": "", "red": "redeclipse-ambience/"}[kind] + rest
    head, tail = url.split("//", 1); f = fetch(head + "//" + urllib.parse.quote(tail), src)
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(R), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "<f4").astype(float)
    return x / (np.abs(x).max() or 1.)

def layer(q):
    x = source(q["src"]); x = x[int(q["a"] * R):int(q["b"] * R) if q["b"] else None].copy()
    n = min(len(x) // 2, int(.004 * R) if q["a"] else 0); x[:n] *= np.linspace(0, 1, n) if n else 1.
    if q["b"]: n = min(len(x) // 3, int(.12 * R)); x[-n:] *= np.linspace(1, 0, n)
    if q["rate"] != 1.: x = np.interp(np.arange(0, len(x) - 1, q["rate"]), np.arange(len(x)), x)
    if q["lo"]: x = low(x, q["lo"])
    if q["hi"]: x = high(x, q["hi"])
    if q["hall"]:                                                      # a big stone room
        n = len(x) + int(1.8 * R); w = low(np.random.default_rng(3).normal(0, 1, int(1.8 * R)) * np.exp(-np.arange(int(1.8 * R)) / R * 3.), 2600); k = 2 ** int(np.ceil(np.log2(n + len(w)))); y = np.fft.irfft(np.fft.rfft(x, k) * np.fft.rfft(w, k), k)[:n]
        x = np.pad(x / (np.abs(x).max() or 1.), (0, n - len(x))) + y / (np.abs(y).max() or 1.) * q["hall"]
    return x / (np.abs(x).max() or 1.) * q["g"]

def make(name):
    peak, sec, loop, layers = SPEC[name]; got = [(layer(q), int(q["t"] * R)) for q in layers]
    n = max(len(x) + t for x, t in got); x = np.zeros(n)
    for y, t in got: x[t:t + len(y)] += y
    x = high(x, 28.)
    if sec: x = x[:int(sec * R)]; f = min(len(x) // 3, int(.25 * R)); x[-f:] *= np.linspace(1, 0, f)
    if loop: k = int(loop * R); f = np.sqrt(np.linspace(0, 1, k)); y = x[:-k].copy(); y[:k] = x[:k] * f + x[-k:] * f[::-1]; x = y
    else: x[-200:] *= np.linspace(1, 0, 200)
    x = x / np.abs(x).max(); body = lambda y: max(np.sqrt((y[i:i + 2205] ** 2).mean()) for i in range(0, max(1, len(y) - 2205), 1102)); k = 1.
    while not loop and k < 6. and body(np.tanh(x * k) / np.tanh(k)) < .30: k *= 1.15      # a click with nothing behind it sounds quiet however high it peaks, so the peaks are squeezed until there is some body to it
    x = (np.tanh(x * k) / np.tanh(k) if k > 1. else x) * peak
    import wave; w = wave.open(os.path.join(OUT, name + ".wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
    return name, len(x) / R

def credits():
    """Who made what, for every sound here."""
    used = lambda k: sorted({q["src"].split("/", 1)[1] for s in SPEC.values() for q in s[3] if q["src"].split("/")[0] in k})
    t = ["# Where the recordings in this folder came from", "", "Made by Art/free_sounds.py, which has the recipe for each. Anything not listed here was made by this project.", "", "## Needs this credit wherever the game is shared", "",
         '> "Oculus Audio Pack 01" by Oculus VR, LLC (https://developers.meta.com/vr/downloads/package/oculus-audio-pack-1/), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Clips cut, mixed and changed in pitch.', "", "## Public domain (CC0), no credit needed", "",
         "- From lavenderdotpet/CC0-Public-Domain-Sounds, by way of Robj1925/free-sfx-library: " + ", ".join(sorted({f.split("/")[0] for f in used(("cc0",))})), "- From the Red Eclipse ambience set and JingleScript, by way of the same library: " + ", ".join(used(("red", "cc0b"))),
         "- Single clips marked CC0 on Freesound, by way of ESC-50: " + ", ".join("%s (freesound.org/s/%s)" % ESC_BY[f] for f in used(("esc",))), "- From freesound.org: " + ", ".join("%s by %s (freesound.org/s/%s)" % (FS[f][2], FS[f][1], f) for f in used(("fs",))), "", "## Sound by sound", ""]
    t += ["- %s: %s" % (n, ", ".join(sorted({q["src"] for q in s[3]}))) for n, s in sorted(SPEC.items())]
    with open(os.path.join(OUT, "CREDITS.md"), "w") as f: f.write("\n".join(t) + "\n")

if __name__ == "__main__":
    names = sys.argv[1:] or list(SPEC); srcs = sorted({q["src"] for n in names for q in SPEC[n][3]}); source(next((s for s in srcs if s.startswith("oap/")), srcs[0])); bad = []
    def one(s):
        try: source(s)
        except Exception as e: bad.append((s, repr(e)[:90]))
    with ThreadPoolExecutor(8) as p: list(p.map(one, srcs))
    if bad: sys.exit("could not get: %s" % bad)
    with ThreadPoolExecutor(4) as p: print(" ".join("%s %.1fs" % q for q in p.map(make, names)))
    credits()
