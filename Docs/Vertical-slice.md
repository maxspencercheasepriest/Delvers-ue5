# Vertical slice
Direction: make one street, Lantern Row, look finished, then reuse its pieces as the architectural kit for the rest of the city. No new areas until that is done. The PS1 look is dropped; the target is wet stone, gaslight and red growth.

Status: Lantern Row is built from the kit but has not been run in Unreal. The cathedral and choir are greybox data only.

- `Prototype/Source/Delvers/Core/DelveMap.h`: the level as data. Walls, stairs, lights, spawn points and `Slot` props, which are stand-ins for art to replace.
- `Prototype/Source/Delvers/Core/DelveRules.h`: weapons, noise, sight, lift and contract rules.
- `Scripts/check.sh`: compiles and runs the tests, then exports the level to `Content/Python/cathedral.tsv`. Needs a C++17 compiler, not Unreal.
- `Scripts/check.sh shot out.ppm x y z yaw pitch`: renders a view, such as `4400 5700 1090 5 -10` for the nave.

`Docs/Preview/greybox.jpg` comes from that small renderer, not from Unreal.

## Lantern Row and the kit
- `Art/kit.py`: every kit piece, built in Blender by script (`pip install bpy opencv-python OpenEXR`). `export` writes meshes, `render` and `sheet` make previews.
- `Art/lantern_row.py`: where each piece and light goes. `Art/textures.py`: turns `Art/Source` into colour, normal and roughness maps.
- `Content/Python/init_unreal.py`: runs when the project opens. Builds `/Game/Maps/LanternRow` the first time through `build_lantern_row.py`, and after an update redoes only the files, materials and pieces of the map that are different (`unchanged.py` works out which; `Saved/Built.json` has what was made last time; delete `Saved/LanternRow.built` to have it all put down again). It also drives walking while you play in the editor. Checked against Unreal's 5.5 and 5.6 Python definitions, but not yet run in Unreal.
- Rebuilding replaces actors tagged `KitBuilt`. Anything you add is left alone. To keep a kit piece you changed, remove its tag; the rebuild will then add a fresh copy next to it, which you can delete.
- `Art/check_routes.py`: walks a man-sized shape through the real geometry and fails if any room, bridge or stair can't be reached. Run it after changing the layout. Plan: `Docs/Preview/lantern_row_map.png`.
- Light in the city is ichor: glass vessels fed by brass pipes (`Ichor_*` and `IchorLamp_*` pieces). Windows use see-through glass where there is a room behind them (`*_Clear` pieces).
- `Art/ui_cut.py`: cuts the UI art sheet into `Art/UI`. Not used in game yet.
- `Art/weapons.py`: weapon models. The B.R.Co Mk. II is in `Art/Weapons` as separate parts (body, lever, block, vial, cloth, cartridge) so the action can be animated. All nine guns are in the game; how each is held, fired and loaded is in `Content/Python/guns.py`.
