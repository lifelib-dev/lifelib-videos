"""The narration: records lines.json with the Kokoro voice and times every word.

record(folder, about) writes voice/<line>-<hash>.wav for each line that is new or has changed, and voice.json with
what was said and when each word starts. scenes.py cuts its scenes on those times. The recordings stay out of git:
the same text and voice model give the same sound, so they are made again where they are missing.
"""

import hashlib
import json
import subprocess
import urllib.request
from pathlib import Path

VOICE = "af_heart"
END = ",.:;!?"

# Words that the voice would misread, and the phonemes to say instead. A video adds its own under [say] in video.toml.
SAY = {
    "modelx": "mˈɑːdəl ˈɛks",  # "model X"
    "uslib": "jˌuːˈɛslˌɪb",  # "U S lib"
    "cython": "sˈaɪθɑːn",  # with a long i
    "IFRS": "ˌaɪˌɛfˌɑːɹˈɛs",  # letter by letter, not "ifrz"
}
# Phonemes to put right wherever they turn up, as {wrong: right}. A video adds its own under [fix] in video.toml.
# Most are words that are spelled alike and said in two ways, where the phonemizer picks the wrong one.
FIX = {
    "dˈeɪɾɚ ɹ": "dˈeɪɾə ɹ",  # "Data reads", with no r between the two words
    "ˈɑːpʃən ɐ ": "ˈɑːpʃən ˈeɪ ",  # "option A", the letter and not the article
    "pɹˈɑːdʒɛkts": "pɹədʒˈɛkts",  # "projects", the verb; no video uses the noun
    "jˈuːs ɪt tə": "jˈuːz ɪt tə",  # "use it to", the verb
    "ˈoʊnɚ lˈaɪvz": "ˈoʊnɚ lˈɪvz",  # "live" and "lives", the verbs: after "owner",
    "pˈɜːsən lˈaɪvz": "pˈɜːsən lˈɪvz",  # after "person",
    "wˌʌn lˈaɪvz": "wˌʌn lˈɪvz",  # after "one",
    "ˈʌðɚz lˈaɪv": "ˈʌðɚz lˈɪv",  # after "others",
    "pˈiːpəl lˈaɪv": "pˈiːpəl lˈɪv",  # and after "people"
    "kˈæʃ ɹᵻfˈʌnd": "kˈæʃ ɹˈiːfʌnd",  # "refund", the noun: after "cash",
    "ɪnstˈɔːlmənt ɹᵻfˈʌnd": "ɪnstˈɔːlmənt ɹˈiːfʌnd",  # and after "installment"
    "ɹˈiːlə": "ɹˈaɪlə",  # RILA, "RYE-la"
    "skˈoʊlz": "ʃˈoʊlz",  # Scholes, "shoals"
    "ɐnˈuːɪtənt": "ɐnjˈuːɪtənt",  # "annuitant", to match "annuity", which is read "uh-NYOO-ity"
}

