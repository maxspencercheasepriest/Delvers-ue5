import unreal
from pathlib import Path
import zipfile
root=Path(unreal.Paths.project_dir()).resolve()
source=root/"AssetDownloads"
source.mkdir(exist_ok=True)
for archive in source.glob("*.zip"):
    dest=source/archive.stem
    dest.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        for member in z.infolist():
            target=(dest/member.filename).resolve()
            if not target.is_relative_to(dest.resolve()):
                raise RuntimeError("Unsafe archive path")
        z.extractall(dest)
tasks=[]
for f in sorted(source.rglob("*")):
    if f.suffix.lower() not in (".glb",".gltf",".fbx",".obj",".png",".jpg",".jpeg",".tga",".exr"):continue
    # Preserve separate source folders to avoid collisions.
    import re
    folder="/Game/DelversAssets/"+"/".join(re.sub(r"[^A-Za-z0-9_]","_",p) for p in f.relative_to(source).parts[:-1])
    task=unreal.AssetImportTask()
    task.set_editor_property("filename",str(f))
    task.set_editor_property("destination_path",folder.rstrip("/"))
    task.set_editor_property("automated",True)
    task.set_editor_property("replace_existing",False)
    task.set_editor_property("save",True)
    tasks.append(task)
if tasks:
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for task in tasks:
        unreal.log(str(task.get_editor_property("imported_object_paths")))
else:
    unreal.log_warning("Put asset ZIPs in "+str(source))
