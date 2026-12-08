import unreal, math
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world.get_name()!="DelversCityPermanent":
    raise RuntimeError("Open DelversCityPermanent first")
existing={a.get_actor_label() for a in actors.get_all_level_actors()}
cube=unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
def box(name,p,d,yaw=0,pitch=0):
    if name in existing:return
    a=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*p),unreal.Rotator(0,pitch,yaw))
    a.set_actor_label(name)
    a.static_mesh_component.set_static_mesh(cube)
    a.set_actor_scale3d(unreal.Vector(*(v/100 for v in d)))
def lamp(name,p):
    if name in existing:return
    a=actors.spawn_actor_from_class(unreal.PointLight,unreal.Vector(*p))
    a.set_actor_label(name)
    c=a.get_component_by_class(unreal.PointLightComponent)
    c.set_editor_property("intensity",8000.0)
    c.set_editor_property("attenuation_radius",1800.0)
    c.set_editor_property("light_color",unreal.Color(255,174,85,255))
zs=[-2700,-1700,-700,0,600,1400,2200]
for t,z in enumerate(zs):
    r=6500+t*350
    for s in range(8):
        a=s*math.pi/4
        b=(s+1)*math.pi/4
        x,y=r*math.cos(a),r*math.sin(a)
        xx,yy=r*math.cos(b),r*math.sin(b)
        dx,dy=xx-x,yy-y
        box("Pass2_Bridge_%d_%d"%(t,s),((x+xx)/2,(y+yy)/2,z-50),(math.hypot(dx,dy),450,100),math.degrees(math.atan2(dy,dx)))
        box("Pass2_Wall_%d_%d"%(t,s),((r+1600)*math.cos(a),(r+1600)*math.sin(a),z+200),(350,2600,400),s*45)
        lamp("Pass2_Lamp_%d_%d"%(t,s),(x,y,z+260))
        if t<6:
            dz=zs[t+1]-z
            run=dz*3
            # ramp along local tangent, from terrace centre towards next elevation
            tx,ty=-math.sin(a),math.cos(a)
            box("Pass2_Ramp_%d_%d"%(t,s),(x+tx*run/2,y+ty*run/2,z+dz/2-30),(math.hypot(run,dz),300,60),math.degrees(math.atan2(ty,tx)),math.degrees(math.atan2(dz,run)))
box("Pass2_CavernRoof",(0,0,5500),(24000,24000,400))
for s in range(8):
    a=s*math.pi/4
    box("Pass2_CavernWall_%d"%s,(11500*math.cos(a),11500*math.sin(a),-1500),(500,10000,14000),s*45)
lamp("Pass2_CoreLight",(0,0,-6500))
levels.save_current_level()
unreal.log("Structural pass saved. Ramp landings require manual inspection.")
