# ClipCraft
Turn a text script into a narrated, captioned vertical video. Early stage.

## Run
    pip install -r requirements.txt
    python clipcraft.py script.txt -o video.mp4

One caption per line in the script. Wrap words in *stars* to make them red.
The voice uses Google's text-to-speech through gTTS, so it needs internet.
Use --silent to test without it.
