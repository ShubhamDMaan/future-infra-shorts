"""Weekly long-form compilation (counts toward watch hours, unlike Shorts-feed views).

Usage: python compile.py out.mp4 a.mp4 b.mp4 ...
Puts each vertical Short centred on a 1920x1080 frame over a blurred, darkened copy of itself,
joins them in order, and prints YouTube chapter timestamps for the description.
"""
import subprocess, sys, json, os

out, clips = sys.argv[1], sys.argv[2:]
work = out + ".parts"
os.makedirs(work, exist_ok=True)
parts, t, chapters = [], 0.0, []
for i, c in enumerate(clips):
    p = os.path.join(work, f"p{i:02d}.mp4")
    vf = ("[0:v]split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
          "boxblur=30:3,eq=brightness=-0.25[bg];[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0,fps=30,format=yuv420p")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", c, "-filter_complex", vf,
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
                           "-ar", "44100", "-ac", "2", p + ".tmp.mp4"])
    os.replace(p + ".tmp.mp4", p)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", p]).decode().strip())
    chapters.append((t, os.path.basename(c)))
    t += d
    parts.append(p)
lst = os.path.join(work, "list.txt")
with open(lst, "w") as f:
    for p in parts:
        f.write(f"file '{os.path.abspath(p)}'\n")
subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                       "-c", "copy", "-movflags", "+faststart", out + ".tmp.mp4"])
os.replace(out + ".tmp.mp4", out)
for s, name in chapters:
    print(f"{int(s // 60)}:{int(s % 60):02d} {name}")
print(f"total {t / 60:.1f} min")
