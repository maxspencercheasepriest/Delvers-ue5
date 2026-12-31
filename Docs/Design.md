# Delvers: design

A sealed Victorian city was abandoned underground. The people who got out live above it and pay others to go back down.
A run is one trip: prepare, go down, find what you came for, get out alive.

**What makes it ours: you hear people before you see them, and you are not sure whether they are above you or below you.**

## The loop
1. **Surface hub** (Company Square). Buy equipment, take contracts and requests, recruit delvers, choose a loadout.
2. **Descent.** Down the stairs into The Delve, into the lift.
3. **Exploration.** Search homes, shops, The Works and the cathedral. Follow up disturbances. Collect ichor.
4. **PvE.** The Hollowed listen, investigate, stalk and lose their nerve. They do not simply charge.
5. **PvP.** Other delvers want the same things and use the same few ways out.
6. **Extraction.** Working lifts, railway stations, mine shafts. Calling one is loud.
7. **Progression.** Hand over requests, sell the rest, improve equipment, build reputation. Dying costs what you were carrying, not the character (see Who you play).

## Who you play
- **Your first Delver is free.** On joining you pick one named character from a distinctive few: the Baker, the Marine, the Explorer and so on.
- **Delvers** are yours for good once unlocked, but you buy their equipment. More can be earned or bought.
- **Scrappers** are free and unlimited: a random face and basic kit. They keep the game open to you when you are completely broke.
- **Dying** loses everything carried into the expedition. You keep the Delver.
- **Surviving** builds experience, traits and sometimes scars.
- The difference is looks and story. A bought Delver is never better in a fight than any other.

## Menus
First version is in the game: `Content/Python/menu.py`, with Unreal's mannequins standing in the real square until our own models exist. It opens when you
press Play, and on M. Panels are drawn from `Art/Menu/src` by `Art/menu_art.py`. Your choices are kept in `Saved/Menu.json`. It moves to C++ with the rest.
Esc (or P) shuts whatever is open, or stops the game and opens a small menu over the view: carry on, settings, graphics, leave the trip, leave the game. Leaving a trip forgets it: what you found is gone, what you took down you keep. `Config/DefaultEditorKeyBindings.ini` moves the editor's own Stop from Esc to Shift+F10.
Works: choosing a Delver, switching to a Scrapper, taking and putting back requests, Deploy, Exit. Loadout picks the two guns you take. Stash keeps what you brought up until you sell it (`trip.py`). Traders sells everything but guns and dynamite. Settings is `tuning.py`, kept in `Saved/Settings.json`. Delvers hires the others for good (`trip.py`, HIRE) and sends Scrappers, who risk nothing of yours. Factions shows how you stand with the three, takes things they want from your stash, and is where you put on or take off their colours (`factions.py`).
Requests you take are tracked in your pack (Tab) and paid when you get out. `Menu_Music.wav` in `Art/Sounds` will play and loop here.
- **Main menu:** who is going down, the requests taken, the kit, and Deploy.
- **Choose your first Delver:** Baker, Marine or Explorer.
- **Delvers:** who you can send, with experience, traits and scars, plus who is still locked and the free Scrapper.
- **Requests:** a noticeboard of the week's four, with where to look, what it pays, how much room it takes and how much noise it makes.
- **The characters are live, animated 3D models, not pictures.** The same model you play as, standing in a real 3D set (Company Square, The Works), breathing and shifting,
  wearing the equipment and scars they actually have. Picking someone else has them step forward. The cut-outs in the pictures only mark where they stand.
- Traits, scars, prices and unlock terms on these are examples. Requests, givers and reasons come from `Core/DelveLoot.h`.

## Sound
Rules in `Core/DelveSound.h`, checked on the real map by `Sim/stalk.cpp`.
- A noise reaches you two ways. **Through open air** it goes round corners and down stairwells, and points at the opening it came through.
  **Through floors and walls** it is dull: you know roughly where on the plan, but not which storey.
- Surfaces: iron rings furthest after wading in ichor; then rubble, boards, stone. The cathedral and the halls echo.
- Machinery drowns out movement near it. It can be stopped and started, by anyone.
- A full pack rattles. Glass and silver are the worst.
- **Binaural audio on headphones.** The rules decide what is heard, where it seems to come from and how dull it is; Unreal plays it there in 3D.
  Clear sounds get full binaural direction, including height. Dull ones are filtered and deliberately lose height. Plan: Steam Audio's Unreal plugin,
  with Unreal's own binaural option as the fallback. Everyone hears through the same rules, so nobody gains by turning effects off.

