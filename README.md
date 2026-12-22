# Delvers
Extraction shooter in a sealed Victorian city under the ground, in Unreal Engine 5.5 or later.

## Walk Lantern Row
You only need Unreal. No Visual Studio, nothing to compile.
1. Open `Delvers.uproject`. If Unreal asks which version to use, or to convert the project, choose your version.
2. The street builds itself the first time, which takes a while. Wait for "Lantern Row is ready".
3. Press Play and click in the view. Mouse to look, WASD to walk, Shift to run, Ctrl or C to crouch, Space to jump, Esc to stop.

If it goes wrong, the message says what to send. More detail is in `Docs/Vertical-slice.md`.

## The C++ code
`Prototype/Source` holds an early player, enemy and weapon prototype. It is kept out of the way on purpose: if a `Source` folder sits next to `Delvers.uproject`, Unreal tries to compile it, which needs Visual Studio. To use it one day, move it back and list the `Delvers` module in the project file.

The game design is in [Docs/Design.md](Docs/Design.md).
