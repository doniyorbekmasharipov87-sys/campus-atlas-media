"""IG-024 numbers: ball rolling without slipping on paper."""
import math
D = 1.0                      # mm, ball diameter (common 'medium' size; Wikipedia: 0.28-1.6 mm, std sizes incl. 1.0)
circ = math.pi * D           # mm of line per full turn
print(f"ball diameter {D} mm, circumference {circ:.3f} mm")
print(f"turns per cm of line: {10/circ:.3f}")
print(f"turns per metre: {1000/circ:.1f}")
print(f"carbide ball roundness tolerance 0.1 um = {0.1e-3:.4f} mm = 1/{1/0.1e-3:.0f} mm (Wikipedia 'Bic pen')")
