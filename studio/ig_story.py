"""Instagram Story version (stories take videos up to 60 s): first CUT seconds of the 9:16 Reel + a 2.5 s card.
Usage: python3 studio/ig_story.py <reel.mp4> <cut_seconds> <out.mp4>
Shorts of 60 s or less are posted as stories unchanged; this is only for longer videos."""
import subprocess, sys
SRC, CUT, OUT = sys.argv[1], float(sys.argv[2]), sys.argv[3]
F = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
fc = (f"[0:v]trim=0:{CUT},setpts=PTS-STARTPTS,fade=t=out:st={CUT-0.4}:d=0.4[v0];"
      f"[0:a]atrim=0:{CUT},asetpts=PTS-STARTPTS,afade=t=out:st={CUT-0.4}:d=0.4[a0];"
      "color=c=0x05070A:s=1080x1920:r=60:d=2.5,"
      f"drawtext=fontfile={F}:text='THE FULL ANSWER':fontsize=84:fontcolor=white:x=(w-tw)/2:y=820,"
      f"drawtext=fontfile={F}:text='is in our latest Reel':fontsize=56:fontcolor=0x00E5FF:x=(w-tw)/2:y=940,"
      "fade=t=in:st=0:d=0.3,format=yuv420p[v1];"
      "anullsrc=r=48000:cl=stereo,atrim=0:2.5[a1];"
      "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", SRC, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "18", "-r", "60", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", OUT], check=True)
print("done", OUT)
