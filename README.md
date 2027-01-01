# lifelib-videos

The scripts behind the [lifelib](https://lifelib.io) videos.

- `uslib/`: an explainer for each product of lifelib's US library, showing the product, its model and the results
- `jplib/`: the same for each product of lifelib's Japanese library, also in English
- `uklib/`: the same for each product of lifelib's UK library
- `krlib/`: the same for each product of lifelib's Korean library, also in English
- `delib/`: the same for each product of lifelib's German library, also in English
- `promo/`: a look back at lifelib and one at modelx, and the first promo clip

Every video is drawn frame by frame in Python, with figures from the lifelib model that it explains, and is read by a
synthetic voice. When a model or the wording changes, the video can be made again. The finished videos are not kept in
this repository.

## Set up

You need Python 3.12 or later and [ffmpeg](https://ffmpeg.org).

    pip install -r requirements.txt

On Linux without a desktop, the drawing library also needs `apt install libegl1 libgl1 libgles2`. The voice model,
[Kokoro](https://github.com/thewh1teagle/kokoro-onnx), is downloaded into `kokoro/` on first use (350 MB).

## Update a video

After a new lifelib release:

    pip install -U lifelib
    python make.py list                      # which models have changed since their video was made
    python make.py data uslib/term_life      # run the model, and write its figures to data.json
    python make.py still uslib/term_life     # draw every scene into out/still.png, to look it over
    python make.py build uslib/term_life     # make out/uslib/term_life.mp4 and its thumbnail, term_life.png

To use a clone of lifelib in place of the installed release, add `--lifelib PATH` to `list` and `data`.

Charts and most numbers on screen follow `data.json`. Numbers that the narrator says do not, and neither do a few labels
typed into `scenes.py`, so read both again when the figures change.

To change the narration, edit `lines.json` and build again: only the lines that changed are recorded. Scenes are timed on
what the narrator says. `at("model", "Data reads")`, for example, is the moment these words come up in the line `model`,
so a phrase named in `scenes.py` has to change there too. `python make.py hear uslib/term_life` prints what a speech
recognizer makes of each line, to catch words that the voice misreads (`pip install faster-whisper`).

## Publish a video

lifelib's documentation plays the videos from `https://videos.lifelib.io`. That is a Cloudflare R2 bucket named
`lifelib-videos`, and it holds the contents of `out/`: `out/uslib/term_life.mp4` is served as
`https://videos.lifelib.io/uslib/term_life.mp4`. To replace a video, upload its new MP4 and PNG under the same names. The
documentation needs no change.

Cloudflare can go on serving the old files for up to two hours. To replace them at once, purge their addresses in the
Cloudflare dashboard, under Caching > Configuration > Custom Purge > URL. A browser that has already loaded the old video
can keep it for a few hours more.

## What is in a video's folder

| File | Purpose |
|---|---|
| `video.toml` | the title, the model, notes, and how to say the words that the voice misreads |
| `lines.json` | the narration, as a name and a text for each line |
| `data.py` | runs the model and picks the figures |
| `scenes.py` | what is on screen: `s_model` draws the scene of the line `model`, and a line without a function continues the scene before it |
| `thumb.py` | draws the thumbnail |

`make.py` writes the other files: `data.json` with the figures and the versions of lifelib and modelx that gave them,
`voice.json` with the time of every spoken word, and `narration_script.md`, the narration laid out for reading and
commenting.

`videokit/` holds what the videos share: the palette, fonts and shapes (`draw.py`), timing and rendering (`film.py`), the
voice and its corrections (`voice.py`), and the check of which lifelib the figures come from (`source.py`). A change there
reaches every video the next time it is built.

To add a video, copy the folder of a similar product and start from its `video.toml` and `lines.json`. The player on a
product's page is set up in [lifelib-products](https://github.com/lifelib-dev/lifelib-products), in
`tools/gen_scaffolding.py`.

The promo clip is older than `videokit` and has [its own steps](promo/lifelib_promo/README.md).

## License

The code is under the [MIT License](LICENSE.txt), like lifelib. The fonts in `videokit/fonts`, Inter and JetBrains Mono,
are under the [SIL Open Font License](videokit/fonts/OFL.txt). The world map in the lifelib look back is from
[Natural Earth](https://www.naturalearthdata.com), in the public domain.
