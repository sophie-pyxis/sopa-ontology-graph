"""A script in plain text -> an episode a page can play, in open neural voices.

  python3 episode.py record script.md site/ep/2026-12-30 --id 2026-12-30 --title "Title" [--say say.json] [--min 85] [--max 95] [--count]
  python3 episode.py add site/index.html --after "h1" [--lang pt-BR]      puts the player in the page
  python3 episode.py index site                                           lists every episode, newest first
  python3 episode.py sign site 2026-12-30                                 remembers what each figure said on the day
  python3 episode.py check site 2026-12-30                                fails when a figure changed after the recording

Script: '# id | title | voice' opens a part; '@ #figure' ties what follows to a figure of the page; 'voice> text' changes the voice
for one paragraph; [[...]] is read in the second language; '{{pause:8}}' leaves silence to think or repeat.
Speech, on this computer: Kokoro (Apache 2.0, best British English) and Supertonic 3 (OpenRAIL-M, 31 languages, best Portuguese).
A voice is a Kokoro blend [["bf_emma", 1]] or a Supertonic speaker {"supertonic": 3}. The first run downloads what the say file uses:
about 350 MB for Kokoro, about 500 MB for Supertonic (the full model).
'sign' and 'check' need Playwright. ffmpeg must be installed."""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
NPM = "https://registry.npmjs.org/@3sln/"
PACKS = ["donki-lle-voice-multi", "donki-lle-voice-multi-2", "donki-lle-voice-multi-3"]
HF = "https://huggingface.co/Supertone/supertonic-3/resolve/main/onnx/"
FULL = {"vector_estimator.onnx": 256534781, "vocoder.onnx": 101424195}  # the npm copies of these two are 8-bit
SR = 44100  # the rate of the Supertonic voices; Kokoro speaks at 24 kHz and is brought up to it
# A voice is a blend of open voices. Change them in the say file: {"voices": {...}, "main": "pt-br", "second": "en-gb", ...}
SAY = {"main": "en-gb", "second": "pt-br",
       "voices": {"host": [["bf_emma", 1]], "guest": [["bf_isabella", 1]], "other": [["bm_george", 1]], "second": [["pf_dora", 1]]},
       "speed": {"main": 0.9, "second": 0.87},
       "replace": [],            # [[regular expression, text]], applied before reading, main language
       "respell": {},            # Supertonic: how a foreign word is written so that it sounds right: {"merge": "mârge"}
       "keep": []}               # Kokoro: words of the second language inside a sentence of the main one: ["merge", "release"]
SUPER = lambda voice: isinstance(voice, dict)
SPLIT = re.compile(r'([.!?…]["”)]*) (?=["“(]*[A-ZÀ-Ú0-9])')
ABBR = re.compile(r"(?:\b(?:e\.g|i\.e|etc|Dr|Mr|Mrs|Ms|vs|Sr|Sra|No|p)|\b[A-Z])\.$")


def sentences(t):
    out, rest = [], ""
    for p in SPLIT.sub(r"\1\n", t).split("\n"):
        rest = f"{rest} {p}".strip()
        if not ABBR.search(rest):
            out.append(rest)
            rest = ""
    return out + ([rest] if rest else [])


