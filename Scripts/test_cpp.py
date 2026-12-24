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
print(("ok    " if good else "FAIL  ") + "stamina is the same in C++: %d frames, %d of them out of breath, %.1g apart at worst, %d disagree" % (len(got), blown, worst, differ)); sys.exit(not good)
