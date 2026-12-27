"""IG-008 numbers: pin-tumbler cylinder, bitting per Allegion/Schlage service manual 108230 (10 depths 0-9, step .0125 in, cuts .150 in apart)."""
IN = 25.4
step = 0.0125 * IN; space = 0.150 * IN; d0, d9 = 0.3187 * IN, 0.2062 * IN
print(f"depth step {step:.4f} mm, cut spacing {space:.3f} mm, depth 0 {d0:.3f} mm .. depth 9 {d9:.3f} mm (range {d0-d9:.3f} mm)")
print(f"check 9 steps: {9*step:.4f} mm")
print(f"5 pins x 10 depths: theoretical {10**5:,} cut patterns; 6 pins: {10**6:,}")
print(f"one step = {step:.3f} mm = {step/0.1:.1f} sheets of 0.1 mm printer paper; human hair ~0.07 mm -> {step/0.07:.1f} hairs")
RIGHT = [3, 6, 2, 7, 4]; WRONG = [3, 6, 1, 7, 4]
print("right key", RIGHT, "wrong key", WRONG, "-> cut 3 one step shallower: key pin", f"{step:.3f} mm too high, crosses the shear line")
