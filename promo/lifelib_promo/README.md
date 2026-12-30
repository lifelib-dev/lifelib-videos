# lifelib promo clip

The first clip. It was made before `videokit`, so it has scripts of its own and draws with Pillow. It runs on Linux
with the fonts of the packages `fonts-inter`, `fonts-jetbrains-mono` and `fonts-dejavu-core`.

Run from this folder:

    python narr.py af_heart                      # records lines.json as n_0.wav to n_6.wav
    python plan.py                               # works out where the picture waits for the voice
    python promo.py silent.mp4                   # draws the clip
    python mix.py silent.mp4 lifelib_promo.mp4   # lays the narration over it

`python promo.py still.png 12` draws a single moment, 12 seconds into the clip as it runs without the waits.
