import unreal, math, re
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world.get_name()!="DelversCityPermanent":
    raise RuntimeError("Open DelversCityPermanent first")
meshes=[]
for path in unreal.EditorAssetLibrary.list_assets("/Game/DelversAssets",recursive=True):
    obj=unreal.EditorAssetLibrary.load_asset(path)
    if isinstance(obj,unreal.StaticMesh): meshes.append((path,obj))
def norm(s):return re.sub(r"[^a-z0-9]","",s.lower())
def pick(*terms):
    matches=[(p,m) for p,m in meshes if any(norm(t) in norm(p) for t in terms)]
    if len(matches)!=1:
        unreal.log_warning("Missing or ambiguous mesh: "+str(terms)+" "+str([p for p,m in matches]))
        return None
    return matches[0][1]
building=pick("abandoned","survival05")
lamp=pick("gaslamp")
church=pick("brickchurch")
arch=pick("agorregi")
existing={a.get_actor_label() for a in actors.get_all_level_actors()}
def place(name,mesh,x,y,z,yaw,height):
    if not mesh or name in existing:return
    b=mesh.get_bounds()
    if b.box_extent.z<=0:return
    scale=height/(2*b.box_extent.z)
    a=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(x,y,z+(b.box_extent.z-b.origin.z)*scale),unreal.Rotator(yaw=yaw))
    a.set_actor_label(name)
    a.static_mesh_component.set_static_mesh(mesh)
    a.set_actor_scale3d(unreal.Vector(scale,scale,scale))
    existing.add(name)
for t,z in enumerate([-2700,-1700,-700,0,600,1400,2200]):
    r=6500+t*350
    for s in range(8):
        angle=s*math.pi/4
        x,y=r*math.cos(angle),r*math.sin(angle)
        # Only place on tiers with enough nominal headroom for buildings.
        if t in (0,1,5,6):
            place("Dress_Building_%d_%d"%(t,s),building,x+900*math.cos(angle),y+900*math.sin(angle),z,s*45,650)
        place("Dress_Lamp_%d_%d"%(t,s),lamp,x-400*math.cos(angle),y-400*math.sin(angle),z,s*45,280)
place("Dress_Church",church,8600,0,2200,180,1000)
place("Dress_Arch",arch,-6500,0,-2700,0,300)
levels.save_current_level()
unreal.log("Asset placement pass saved. Inspect scale, collision and clearance. Available meshes: "+str([p for p,m in meshes]))
