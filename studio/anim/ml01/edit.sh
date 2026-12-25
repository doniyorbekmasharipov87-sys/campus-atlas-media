set -e
D=$(cd "$(dirname "$0")" && pwd); C=$D/clips; F=$(fc-match -f '%{file}' 'DejaVu Sans:bold')
Tt="drawtext=fontfile=$F:fontcolor=0xFFE14A:borderw=9:bordercolor=black:x=(w-tw)/2"
# levels: each clip's own sound normalised, music bed underneath, ducked by the effects
ffmpeg -v error -y -i $C/K1.mp4 -i $C/K2.mp4 -i $C/K3.mp4 -i $C/K4.mp4 -i $C/K5.mp4 -i $C/music.mp3 -filter_complex "
[0:v]trim=0:3,setpts=PTS-STARTPTS[v0];[1:v]trim=0:5,setpts=PTS-STARTPTS[v1];[2:v]trim=0:7,setpts=PTS-STARTPTS[v2];[3:v]trim=0:8,setpts=PTS-STARTPTS[v3];[4:v]trim=0:5,setpts=PTS-STARTPTS[v4];
[v0][v1][v2][v3][v4]concat=n=5:v=1:a=0,scale=1080:1920:flags=lanczos,fps=24,$Tt:fontsize=112:y=h*0.73:text='Kit aksirdi!':enable='between(t,0,1.8)'[v];
[0:a]atrim=0:3,asetpts=PTS-STARTPTS,afade=t=out:st=2.92:d=0.08[a0];[1:a]atrim=0:5,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=4.92:d=0.08[a1];[2:a]atrim=0:7,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=6.92:d=0.08[a2];[3:a]atrim=0:8,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=7.92:d=0.08[a3];[4:a]atrim=0:5,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=4.7:d=0.3[a4];
[a0][a1][a2][a3][a4]concat=n=5:v=0:a=1,aresample=48000,loudnorm=I=-16:TP=-2,aresample=48000,asplit[s1][s2];
[5:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:28,apad=whole_dur=28,loudnorm=I=-24:TP=-3,aresample=48000,afade=t=out:st=26.8:d=1.2[m];
[m][s2]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[md];
[s1][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000[a]" -map '[v]' -map '[a]' -t 28 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart $D/ML01_draft_1080x1920.mp4
