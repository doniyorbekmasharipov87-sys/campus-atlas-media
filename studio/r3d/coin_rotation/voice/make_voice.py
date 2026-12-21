import subprocess,json,os
S=dict(a="One lap around a gear three times bigger. How many turns: three, or four?",
b="Watch the arrow.",
c="But unroll the rim: it's only three turns long.",
d="Now bend it back into a circle. The lap itself adds one more.",
e="The nineteen eighty-two S.A.T. got this wrong!",
f="Even Earth does it. Three hundred sixty-five days, but three hundred sixty-six spins.",
g="Thank you for watching! A like and a subscribe truly helps us.")
for k,t in S.items():
    open(k+'/t.txt','w').write(t); subprocess.run(['python3','/home/claude/campus-atlas-media/studio/edge_words.py',k+'/t.txt',k,'en-US-AndrewNeural','+12%' if k=='g' else '+10%'],check=True,stdout=-3)
    w=json.load(open(k+'/w.json'))['words']; print(k,round(w[-1]['end'],2),[(x['text'],round(x['start'],2)) for x in w])
