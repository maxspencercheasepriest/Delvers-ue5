"""What the game says about each of the big ones (boss.py). By itself, because the pictures of the text are made from it too (loop_layout.py)."""
import bounty

#      which           as you go down, when you are near and it sleeps, when it wakes, and when you have killed it
BIG = {"Verger": ("%ds for the Verger. It's in the Minster tonight" % bounty.price("Verger"),
                  "Something is asleep in front of the altar", "The Verger is awake", "The Verger is dead. Take its chain and get out"),
       "Lighterman": ("%ds for the Lighterman. It's under the Docks tonight" % bounty.price("Lighterman"),
                      "Something is moving under the water", "The Lighterman is awake. Keep back from the edge", "The Lighterman is dead. Take its hook and get out"),
       "Turnkey": ("%ds for the Turnkey. He's walking the Gaol tonight" % bounty.price("Turnkey"),
                   "Something sits by the table at the end of the cells", "The Turnkey is coming", "The Turnkey is dead. Take his manacles and get out"),
       "Surgeon": ("%ds for the Surgeon. It's in the Infirmary tonight" % bounty.price("Surgeon"),
                   "Something is bent over the operating table", "The Surgeon is awake", "The Surgeon is dead. Take its bonesaw and get out")}
#      the price on them (bounty.py): when they smell it on you, when you put it down, and up top
SMELL, LEFT = "They can smell it on you. Keep moving", "The proof stays here, and so does the money"

#      what you can come across down there (finds.py): every gun, because you can put one down and want it back, and what hangs on your belt
ARMS = {"Rifle": "Martini rifle", "Turret": "turret rifle", "Shotgun": "coach gun", "Volley": "volley gun", "Harpoon": "harpoon gun", "Revolver": "constable's revolver", "Broomhandle": "broomhandle", "Harmonica": "harmonica pistol",
        "Crank": "crank revolver", "Steam": "steam rifle", "Derringer": "derringer", "Musket": "musket", "Flintlock": "flintlock pistol", "Triple": "three-barrelled pistol", "Krag": "Krag-Petersson", "Clockwork": "clockwork shotgun", "Sabre": "cavalry sabre", "Sledge": "sledgehammer", "Axe": "fire axe", "Spear": "spear", "Cane": "sword cane", "Rapier": "rapier", "Machete": "machete", "Katana": "bone katana"}
WITH = {**{k: "the " + n for k, n in ARMS.items()}, "Hurl": "a thrown spear", "Knife": "a knife", "Dynamite": "dynamite", "Parasite": "a parasite", "Trap": "a bear trap"}   # what another player killed you with (mates.py)
PICK, SWAP = "E   Take the %s", "E   Swap what you have for the %s"
HURL, NO_SPEAR, DROWNED, NO_TRAP, NO_FLAT, MANY_OUT, LIFT, FULL_PACK = "G   Throw the spear", "You have no spear to throw", "The river took your spear", "You have no bear traps", "A trap won't lie flat there", "That's as many traps as you can watch", "E   Take up the trap", "Your pack is full. Open it and press a number to leave something"
TRADED = "Bought. What you had is in your stash"
SETS = [HURL, NO_SPEAR, DROWNED, NO_TRAP, NO_FLAT, MANY_OUT, LIFT, TRADED]   # the spear and the bear traps (kitbag.py)
ROUNDS, ENOUGH, SAME = "E   Take the cartridges out of it", "You can't carry any more cartridges for that", "You have one of those already"
BUSY = "Somebody else is going through it"                              # one of the other players has it open (share.py)
PAIR = "You need two pistols for that"                                # holding one in each hand (held.py)
FINDS = [w % n for w in (PICK, SWAP) for n in ARMS.values()] + [ROUNDS, ENOUGH, SAME]
