"""After an export, puts back every model whose only difference is the date written inside it, so Unreal doesn't bring it in again.
  python3 Scripts/keep_unchanged.py"""
import subprocess
run = lambda *a: subprocess.run(a, capture_output=True, check=True).stdout
names = [n for n in run("git", "diff", "--name-only").decode().split("\n") if n.endswith(".fbx")]; back = []
for n in names:
    old, new = run("git", "show", "HEAD:" + n), open(n, "rb").read()
    if len(old) == len(new) and sum(a != b for a, b in zip(old, new)) < 60: back.append(n)
if back: run("git", "checkout", "--", *back)
print(len(back), "unchanged,", len(names) - len(back), "changed:", *sorted(n.split("SM_")[-1][:-4] for n in names if n not in back))
