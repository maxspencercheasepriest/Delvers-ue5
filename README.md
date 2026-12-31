# Delvers
Extraction shooter in a sealed Victorian city under the ground, in Unreal Engine 5.5 or later.

## This is the version that can become an .exe
It is the whole game from the `gameplay` branch, with a C++ part that lets it run without the editor. It is still for one player: teams, hosting and joining come next.

1. Install Visual Studio 2026 with the game development and desktop C++ parts.
2. With Unreal closed, double-click `Build Delvers.bat` and wait for "IT WORKED". Do this again after every update.
3. Open `Delvers.uproject` and wait for "Delvers is ready". That builds the map, which the .exe needs too. You can press Play here as usual. Then close Unreal. Do this after every update too: if you forget, the two files below open Unreal for you and carry on once you have closed it.
4. Double-click `Play without the editor.bat`. This runs the game as the .exe would, without the long wait of making one. If anything is wrong, the reason is in `Saved/LanternRow-error.txt`.
5. Double-click `Make the exe.bat`. The game ends up in `Exe/Windows`. Copy that whole folder to play on another PC, which needs no Unreal.

How it works: the game is the Python in `Content/Python`, the same as in the editor. Outside the editor there is no Unreal Python, so the game brings its own (`ThirdParty/Python`, from python.org's package, licence beside it), `Content/Game/unreal.py` stands in for Unreal's module, and `Source/Delvers/DelversBridge.cpp` carries out what it asks for. A function that the game starts to use must be added to the tables in `Content/Game/unreal.py`: `DELVERS_BRIDGE=1 python3 Scripts/test_play.py` plays whole trips through it and names any that are missing. `Scripts/test_cpp.py` tries the C++ part that runs Python.

The first C++ player, with teams, is in `Source/Delvers` too, waiting for multiplayer. Players in a team and teams in a match are set in `Config/DefaultGame.ini`.

## Walk Lantern Row
You only need Unreal. No Visual Studio, nothing to compile.
1. Open `Delvers.uproject`. If Unreal asks which version to use, or to convert the project, choose your version.
2. The street builds itself the first time, which takes a while. Wait for "Delvers is ready".
3. Press Play. The menu opens in the square: choose a Delver, then Deploy goes straight underground. Or press M to close it, go down the stair in the middle of the square and stand in the lift. Then: mouse to look, WASD to walk, Shift to run, Ctrl or C to crouch, Space to jump, Esc for the menu: settings, graphics, leaving the trip or the game. (In Unreal's editor Shift+F10 stops Play. If Esc still stops it, use P for the menu.) The river by the Minster is deep: WASD swims, Ctrl or C dives, and it will drown you if you stay in. Left mouse fires, right mouse aims, R loads, 1 and 2 pick between the guns you brought, Q swaps back to the last one, X looks the gun over, F is your lantern, T shows what each shot did.

### A trip down
- Deploy puts you at one of fourteen places round the city, never the same one twice running, and the Hollowed start somewhere different every trip. The lift in the square always comes out in The Works.
- Something hunts you by sound and sight. Creep, keep out of the light, or shoot it. Running, searching and shooting are all heard.
- E puts out a lamp in front of you, or lights it again. Shoot one and it stays out. The eye above your health shows how easily you can be seen: shut means hidden. You can hear the Hollowed walking, dull if there is a wall or a floor between you.
- Hold E to search homes, crates and the dead. What is inside opens beside your own pack: drag a thing across, click it, or press its number. Drag it off the edge of the panel to drop it on the ground. E takes all that fits and Tab closes. Nothing stops while you choose.
- Press Tab to see your pack, the guns and tools you brought and what is on the ground where you stand, and press it again to close. Drag a thing off the edge, or press its number, to leave it behind. H uses a bandage.
- One of three big ones is down there on any trip, and a line as you arrive says which. There is a price on it, on the poster in the menu: 300 to 400 shillings if you kill it, take the proof off its body and get out alive. The Hollowed can smell the proof and keep coming while you carry it. In the Minster something much bigger sleeps in front of the altar in the Minster, the Verger, with the best things in the Delve behind it. Creep and you can get past. Noise, a bullet, or coming too close wakes it. It gathers itself before it charges: step aside so it runs into a pillar, and shoot it while it reels. Hurt it and it will follow you outside.
- The Lighterman lives in the dock basin. It swims to the water nearest you, where bullets can't reach it, stands up, and leaps out at where you are. Keep back from the edge, step aside when it leaps, and shoot it while it is winded or walking after you. It goes back in after a while, or when you have hurt it. Never swim there. It keeps a sea chest on the steamer.
- The Turnkey sits at the end of the cells in the Gaol. He is slower than you and hard to stop: he is iron in front, so get behind him and shoot what glows in his back. When he gathers himself, get away from him, because his arms shake the floor all round. His table has the best things on it.
- The Surgeon stands bent over the table in the Infirmary's operating theatre. Its right arm is a blade. When it winds the blade back, run or get behind it, because it cuts across everything in front of it, and is stuck bent over for two seconds after. Shoot the hole in its belly: its face has grown shut and is no use to aim at. Three times in the fight its sacs swell up and burst, so keep 5 m away when it folds over. It keeps the instrument trolley by the table.
- A small pale cross flashes where you aim when a shot, the knife or dynamite hurts something. A bigger red one means it is dead.
- There is a shooting gallery through the door at the back of Crowther & Vale in the square, with round targets and iron Hollowed at 10, 20 and 30 m. A shot that would kill a Hollowed knocks one down. Anything less only rocks it, and a line at the top left says how much it did. At the back a Delver runs from side to side with his gun up: he takes the damage another player would, and the line says how much he has left. You never run out of ammunition in there.
- Against an ordinary Hollowed every gun kills with one shot to the head or two to the body. The Verger takes far more. The coach gun and the volley gun need about half their shot to land.
- Windows break. A shot takes the glass and the thin bars out of most of a window, and the next one goes straight through the hole. The Hollowed hear it break. Dynamite blows out every window near it. Shots go through boards and wooden walls too, but do less harm on the other side: the thicker the wood and the weaker the gun, the less.
- Each district has light of its own: cold gaslight in the Infirmary, steel blue in the Gaol, straw lamps against teal at the Docks, yellow-green in the Gardens, gold in the Theatre, and amber still in the old streets and the Terraces. No two lamps are quite alike, a few waver, and some are nearly done for. Mist lies in the low and wet places, and the picture is graded for each district. All of it is in `Content/Python/lamps.py`; `ON = False` there puts back the old look.
- People lived here. There are old advertisements, theatre bills and handwritten notices on the walls, cards on the cell doors, wires, pipes and drains, bottles and papers left where they were put down, and carts, crates, benches and barricades standing about the open floors. The solid ones make cover, for you and for whatever is hunting you. No two sheets of the loose paper are alike, and here and there somebody left in the middle of something: tea, a hand of cards, the washing, a game of hopscotch.
- What you shoot shows it. Brick, stone, tile, wood, iron, mud and cloth each throw out their own chips, splinters or sparks and keep their own mark, and the marks stay for the whole trip (180 of them, then the oldest far from you go first). Shots that skip off leave a scrape, blood lands on the wall and floor behind whoever you hit, and dynamite scorches the ground. The numbers are in Content/Python/impacts.py.
- Weapons lie about down there, uncommon and somewhere else every trip: about one gun on a desk or a bar on most trips and none on some, now and then a long gun up in a belfry of the Minster, and more often than not a cavalry sabre, a sledgehammer or a fire axe near whatever the big one keeps. Look at one and press E. You carry two guns and one thing to hit with, so taking another leaves what you had in its place. Get out and they are yours. The derringer and the musket are never sold.
- Crates sometimes have dynamite, a bandage, a medkit or a tonic in them.
- The dead go limp and lie as they fall, thrown the way they were hit: Hollowed, the big ones, and you. When you die you see your own Delver go down before it goes dark. How far each joint bends and how hard each blow throws are at the top of `Content/Python/limp.py`.
- Look down and you see your own Delver, whichever of the three you are. The feet stay where they land, find each step and keep time with your footsteps, and the body and the gun throw a shadow (not with Shadows on Low). Your left hand goes out to what you search, unlock, light or pick up. A gun has weight: a heavy one lags behind your turns and settles slower (`WEIGHS` at the top of `Content/Python/weight.py`), but the dot stays where the barrel points. The legs are `Content/Python/stride.py`, and what Unreal is told is `Content/Python/yourself.py`.
- V is your knife, or the sabre, hammer or axe if you have found one: the sabre takes two quick cuts, the axe two heavier ones, the hammer one slow blow. It is quiet, and it kills a Hollowed that hasn't noticed you in one go. One that has only gets cut.
- 3 lights a stick of dynamite and throws it. It goes off after about three seconds, hurts you too, and everything for a long way hears it. The river puts it out.
- 4 is the medkit: all your health back, but you have to go without running for five and a half seconds. 5 is a tonic: you don't tire for half a minute.
- Some cupboards and chests are locked, with better things inside. A key opens one (hold E) and is used up. At least two keys are lying about on every trip.
- Safes (always locked, so bring a key), medicine cabinets, steam pumps and bodies are somewhere different on every trip. Boilers and tanks can be searched too.
- Watch your feet. Broken glass crunches, hanging chains rattle, some wooden floors creak, and crows go up if you come near or fire a gun. Creeping quietens the first three. Crows that go up on their own mean something else is walking there.
- J opens your journal: what you have been asked for, and where to look or who to take it to.
- Running and jumping use stamina, the thin gold bar under your health.
- To get out, press E at the lift or at the barge near the Minster, stay alive for 25 seconds until it comes, then get in.
- Get out and you are paid for anything asked for on the noticeboard. The rest goes in your stash: sell it, or put things from your belt away safely, under Stash in the menu (M). Die and you lose what you carried, along with your bandages, what was on your belt and any bigger pack.
- People in the square want things fetched. A red mark on the compass points at whoever has something to say: press E to hear them out and E again to agree. What they want is hidden somewhere in the part of the Delve they name, and the red mark shows it once you are within 45 m. Carry it out and take it back to them.
- Father Abel and Sergeant Voss each have somebody missing. Find what they left behind, follow where it points, and bring back proof of what became of them. What you learn stays in your journal even if you die. Miss Thorne wants three ichor samples: hold E at three different tanks or stands. It takes a few seconds and it hisses.
- Under Delvers in the menu you choose who goes down. Hire the others once and they are yours for good; they differ only in looks. A Scrapper is free and takes nothing of yours: a worn rifle, eight spare rounds and one bandage. If a Scrapper dies you lose nothing, and what they bring up is yours.
- You take two guns down, picked under Loadout in the menu. You start with the rifle and the constable's revolver; the rest are sold at Crowther & Vale in the square (press E at the counter). Die and a gun you bought and took with you is gone.
- There are high lookouts to shoot from at the Docks, the Gardens, the Infirmary, the Gaol and in the Exchange's square. Each has a stair at both ends, so watch your back. Stand to shoot over the boards, or crouch and use the slit.
- The steam rifle is the dearest gun at Crowther & Vale. Hold the right mouse button to look through its telescope.
- Traders in the menu sells bandages, medkits, tonics, keys and packs. Guns and dynamite are only sold over the counter in the square. Settings has mouse speed, volume, brightness, field of view and keys, and a second page for resolution, frame limit, VSync and each graphics setting on its own.
- Up top, press E at the apothecary's counter for bandages, medkits and tonics, and at the outfitter's for dynamite, keys and a bigger pack. Your money is kept in `Saved/Delver.json`; delete that file to start again.

If it goes wrong, the message says what to send. More detail is in `Docs/Vertical-slice.md`.

## The old prototype
`Prototype/Source` is an earlier C++ start, kept to borrow from. Unreal doesn't compile it.

The game design is in [Docs/Design.md](Docs/Design.md).

Sounds: the recordings used, and the credit one of them needs, are listed in [Art/Sounds/CREDITS.md](Art/Sounds/CREDITS.md).