MODEL = Path(__file__).parent.parent / "kokoro"
RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = {
    "kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}


def wav_path(folder, name, phonemes):
    """the recording of a line; its name changes with what is said"""
    return Path(folder) / "voice" / f"{name}-{hashlib.sha256((VOICE + phonemes).encode()).hexdigest()[:8]}.wav"


def fetch():
    """the voice model, 350 MB, downloaded on first use"""
    MODEL.mkdir(exist_ok=True)
    for name, sha in FILES.items():
        if (MODEL / name).exists():
            continue
        print(f"downloading {name} to {MODEL}", flush=True)
        tmp = MODEL / (name + ".part")
        urllib.request.urlretrieve(RELEASE + name, tmp)
        with open(tmp, "rb") as f:
            got = hashlib.file_digest(f, "sha256").hexdigest()
        if got != sha:
            raise SystemExit(f"{name} is not the file these videos were made with: its SHA-256 is {got}")
        tmp.replace(MODEL / name)


def timed_model():
    """A copy of the released model that also reports how long each phoneme lasts.

    The duration predictor is already in the graph; this only names its result as an
    output, which kokoro-onnx then uses for timestamps. The audio is unchanged.
    """
    dst = MODEL / "kokoro-v1.0.timed.onnx"
    if dst.exists():
        return dst
    import onnx
    from onnx import TensorProto, helper

    m = onnx.load(MODEL / "kokoro-v1.0.onnx")
    g = m.graph
    rounds = [n for n in g.node if n.op_type == "Round"]
    assert len(rounds) == 1, "expected exactly one Round node, the duration predictor's"
    end = rounds[0].output[0]
    for op in ("Clip", "Cast"):  # frames per token: round, at least 1, as integers
        nxt = [n for n in g.node if n.op_type == op and end in n.input]
        assert len(nxt) == 1, f"expected one {op} after the duration predictor"
        end = nxt[0].output[0]
    g.node.append(helper.make_node("Identity", [end], ["duration"], name="duration_out"))
    g.output.append(helper.make_tensor_value_info("duration", TensorProto.INT64, None))
    onnx.save(m, dst)
    return dst


class Reader:
    """Turns text into phonemes, with the corrections of videokit and of the video itself (video.toml)."""

    def __init__(self, about):
        from kokoro_onnx.tokenizer import Tokenizer

        self.tokenizer = Tokenizer()
        self.say = SAY | about.get("say", {})
        self.fix = FIX | about.get("fix", {})
        self.seen = {}

    def __call__(self, text):
        if text not in self.seen:
            ph = " ".join(self.tokenizer.phonemize(text, "en-us").split())
            for word, say in self.say.items():
                if word in text and say not in ph:
                    wrong = self.tokenizer.phonemize(word, "en-us")
                    assert wrong in ph, f"{word}: expected {wrong!r} in {ph!r}"
                    ph = ph.replace(wrong, say)
            for wrong, say in self.fix.items():
                ph = ph.replace(wrong, say)
            self.seen[text] = ph
        return self.seen[text]


def words(s):
    """(offset, word) for every space-separated word of s"""
    out, i = [], 0
    for w in s.split(" "):
        if w:
            out.append((i, w))
        i += len(w) + 1
    return out


def clauses(ws):
    """Group words into clauses, each ending on a word that ends in punctuation"""
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if w[1][-1] in END:
            out.append(cur)
            cur = []
    return out + ([cur] if cur else [])


def word_times(read, text, ph, spoken):
    """[offset in text, seconds, exact] for each word of the text.

    Text and phonemes share their punctuation, so they are matched clause by clause. Inside a
    clause the words are counted off one by one ("2018" is three spoken words). Where the
    phonemizer has merged words and the counts differ, the clause's words are spread by position.
    """
    start = lambda w: spoken[w[0]].start
    end = lambda w: spoken[w[0] + len(w[1]) - 1].end
    tc, pc = clauses(words(text)), clauses(words(ph))
    if len(tc) != len(pc):
        tc, pc = [sum(tc, [])], [sum(pc, [])]
    out = []
    for t, p in zip(tc, pc):
        n = [len(read(w.strip(END)).split()) for _, w in t]
        if sum(n) == len(p):
            i = 0
            for (o, _), c in zip(t, n):
                out.append([o, round(start(p[i]), 3), True])
                i += c
        else:
            a, b, o0 = start(p[0]), end(p[-1]), t[0][0]
            span = t[-1][0] + len(t[-1][1]) - o0
            out += [[o, round(a + (b - a) * (o - o0) / span, 3), False] for o, _ in t]
    return out


def record(folder, about):
    """Record the lines that are new or have changed, and return their names."""
    import soundfile as sf

    lines = json.loads((folder / "lines.json").read_text(encoding="utf-8"))
    dst = folder / "voice.json"
    old = json.loads(dst.read_text(encoding="utf-8")) if dst.exists() else {}
    read = Reader(about)
    new, done, kokoro = {}, [], None
    for name, text in lines:
        ph = read(text)
        wav = wav_path(folder, name, ph)
        was = old.get(name, {})
        if wav.exists() and (was.get("text"), was.get("phonemes")) == (text, ph):
            new[name] = was
            continue
        if kokoro is None:
            from kokoro_onnx import Kokoro

            fetch()
            kokoro = Kokoro(str(timed_model()), str(MODEL / "voices-v1.0.bin"))
            wav.parent.mkdir(exist_ok=True)
        audio, sr, spoken = kokoro.create_timed(
            ph, voice=VOICE, speed=1.0, is_phonemes=True, sentence_pause=0, clause_pause=0
        )
        assert "".join(t.phoneme for t in spoken) == ph, "timings do not line up with the phonemes"
        sf.write(wav, audio, sr)
        new[name] = dict(text=text, phonemes=ph, dur=len(audio) / sr, words=word_times(read, text, ph, spoken))
        done.append(name)
        print(f"{name:11s}{len(audio) / sr:6.2f}s  {ph}", flush=True)
    if new != old:
        dst.write_text(
            "{\n"
            + ",\n".join(f"{json.dumps(n)}: {json.dumps(v, ensure_ascii=False)}" for n, v in new.items())
            + "\n}\n",
            encoding="utf-8",
            newline="\n",
        )
    return done


def hear(folder, names=()):
    """Print each line beside what a speech recognizer hears, to catch words that the voice misreads.

    It can't tell apart words that are spelled alike, such as the two readings of "live": for those, read the
    phonemes in voice.json.
    """
    import numpy as np
    from faster_whisper import WhisperModel

    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    for name, line in json.loads((folder / "voice.json").read_text(encoding="utf-8")).items():
        if names and name not in names:
            continue
        wav = wav_path(folder, name, line["phonemes"])
        sound = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(wav), "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
            capture_output=True,
            check=True,
        ).stdout
        heard = " ".join(
            s.text.strip() for s in model.transcribe(np.frombuffer(sound, np.float32), beam_size=3, language="en")[0]
        )
        print(f"{name}\n  text   {line['text']}\n  heard  {heard}", flush=True)