def read(path, say):
    parts, ref, voice = [], "", "host"
    names = "|".join(map(re.escape, say["voices"]))
    for block in re.split(r"\n\s*\n", open(path, encoding="utf-8").read()):
        for line in block.strip().split("\n") if block.lstrip().startswith(("#", "@")) else [" ".join(block.split())]:
            line = line.strip()
            if not line or line.startswith("%"):
                continue
            if line.startswith("# "):
                i, title, *v = [x.strip() for x in line[2:].split("|")]
                voice, ref = (v[0] if v else "host"), ""
                parts.append({"id": i, "t": title, "items": []})
                continue
            if line.startswith("@"):
                ref = line[1:].strip()
                continue
            assert parts, "the script starts with a part: # id | title | voice"
            items = parts[-1]["items"]
            m = re.fullmatch(r"\{\{pause:([\d.]+)\}\}", line)
            if m:
                items.append({"t": "", "gap": float(m[1])})
                continue
            m = re.match(rf"^({names})> (.*)", line)
            who, line = (m[1], m[2]) if m else (voice, line)
            first = True
            if SUPER(say["voices"][who]):  # up to three foreign words stay inside the sentence: changing language there leaves a gap
                line = re.sub(r"\[\[([^\]]+)\]\]", lambda m: m[1] if len(m[1].split()) <= 3 and m[0] != line else m[0], line)
            for seg in re.split(r"(\[\[.+?\]\])", line):
                two = seg.startswith("[[")
                for s in sentences(seg.strip("[]") if two else seg.strip()):
                    if re.search(r"\w", s):
                        gap = .95 if first else .75 if items and items[-1]["t"].endswith("?") else .16
                        items.append({"t": s, "l": "second" if two else "main", "v": "second" if two else who, "ref": ref, "gap": gap})
                        first = False
    return parts


def spoken(it, say):
    """The text as Supertonic receives it. A changed respelling changes the key: only the sentences it touches are recorded again."""
    t = it["t"]
    if it["l"] == "main":
        for a, b in say["replace"]:
            t = re.sub(a, b, t)
        words = {k.lower(): v for k, v in say["respell"].items()}
        if words:
            t = re.sub(r"(?<!\w)(" + "|".join(sorted(map(re.escape, words), key=len, reverse=True)) + r")(?!\w)", lambda m: words[m[0].lower()], t, flags=re.I)
    return t


def key(it, say):
    lang = say[it["l"]]
    if SUPER(say["voices"][it["v"]]):
        return hashlib.sha1(json.dumps(["supertonic44", lang, say["voices"][it["v"]], say["speed"][it["l"]], spoken(it, say)], ensure_ascii=False).encode()).hexdigest()[:20]
    rules = [say["replace"], say["keep"]] if it["l"] == "main" else []
    return hashlib.sha1(json.dumps([lang, say["voices"][it["v"]], say["speed"][it["l"]], it["t"], rules, SR], ensure_ascii=False).encode()).hexdigest()[:20]


def supertonic(cache):
    """The voice files, from the public npm registry; the size of each one is checked."""
    import base64
    import io
    import tarfile
    import urllib.request
    dst = os.path.join(cache, "supertonic")
    if os.path.exists(os.path.join(dst, "ok")):
        return
    os.makedirs(dst, exist_ok=True)
    got = {}
    for p in PACKS:
        with tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen(f"{NPM}{p}/-/{p}-0.1.1.tgz").read())) as t:
            for m in t.getmembers():
                if m.isfile():
                    got[f"{p}/{m.name.split('/', 1)[1]}"] = t.extractfile(m).read().decode()
    v = got[PACKS[0] + "/voice.js"]
    for n, f in json.loads(v[v.index("export default") + 14:].strip().rstrip(";"))["files"].items():
        chunks = [got[re.sub(r"^@3sln/(.+?)@[\d.]+/", r"\1/", q)] for q in f["parts"]]
        b = b"".join(base64.b64decode(x[x.index('"') + 1:x.rindex('"')]) for x in chunks)
        if len(b) != f["size"]:
            sys.exit("voice file incomplete: " + n)
        with open(os.path.join(dst, os.path.basename(n)), "wb") as o:
            o.write(b)
    for f, size in FULL.items():
        q = os.path.join(dst, f)
        if subprocess.run(["curl", "-fsSL", "-o", q + ".part", HF + f]).returncode or os.path.getsize(q + ".part") != size:
            print("full model not reached, the 8-bit copy is used:", f)
            continue
        os.replace(q + ".part", q)
    open(os.path.join(dst, "ok"), "w").close()


