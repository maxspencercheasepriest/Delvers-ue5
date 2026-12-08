# Godot migration
Reference: delver-godot.zip, scripts/city/ring.gd, city.gd and player.gd.
Ring topology: 8 rows including core, sector widths 30/15/7.5/60 degrees, seed 1831. Old Ring sectors 0 and 11 reserved for handmade district. Street radii 170/250/330/410/490 m. Heights -27/-17/-7/0/6/14/22 m. Load/unload radii 135/175 m; navigation radius 85 m; nav tiles 64 m. Team lifts row 4 at 3.75/123.75/243.75 degrees; exits Ironside/Tallow/Gasworks at 63.75/183.75/303.75 degrees.
Player source: walk 340 cm/s, sprint 600, crouch 170, aim 200; jump 420 cm/s; gravity 1400 cm/s²; interaction 220 cm; weapon swap 0.45 s. Grapnel range 2800 cm, speed 1300 cm/s, cooldown 4 s, max time 3.5 s.
Implemented: Blueprint-accessible ring topology and planar cell distance. Not yet implemented: cell geometry, streaming actors, navmesh, assets, grapnel, weapons or extraction. Coordinate convention provisional (UE XY plane, Z up). Compile and compare against Godot before relying on this code.
