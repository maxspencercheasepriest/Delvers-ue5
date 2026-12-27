"""Holds the C++ rules against the Python ones they came from. Needs a C++ compiler, not Unreal.  python3 Scripts/test_cpp.py"""
import os, random, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "Content", "Python"))
import trip
MAIN = '#define float double   // so that rounding can\'t hide or fake a difference in the rules\n#include "Core/DelveWind.h"\n#include <cstdio>\nint main() { Delve::FWind W; float Dt; int Run, Move, Jump; while (std::scanf("%lf %d %d %d", &Dt, &Run, &Move, &Jump) == 4) { if (Jump) { W.SpendJump(); } W.Tick(Dt, Run && W.Can(), Move); std::printf("%.9f %d\\n", W.Left, W.Can()); } }'
r, w, lines, want = random.Random(1), trip.Wind(), [], []
run = move = False
for i in range(60000):
    if r.random() < .01: run, move = r.random() < .6, r.random() < .7
    dt, jump = r.uniform(1 / 144., 1 / 30.), r.random() < .003
    lines.append("%.17g %d %d %d" % (dt, run, move, jump))
    if jump: w.jump()
    w.tick(dt, run and w.can, move); want.append((w.left, w.can))
with tempfile.TemporaryDirectory() as d:
    with open(os.path.join(d, "a.cpp"), "w") as f: f.write(MAIN)
    subprocess.run([os.environ.get("CXX", "c++"), "-std=c++20", "-Wall", "-Wextra", "-Werror", "-I", os.path.join(ROOT, "Source", "Delvers"), os.path.join(d, "a.cpp"), "-o", os.path.join(d, "a")], check=True)
    got = [l.split() for l in subprocess.run([os.path.join(d, "a")], input="\n".join(lines), capture_output=True, text=True, check=True).stdout.splitlines()]
worst = max(abs(float(a[0]) - b[0]) for a, b in zip(got, want)); differ = sum(bool(int(a[1])) != bool(b[1]) for a, b in zip(got, want)); blown = sum(not b[1] for b in want)
good = len(got) == len(want) and worst < 1e-4 and not differ and blown > 100
print(("ok    " if good else "FAIL  ") + "stamina is the same in C++: %d frames, %d of them out of breath, %.1g apart at worst, %d disagree" % (len(got), blown, worst, differ))

# the part that runs the game's Python outside the editor, with a real Python library in place of the one that ships
import glob, sysconfig
found = [p for p in [os.path.join(sysconfig.get_config_var("LIBDIR") or "", sysconfig.get_config_var("INSTSONAME") or "-")] + glob.glob("/usr/lib/*/libpython3.12.so*") if os.path.isfile(p)]
GLUE = r'''
#include "Core/PyGlue.h"
#include <cstdio>
#include <dlfcn.h>
using namespace Delve;
static void* Library;
static void* Find(const char* Name) { return dlsym(Library, Name); }
static bool Do(const std::string& What, const std::vector<FAny>& With, FAny& Out, std::string& Why)
{
	if (What == "echo") { Out = FAny::OfList(); Out.List = With; return true; }
	if (What == "say") { std::printf("%s\n", With[0].Text.c_str()); return true; }
	Why = "nobody here knows how"; return false;
}
int main(int, char** Args)
{
	Library = dlopen(Args[1], RTLD_NOW | RTLD_GLOBAL);
	const std::string Path = Args[2];
	const std::string Wrong = FPyGlue::Start(&Find, std::wstring(Path.begin(), Path.end()).c_str(), &Do);
	if (!Wrong.empty()) { std::printf("%s\n", Wrong.c_str()); return 1; }
	const bool bRan = FPyGlue::Run(R"(
import _delvers, sys
do = _delvers.do
v = (None, True, False, 7, -2**62, .1, "\1" + "12", "h\u00e9llo", (1., (2, "x"), ()))
good = [do("echo", *v) == v, [type(q) for q in do("echo", *v)] == [type(q) for q in v], do("echo", [1, 2]) == ((1, 2),)]
for bad in (lambda: do("nonsense", 1), lambda: do("echo", object()), lambda: do("echo", {}), lambda: do(1), lambda: do(), lambda: do("echo", "\ud800"), lambda: do("echo", 2**80)):
    try: bad(); good.append(False)
    except (RuntimeError, UnicodeError, OverflowError): good.append(True)
class M: total = 0.
def tick(dt):
    M.total += dt
    if M.total > 50000.: raise ValueError("stop")
    for i in range(3): do("echo", 1., "a", (dt, 2., 3.))
def after(dt): do("say", " ".join(str(int(g)) for g in good) + " | %.1f" % M.total)
)");
	bool bGood = bRan && FPyGlue::Hold("__main__", "tick");
	for (int i = 0; i < 100000 && bGood; ++i) { bGood = FPyGlue::Call(.5); }
	const bool bStopped = !FPyGlue::Call(.5);
	const bool bMissing = !FPyGlue::Hold("__main__", "nothing_of_the_kind") && !FPyGlue::Call(1.);
	const bool bAgain = FPyGlue::Hold("__main__", "after") && FPyGlue::Call(0.);
	std::printf("%d %d %d %d\n", bGood, bStopped, bMissing, bAgain);
}
'''
if not found: print("      no Python 3.12 library here, so the part that runs Python was not tried")
else:
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "b.cpp"), "w") as f: f.write(GLUE)
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++20", "-Wall", "-Wextra", "-Werror", "-I", os.path.join(ROOT, "Source", "Delvers"), os.path.join(d, "b.cpp"), "-ldl", "-o", os.path.join(d, "b")], check=True)
        out = subprocess.run([os.path.join(d, "b"), found[0], ":".join(p for p in sys.path if p and "python3" in p)], capture_output=True, text=True)
    fine = out.stdout.split("\n")[:2] == [" ".join("1" * 10) + " | 50000.5", "1 1 1 1"] and not out.returncode
    good = good and fine; print(("ok    " if fine else "FAIL  ") + "Python runs inside a C++ program, and plain values cross both ways" + ("" if fine else "\n" + out.stdout + out.stderr))
sys.exit(not good)
