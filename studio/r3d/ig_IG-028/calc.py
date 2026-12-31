"""IG-028 numbers (model + patent check)."""
from motion import *
step = 90.0                                   # deg per click (Parker US3205863A: 'rotated through an angle of 90 degrees' per actuation)
print("clicks per full turn:", 360 / step)
print("out-and-in cycle:", 2 * step, "deg (patent: 'one-half a revolution' per cycle, '180 degrees' each time it is advanced)")
print("model tip travel OUT-IN (mm):", round(ZC - ZN, 2), "| button travel from IN / OUT (mm):", round(plunger_z(ZC, 188) - plunger_z(ZLOW, 225), 2), round(plunger_z(ZN, 90) - plunger_z(ZLOW, 135), 2))
print("twist split per click: teeth +45 deg (press), slopes +45 deg (release)")
print("100 clicks ->", 100 * step / 360, "turns")
