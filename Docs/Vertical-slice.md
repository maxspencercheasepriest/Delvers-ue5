# Vertical slice
Direction: make one street, Lantern Row, look finished, then reuse its pieces as the architectural kit for the rest of the city. No new areas until that is done. The PS1 look is dropped; the target is wet stone, gaslight and red growth.

Status: greybox layout and rules only. Nothing here is used by the Unreal game module yet, and none of it has been compiled in Unreal.

- `Source/Delvers/Core/DelveMap.h`: the level as data. Walls, stairs, lights, spawn points and `Slot` props, which are stand-ins for art to replace.
- `Source/Delvers/Core/DelveRules.h`: weapons, noise, sight, lift and contract rules.
- `Scripts/check.sh`: compiles and runs the tests, then exports the level to `Content/Python/cathedral.tsv`. Needs a C++17 compiler, not Unreal.
- `Scripts/check.sh shot out.ppm x y z yaw pitch`: renders a view, such as `4400 5700 1090 5 -10` for the nave.

`Docs/Preview/greybox.jpg` comes from that small renderer, not from Unreal.
