"""IG-016 numbers (local check)"""
import math
R_C, R_BIG, R_MINI = 30, 50, 13          # mm radii (model)
D_BIG, D_MINI, N_BIG, N_MINI = 92, 49, 5, 8
print("centre cookies: diameter", 2 * R_C, "mm both; area", round(math.pi * R_C ** 2, 1), "mm^2 both (identical mesh)")
print("big ring: gap to centre", D_BIG - R_BIG - R_C, "mm; neighbour spacing", round(2 * D_BIG * math.sin(math.pi / N_BIG) - 2 * R_BIG, 1), "mm (no overlap)")
print("mini ring: gap to centre", D_MINI - R_MINI - R_C, "mm; neighbour spacing", round(2 * D_MINI * math.sin(math.pi / N_MINI) - 2 * R_MINI, 1), "mm (no overlap)")
print("plates: 28 cm and 19 cm; cookie/plate diameter ratio", round(60 / 280, 3), "vs", round(60 / 190, 3))
print("Hermann Ebbinghaus 1850-1909; Titchener 1901 textbook popularised it")