## Guns
Rules in `Content/Python/ballistics.py`, checked by `Scripts/test_shots.py`. To move into C++ with the rest of the game.
- Bullets are real objects in the air, not instant lines. The .577 leaves at 410 m/s, slows down and drops: sights are dead on at 50 m, 17 cm low at 100 m.
- Timber, glass and cloth let a bullet through, slower; thick timber, stone and iron stop it. Shallow hits skip off stone and iron.
- You hear a distant hit after it lands, because sound has to come back.
- **One bullet can hit another.** Every shot moves on the same clock and each step checks whether two came within a bullet's width. In multiplayer this runs on the server.
- The crosshair sits in the lower quarter of the screen, with the rifle under it. Aiming brings the raised sights to the middle without moving your aim.

## Darkness
- Lamps can be put out and relit. The Hollowed put them out too, when you are not looking.
- Being seen depends on the light on you, your pace and your lantern. A lantern lets you see and makes a stalking Hollowed keep back while you face it, but shows you to everyone.

## The Hollowed
Rules in `Core/DelveMind.h`. Each one has its own curiosity, patience and boldness.
- A noise makes it stop and listen. It then goes to look, quietly, where it *thinks* the noise was, which may be the wrong floor.
- Once it has seen you it stalks: moves when you move, freezes when you stop or turn round, slips away if you walk at it.
- It strikes sooner when your back is turned, you are hurt or alone. Sometimes it thinks better of it and comes back later.

## Loot and requests
Table and generator in `Core/DelveLoot.h`: 34 things, from tins of beef to relics, each with where it is found, what it is worth, how much room it takes,
how much it rattles and who on the surface wants it. Four requests a week, harder ones as your reputation grows. Requests always beat the market price.
Family things are worth almost nothing to anyone else, and earn the most goodwill.

## The loop in the game now
Python, played in the editor. `hollowed.py`, `loot.py`, `trip.py` and `sound_map.py` hold the rules and need no Unreal; `loop.py` joins them to it.
- One Hollowed to start with in each quarter of the map, up to four. 130 health; a blow takes about 26 of your 100.
- Two ways out: the lift and the barge. 25 seconds to come, and the bell carries 60 m. Each waits 40 seconds.
- Checked by `Scripts/test_loop.py` (rules on the real map) and `Scripts/test_play.py` (a whole trip against a stand-in for Unreal).
- **The Lighterman, the Turnkey and the Surgeon:** the other big ones, also in `boss.py`, with what the game says about them in `words.py`. `choose` picks one of the four for each trip. Their bodies are the last three from `hollowed()`, `bodies.BIG` says which model and how large, and `Scripts/test_bosses.py` fights them.
- **The bounty:** `bounty.py`. Each trip there is a price on one of the four, kept in the save as `wanted` until the trip is over, and that is the one that is down there. Its body holds the proof; the money is paid only if you get out with it. While it is in your pack, every 20 to 30 seconds all Hollowed within 80 m come to where you are. The price shows on the menu's posters (`Art/Menu/src/bounty.html`), in the journal, and as a line in the square and on the way down. Changing a price or a name means running `Art/loop_art.py` and `Art/menu_art.py` again. `Scripts/test_bounty.py` checks it.
- **The Verger:** the boss, in `boss.py`: how it wakes, charges, gives up and what it keeps. Its body is the seventh from `hollowed()` in `build_lantern_row.py`; `SHAPES` in `hollowed.py` says where it can be hit.
- **On your belt:** knife, dynamite, medkit, tonic, keys and journal. `belt.py` has the prices, how many you can carry and how each works; `kitbag.py` does it in the editor; `Art/tools.py` makes the models.
- **Quests:** `quests.py` has five people in the square with two each: what they say, what they want, where it can be and what it pays. Stand-in bodies for now.
- **Factions:** `factions.py` has the three: the Snuffers (stealth, violet), the Battery (firepower, orange) and the Terriers (fast and close, green). Each has somebody in the square with four jobs (the last twelve in `quests.py`), things they take from your stash, and three unlocks at 10, 26 and 45 standing that work only while you wear their colours. A job with `deed` is something done on one trip, counted by `Tally`; everything else is fetched. `Trip.perks` says what works now and `Loop.gear` puts it to use. Checked by `Scripts/test_factions.py`.
- **Guns are bought only at Crowther & Vale in the square**, never in the menu. How many you carry (`CARRIED`) and prices (`GUN_COSTS`) are in `trip.py`. The two Company guns can't be lost for good.
- **Slow to load means it hits harder.** Load times and damage are at the top of each gun in `guns.py`. The volley gun is loaded a barrel at a time.

## First playable (single player, needs Visual Studio's C++ tools)
One gun in the hands, one Hollowed, lamps to put out, six kinds of loot, one request, the lift out. Players and Hollowed use Unreal's mannequin until
the Godot models are in. Multiplayer follows once this is fun, but the code is written for a server from the start.

## Still to decide
- Players per team and teams per run (the current map suits up to two teams of two or three).
- How long a run lasts, and what happens at the end of it.
- Whether a Delver who dies keeps the experience and traits they had built up.
- Whether a recovered tag is still worth something, now that Delvers come back.
- Where the second way out goes: a mine shaft or a railway platform at the cathedral end.