def install(cache, kokoro=True, super3=False):
    os.makedirs(os.path.join(cache, "clips"), exist_ok=True)
    py = os.path.join(cache, "venv", "Scripts" if os.name == "nt" else "bin", "python")
    if not os.path.exists(py):
        subprocess.check_call([sys.executable, "-m", "venv", os.path.join(cache, "venv")])
    need = [("numpy", ["numpy"])] + ([("kokoro_onnx", ["kokoro-onnx", "openvino"])] if kokoro else []) + ([("sherpa_onnx", ["sherpa-onnx"])] if super3 else [])
    for mod, pk in need:
        if subprocess.run([py, "-c", "import " + mod], capture_output=True).returncode:
            subprocess.check_call([py, "-m", "pip", "install", "-q", *pk])
    if super3:
        supertonic(cache)
        sys.path.insert(0, HERE)
        import neural_engine
        if neural_engine.available():
            if subprocess.run([py, "-c", "import coremltools"], capture_output=True).returncode:
                subprocess.call([py, "-m", "pip", "install", "-q", "coremltools", "onnxruntime"])
            try:
                neural_engine.download(cache)
            except Exception as e:  # slower, same result
                print("Neural Engine files not reached, the CPU does the work:", str(e)[:100])
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin") if kokoro else ():
        p = os.path.join(cache, f)
        if not os.path.exists(p):
            subprocess.check_call(["curl", "-fsSL", "-o", p + ".part", REL + f])
            os.replace(p + ".part", p)
    return py


def rate(a, hz):
    """To the rate of the episode."""
    import numpy as np
    if hz == SR:
        return a
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(hz), "-ac", "1", "-i", "-", "-f", "f32le", "-ar", str(SR), "-"], input=np.asarray(a, "float32").tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, "float32").copy()


