# Run in Unreal Editor with Python Editor Script Plugin enabled.
# Creates a fixed, saved level. No runtime generation.
import unreal
import math

LEVEL = "/Game/Maps/DelversCityPermanent"
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
    raise RuntimeError("Permanent map already exists; refusing to overwrite authored work.")
unreal.EditorAssetLibrary.make_directory("/Game/Maps")
if not levels.new_level(LEVEL):
    raise RuntimeError("Could not create permanent level")
cube = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
def box(name, pos, size, rot=(0,0,0)):
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*pos), unreal.Rotator(*rot))
    a.set_actor_label(name)
    c = a.static_mesh_component
    c.set_static_mesh(cube)
    a.set_actor_scale3d(unreal.Vector(*(v/100 for v in size)))
    return a

# Fixed terrace sectors, central opening reserved for Rotunda.
for tier,z in enumerate([-2700,-1700,-700,0,600,1400,2200]):
    for sector in range(8):
        angle = sector*math.pi/4
        radius = 6500+tier*350
        x,y = radius*math.cos(angle),radius*math.sin(angle)
        box("Terrace_%d_%d"%(tier,sector),(x,y,z-50),(4200,3800,100),(0,0,sector*45))
# Rotunda: tilted architectural shell, not a navigable finished dungeon.
tilt=math.radians(43)
def rotunda_point(x,y,z):
    return (x*math.cos(tilt)+z*math.sin(tilt),y,-3500-x*math.sin(tilt)+z*math.cos(tilt))
for i in range(24):
    a=i*math.tau/24
    box("Rotunda_column_%02d"%i,rotunda_point(2200*math.cos(a),2200*math.sin(a),2500),(180,180,5000),(0,43,0))
# Independent horizontal traversal placeholders below city.
for i,z in enumerate([-3500,-4500,-5500,-6500]):
    box("Dungeon_floor_%d"%i,(0,0,z-50),(3600,3600,100))
box("Core_chamber_floor",(0,0,-8100),(7000,7000,200))
core=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,-7200))
core.set_actor_label("Organic_core_placeholder")
core.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Sphere.Sphere"))
core.set_actor_scale3d(unreal.Vector(24,24,14))
actors.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(6500,0,150))
levels.save_current_level()
unreal.log("Permanent city blockout saved: "+LEVEL)
