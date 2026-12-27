"""What the game says about each of the big ones (boss.py). By itself, because the pictures of the text are made from it too (loop_layout.py)."""
#      which           as you go down, when you are near and it sleeps, when it wakes, and when you have killed it
BIG = {"Verger": ("Word is the Verger is in the Minster tonight",
                  "Something is asleep in front of the altar", "The Verger is awake", "The Verger is dead. What it kept is yours"),
       "Lighterman": ("Word is the Lighterman is under the Docks tonight",
                      "Something is moving under the water", "The Lighterman is awake. Keep back from the edge", "The Lighterman is dead. What it sank is yours"),
       "Turnkey": ("Word is the Turnkey is walking the Gaol tonight",
                   "Something sits by the table at the end of the cells", "The Turnkey is coming", "The Turnkey is dead. His keys are yours")}

#      what you can come across down there (finds.py): every gun, because you can put one down and want it back, and what hangs on your belt
ARMS = {"Rifle": "Martini rifle", "Turret": "turret rifle", "Shotgun": "coach gun", "Volley": "volley gun", "Harpoon": "harpoon gun", "Revolver": "constable's revolver", "Broomhandle": "broomhandle", "Harmonica": "harmonica pistol",
        "Crank": "crank revolver", "Steam": "steam rifle", "Derringer": "derringer", "Musket": "musket", "Sabre": "cavalry sabre", "Sledge": "sledgehammer", "Axe": "fire axe"}
PICK, SWAP = "E   Take the %s", "E   Swap what you have for the %s"
ROUNDS, ENOUGH, SAME = "E   Take the cartridges out of it", "You can't carry any more cartridges for that", "You have one of those already"
FINDS = [w % n for w in (PICK, SWAP) for n in ARMS.values()] + [ROUNDS, ENOUGH, SAME]