def finish(s):
    """Every sentence leaves with the same loudness, its whole last word and no click at the cut."""
    import numpy as np
    w = SR // 100
    e = np.array([np.sqrt((s[i:i + w] ** 2).mean()) for i in range(0, max(1, len(s) - w), w)])
    loud = np.flatnonzero(e > max(.004, e.max() * .02))
    if len(loud):
        s = s[max(0, loud[0] * w - SR * 30 // 1000):(loud[-1] + 1) * w + SR * 70 // 1000].copy()
        v = e[e > e.max() * .12]
        s = s * min(.105 / np.sqrt((v ** 2).mean()), 6)
    x = np.abs(s)
    s = np.where(x > .7, np.sign(s) * (.7 + .22 * np.tanh((x - .7) / .22)), s)
    k = min(SR // 125, len(s) // 4)
    if k:
        s[:k] *= np.linspace(0, 1, k)
        s[-k:] *= np.linspace(1, 0, k)
    return s


def kokoro_voice(cache, say):
    import onnxruntime as ort
    from kokoro_onnx import Kokoro
    model = os.path.join(cache, "kokoro-v1.0.onnx")
    plain = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
    session = plain
    try:  # OpenVINO runs the same model about twice as fast on an ordinary processor
        import openvino as ov
        core = ov.Core()
        compiled = core.compile_model(core.read_model(model), "CPU", {"PERFORMANCE_HINT": "LATENCY", "CPU_RUNTIME_CACHE_CAPACITY": "0"})

        class Fast:
            def __getattr__(self, n):
                return getattr(plain, n)

            def run(self, _, x):
                r = compiled(x)
                return [r[o] for o in compiled.outputs]
        session = Fast()
    except Exception as e:  # the plain engine still works
        print("OpenVINO not used:", str(e)[:100])
    k = Kokoro.from_session(session, os.path.join(cache, "voices-v1.0.bin"))
    style = {n: sum(k.get_voice_style(v) * w for v, w in mix) for n, mix in say["voices"].items() if not SUPER(mix)}
    kept = re.compile(r"(?<!\w)(" + "|".join(sorted(map(re.escape, say["keep"]), key=len, reverse=True)) + r")(?!\w)") if say["keep"] else None

    def phonemes(it):
        t = it["t"]
        if it["l"] == "second":
            return k.tokenizer.phonemize(t, say["second"])
        for a, b in say["replace"]:
            t = re.sub(a, b, t)
        if not kept:
            return k.tokenizer.phonemize(t, say["main"])
        out = ""
        for n, seg in enumerate(kept.split(t)):
            if not re.search(r"\w", seg):
                out += seg
                continue
            lead, tail = seg[:1] == " ", seg[-1:] == " "
            out += (" " if lead else "") + k.tokenizer.phonemize(seg.strip(), say["second" if n % 2 else "main"]).strip() + (" " if tail else "")
        return out
    return lambda it: rate(*k.create(phonemes(it), voice=style[it["v"]], speed=say["speed"][it["l"]], is_phonemes=True))


def super_voice(cache, say):
    """The Neural Engine of an Apple chip when it is there, the CPU otherwise. Same model, same voice."""
    sys.path.insert(0, HERE)
    import neural_engine
    fast = slow = None
    if neural_engine.available() and os.path.isdir(os.path.join(cache, "ane")):
        try:
            fast = neural_engine.Voice(cache)
        except Exception as e:
            print("Neural Engine not used:", str(e)[:100])

    def say_it(it):
        nonlocal slow
        v = say["voices"][it["v"]]
        if fast and "steps" not in v:
            try:
                return rate(fast.say(spoken(it, say), v["supertonic"], say[it["l"]][:2], say["speed"][it["l"]]), fast.hz)
            except neural_engine.TooLong:
                pass
        slow = slow or cpu_voice(cache, say)
        return slow(it)
    return say_it


def cpu_voice(cache, say):
    import numpy as np
    import sherpa_onnx as sh
    f = lambda n: os.path.join(cache, "supertonic", n)
    tts = sh.OfflineTts(sh.OfflineTtsConfig(model=sh.OfflineTtsModelConfig(num_threads=max(1, min(4, os.cpu_count() or 1)), supertonic=sh.OfflineTtsSupertonicModelConfig(
        duration_predictor=f("duration_predictor.onnx"), text_encoder=f("text_encoder.onnx"), vector_estimator=f("vector_estimator.onnx"), vocoder=f("vocoder.onnx"),
        tts_json=f("tts.json"), unicode_indexer=f("unicode_indexer.bin"), voice_style=f("voice.bin")))))

    def say_it(it):
        c = sh.GenerationConfig()
        v = say["voices"][it["v"]]
        c.sid, c.num_steps, c.speed, c.extra = v["supertonic"], v.get("steps", 24), say["speed"][it["l"]], {"lang": say[it["l"]][:2]}
        r = tts.generate(spoken(it, say), c)
        return rate(np.array(r.samples, "float32"), r.sample_rate)
    return say_it


def worker(cache, job):
    """Runs inside the recorder's own environment."""
    import numpy as np
    say, items = json.load(open(job, encoding="utf-8"))
    engine = {}
    items.sort(key=lambda i: (i["l"], len(i["t"])))  # one length after another is faster
    for it in items:
        f = os.path.join(cache, "clips", key(it, say) + ".npy")
        two = SUPER(say["voices"][it["v"]])
        if two not in engine:
            engine[two] = (super_voice if two else kokoro_voice)(cache, say)
        s = engine[two](it)
        np.save(f + ".tmp.npy", (finish(s) * 32000).astype("int16"))
        os.replace(f + ".tmp.npy", f)


def record(a):
    say = {**SAY, **(json.load(open(a.say, encoding="utf-8")) if a.say else {})}
    parts = read(a.script, say)
    said = [i for p in parts for i in p["items"] if i["t"]]
    words = sum(len(i["t"].split()) for i in said)
    print(f"{len(parts)} parts, {len(said)} sentences, {words} words, about {words / 160 + sum(i['gap'] for p in parts for i in p['items']) / 60:.0f} min", flush=True)
    if a.count:
        return
    used = [SUPER(say["voices"][i["v"]]) for i in said]
    py = install(a.cache, kokoro=False in used, super3=True in used)
    clip = lambda i: os.path.join(a.cache, "clips", key(i, say) + ".npy")
    todo = list({key(i, say): i for i in said if not os.path.exists(clip(i))}.values())
    print(f"to record: {len(todo)}", flush=True)
    t0 = time.time()
    for n in range(0, len(todo), 120):  # a fresh worker keeps the memory flat; run again to continue where it stopped
        job = os.path.join(a.cache, f"job{os.getpid()}.json")
        json.dump([say, todo[n:n + 120]], open(job, "w", encoding="utf-8"))
        if subprocess.run([py, os.path.abspath(__file__), "worker", a.cache, job]).returncode:
            sys.exit("the recorder stopped; run the same command to continue")
        os.remove(job)
        print(f"{min(n + 120, len(todo))} of {len(todo)} in {(time.time() - t0) / 60:.0f} min", flush=True)
    os.makedirs(a.out, exist_ok=True)
    job = os.path.join(a.cache, f"join{os.getpid()}.json")
    json.dump({"say": say, "parts": parts, "out": os.path.abspath(a.out), "id": a.id, "title": a.title, "words": words, "kbps": a.kbps}, open(job, "w", encoding="utf-8"))
    subprocess.check_call([py, os.path.abspath(__file__), "join", a.cache, job])
    os.remove(job)
    total = json.load(open(os.path.join(a.out, "ep.json"), encoding="utf-8"))["seg"]
    print(f"episode {a.id}: {total / 60:.1f} min in {a.out}")
    if a.min and total < a.min * 60:
        sys.exit(f"too short: {total / 60:.0f} of {a.min:g} min")
    if a.max and total > a.max * 60:
        sys.exit(f"too long: {total / 60:.0f} of {a.max:g} min")


def join(cache, job):
    import numpy as np
    j = json.load(open(job, encoding="utf-8"))
    say, short = j["say"], {"en-gb": "en", "en-us": "en", "pt-br": "pt"}
    ep = {"id": j["id"], "titulo": j["title"], "caps": [], "palavras": j["words"]}
    total = 0
    for n, p in enumerate(j["parts"]):
        buf, lines, pos = [], [], 0
        for it in p["items"]:
            buf.append(np.zeros(int(it["gap"] * SR), "int16"))
            pos += len(buf[-1])
            if it["t"]:
                s = np.load(os.path.join(cache, "clips", key(it, say) + ".npy"))
                lines.append([it["t"], short.get(say[it["l"]], say[it["l"]][:2]), round(pos / SR, 2), round(len(s) / SR, 2), it["ref"]])
                buf.append(s)
                pos += len(s)
        buf.append(np.zeros(SR, "int16"))
        pos += SR
        name = f"{n + 1:02d}-{p['id']}.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "volume=4dB,alimiter=limit=0.89:attack=3:release=60:level=false", "-c:a", "libmp3lame", "-b:a", j["kbps"] + "k",
                        os.path.join(j["out"], name)], input=np.concatenate(buf).tobytes(), check=True)
        ep["caps"].append({"id": p["id"], "t": p["t"], "f": name, "d": round(pos / SR, 2), "l": lines})
        total += pos / SR
    ep["seg"] = round(total)
    json.dump(ep, open(os.path.join(j["out"], "ep.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


def index(site):
    f = os.path.join(site, "ep", "index.json")
    out = []
    for n in sorted(os.listdir(os.path.join(site, "ep"))):
        p = os.path.join(site, "ep", n, "ep.json")
        if os.path.exists(p):
            e = json.load(open(p, encoding="utf-8"))
            try:
                name = f"{dt.date.fromisoformat(e['id'][:10]):%d %B %Y}"
            except ValueError:
                name = e["id"]
            out.append({"id": e["id"], "dir": f"ep/{n}", "nome": e.get("nome") or name, "seg": e["seg"]})
    if os.path.exists(f):  # an episode published before and not on this disk stays listed
        here = {x["id"] for x in out}
        out += [x for x in json.load(open(f, encoding="utf-8")) if x["id"] not in here]
    out.sort(key=lambda x: x["id"], reverse=True)
    json.dump(out, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(out)} episodes listed")


def add(page, after, lang, name):
    h = open(page, encoding="utf-8").read()
    if 'id="episode-player"' in h:
        return print("the page already has the player")
    get = lambda f: open(os.path.join(HERE, f), encoding="utf-8").read()
    cfg = {"index": "ep/index.json", "after": after, "name": name, "key": "episodes-" + re.sub(r"\W+", "-", name.lower()), "lang": lang}
    i = h.rindex("</body>")
    h = h[:i] + f"<style>{get('player.css')}</style><script>window.EPISODES={json.dumps(cfg, ensure_ascii=False)}</script><script id=\"episode-player\">{get('player.js')}</script>" + h[i:]
    open(page, "w", encoding="utf-8").write(h)
    print("player added")


def figures(site, ep):
    import functools
    import http.server
    import threading
    from playwright.sync_api import sync_playwright

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=site))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    refs = sorted({x[4] for c in ep["caps"] for x in c["l"] if x[4]})
    with sync_playwright() as p:
        b = p.chromium.launch()
        g = b.new_page(viewport={"width": 1440, "height": 900})
        g.goto(f"http://127.0.0.1:{s.server_port}/index.html", wait_until="load")
        g.wait_for_timeout(2500)
        out = g.evaluate("r=>Object.fromEntries(r.map(x=>[x,episodeSign(x)]))", refs)
        b.close()
    return out


def sign(site, i, only_check):
    f = os.path.join(site, "ep", i, "ep.json")
    if not os.path.exists(f):
        sys.exit(f"no episode {i}: record it before you publish the page")
    ep = json.load(open(f, encoding="utf-8"))
    now = figures(site, ep)
    if not all(now.values()):
        sys.exit(f"the script points to something the page does not have: {[k for k, v in now.items() if not v]}")
    if not only_check:
        ep["sig"] = now
        json.dump(ep, open(f, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        return print(f"{len(now)} figures signed")
    if not ep.get("sig") and now:
        sys.exit("the episode is not signed yet")
    late = [k for k, v in now.items() if ep.get("sig", {}).get(k) != v]
    if late:
        sys.exit(f"the sound is behind the page: rewrite and record what speaks of {late}")
    print("page and sound say the same")


if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[1] in ("worker", "join"):
        {"worker": worker, "join": join}[sys.argv[1]](sys.argv[2], sys.argv[3])
        sys.exit()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="do", required=True)
    r = s.add_parser("record")
    r.add_argument("script")
    r.add_argument("out")
    r.add_argument("--id", required=True)
    r.add_argument("--title", default="")
    r.add_argument("--say", help="voices, speeds and pronunciation, as JSON")
    r.add_argument("--cache", default=os.path.join(os.path.expanduser("~"), ".cache", "corporate-podcast"))
    r.add_argument("--kbps", default="96")
    r.add_argument("--min", type=float, default=0)
    r.add_argument("--max", type=float, default=0)
    r.add_argument("--count", action="store_true", help="count the minutes and record nothing")
    d = s.add_parser("add")
    d.add_argument("page")
    d.add_argument("--after", required=True, help="CSS selector: the player goes after this element")
    d.add_argument("--lang", default="en", choices=["en", "pt-BR"])
    d.add_argument("--name", default="Podcast")
    s.add_parser("index").add_argument("site")
    for n in ("sign", "check"):
        q = s.add_parser(n)
        q.add_argument("site")
        q.add_argument("id")
    a = p.parse_args()
    if a.do == "record":
        record(a)
    elif a.do == "add":
        add(a.page, a.after, a.lang, a.name)
    elif a.do == "index":
        index(a.site)
    else:
        sign(a.site, a.id, a.do == "check")
