"""After an export, puts back every model that only has a new date and new numbering inside it, so there is less to download. (Unreal wouldn't bring it in again
either way: Content/Python/unchanged.py compares models by what is in them.)
  python3 Scripts/keep_unchanged.py"""
import os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Content", "Python"))
from unchanged import shape
run = lambda *a: subprocess.run(a, capture_output=True, check=True).stdout
names = [n for n in run("git", "diff", "--name-only", "--diff-filter=M").decode().split("\n") if n.endswith(".fbx")]
back = [n for n in names if shape(run("git", "show", "HEAD:" + n)) == shape(open(n, "rb").read())]
if back: run("git", "checkout", "--", *back)
print(len(back), "unchanged,", len(names) - len(back), "changed:", *sorted(n.split("SM_")[-1][:-4] for n in names if n not in back))
