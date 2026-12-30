#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Boundary / correctness tests for the simulator's touch_map function.
# Independent test; not vehicle/Bosch software.
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, "..", "simulator", "carplay_layout_sim.py")
spec = importlib.util.spec_from_file_location("sim", SIM)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
tm = m.touch_map
fails = []
def check(name, cond, got=None):
    print(("  OK   " if cond else " FAIL ") + name + ("" if cond else "  -> %r" % (got,)))
    if not cond: fails.append(name)

dst = (240, 0, 800, 480)  # scenario A: centered 800x480
check("A: center (640,240) -> (400,240)", tm((640,240),"native",dst,800,480)==(400.0,240.0))
check("A: top-left (240,0) -> (0,0)", tm((240,0),"native",dst,800,480)==(0.0,0.0))
check("A: outside point (10,240) -> None", tm((10,240),"native",dst,800,480) is None)
check("A: right edge (1040,240) included, sx==800 (off-by-one documented)",
      tm((1040,240),"native",dst,800,480)==(800.0,240.0))
check("A: right edge +1 (1041,240) -> None", tm((1041,240),"native",dst,800,480) is None)
check("A: bottom edge (640,480) included, sy==480", tm((640,480),"native",dst,800,480)==(400.0,480.0))
dstC = (0,0,1280,480)
check("crop: 1280 dest, 800x480 source, center -> ~(400,240)",
      abs(tm((640,240),"crop",dstC,800,480)[0]-400.0)<1.0)
print("\nNOTE: the right/bottom cases document an OFF-BY-ONE from inclusive (<=) bounds:")
print("an exact edge coordinate returns src_w/src_h (one past the last pixel). This is the")
print("simulator's known boundary behaviour, not production code.")
print("\nRESULT: " + ("ALL TESTS PASSED" if not fails else "%d FAILED: %s" % (len(fails), fails)))
sys.exit(1 if fails else 0)
