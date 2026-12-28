"""ClipCraft: turn a text script into a narrated, captioned vertical video."""
import argparse, subprocess, tempfile
from pathlib import Path

import imageio_ffmpeg
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BG, WHITE, RED = (10, 16, 40), (255, 255, 255), (235, 40, 50)
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def caption(line, path):
    """Draw one caption. Words wrapped in *stars* are red."""
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=90)
    rows, row, width, red = [], [], 0, False
    for raw in line.split():
        red = red or raw.startswith("*")
        word = raw.replace("*", "") + " "
        w = draw.textlength(word, font=font)
        if row and width + w > W - 140:
            rows.append((row, width))
            row, width = [], 0
        row.append((word, RED if red else WHITE, w))
        width += w
        if "*" in raw[1:]:
            red = False
    rows.append((row, width))
    y = (H - len(rows) * 120) / 2
    for words, total in rows:
        x = (W - total) / 2
        for word, color, w in words:
            draw.text((x, y), word, font=font, fill=color)
            x += w
        y += 120
    img.save(path)


def run(*args):
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", *args], check=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("script", help="text file, one caption per line")
    p.add_argument("-o", "--output", default="video.mp4")
    p.add_argument("--silent", action="store_true", help="skip the voice (works offline)")
    a = p.parse_args()
    lines = [l.strip() for l in Path(a.script).read_text(encoding="utf-8").splitlines() if l.strip()]
    if not lines:
        raise SystemExit("The script file is empty.")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        clips = []
        for i, line in enumerate(lines):
            png, mp3, mp4 = tmp / f"{i}.png", tmp / f"{i}.mp3", tmp / f"{i}.mp4"
            caption(line, png)
            if a.silent:
                audio = ["-f", "lavfi", "-t", "2.5", "-i", "anullsrc=r=44100:cl=mono"]
            else:
                gTTS(line.replace("*", "")).save(str(mp3))
                audio = ["-i", str(mp3)]
            run("-loop", "1", "-framerate", "30", "-i", str(png), *audio,
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100",
                "-ac", "1", "-shortest", str(mp4))
            clips.append(mp4)
        listing = tmp / "list.txt"
        listing.write_text("".join(f"file '{c.as_posix()}'\n" for c in clips))
        run("-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", a.output)
    print("Saved", a.output)


if __name__ == "__main__":
    main()
