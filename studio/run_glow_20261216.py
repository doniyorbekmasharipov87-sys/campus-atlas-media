import sys
sys.path.insert(0, "/home/claude/campus-atlas-media/studio")
from t_glow import make
which = sys.argv[1]
if which == "harmo":
    ev = {"build": 2.3, "nudge": 11.3}
    title = lambda t: ["Two swings", "drew THIS?"] if t < 11.7 else ["Nudge the ratio…", "it TURNS"]
    print(make("harmo", "v_harmo.wav", "w_harmo.json", "harmo.mp4", title, ev, (255, 200, 60), "."))
else:
    ev = {"dots": 2.8, "connect": 4.8, "cardioid": 13.5, "triple": 14.6}
    title = lambda t: ["×2 on a circle", "makes a HEART?"] if t < 15.0 else ["×3 makes", "a NEPHROID"]
    print(make("cardio", "v_cardio.wav", "w_cardio.json", "cardio.mp4", title, ev, (255, 90, 170), "."))
