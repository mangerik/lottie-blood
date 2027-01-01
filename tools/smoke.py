#!/usr/bin/env python3
"""smoke.py LOTTIE OUT: uses the program the way people do, on any system, and keeps what it draws.

Writes frames of every sample to OUT/frames, to compare between systems. Needs ffmpeg."""
import json, os, pathlib, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

root = pathlib.Path(__file__).resolve().parent.parent
program, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
windows, mac = os.name == "nt", sys.platform == "darwin"
samples = root / "samples"
frames, work = out / "frames", out / "wörk ünïcode"
frames.mkdir(parents=True, exist_ok=True)
work.mkdir(parents=True, exist_ok=True)
failed = []


def run(*args, cwd=root, env=None, ok=True):
    p = subprocess.run([str(program), *map(str, args)], cwd=cwd, env=env, capture_output=True, timeout=120)
    text = (p.stdout + p.stderr).decode("utf-8", "replace")
    if ok and p.returncode != 0:
        raise RuntimeError(f"exit {p.returncode}: {text[:500]}")
    return text if ok else (p.returncode, text)


def check(name, test):
    start = time.time()
    try:
        note = test() or ""
        print(f"ok    {name} ({time.time() - start:.1f}s) {note}", flush=True)
    except Exception as e:
        failed.append(name)
        print(f"FAIL  {name}: {type(e).__name__}: {e}", flush=True)


def must(what, note=""):
    if not what:
        raise AssertionError(note)


def streams(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return sorted(s.strip(",") for s in p.stdout.split())


def draw():
    jobs = [(s, n) for s in sorted(samples.glob("*.json")) for n in (0, 17, 35, 52)]
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda j: run("frame", j[0], j[1], frames / f"{j[0].stem}-{j[1]}.png"), jobs))
    return f"{len(jobs)} frames"


def without_letters(name, family, style, path):
    d = json.loads((samples / "text.json").read_text("utf-8"))
    d["chars"] = []
    d["fonts"]["list"] = [dict(f, fName=name, fFamily=family, fStyle=style) for f in d["fonts"]["list"]]

    def rename(o):
        if isinstance(o, dict):
            if "t" in o and isinstance(o.get("f"), str):
                o["f"] = name
            list(map(rename, o.values()))
        elif isinstance(o, list):
            list(map(rename, o))
    rename(d["layers"])
    path.write_text(json.dumps(d), "utf-8")


def fonts():
    """Windows and macOS have Arial. Elsewhere something close must do."""
    notes = []
    for i, (name, family, style) in enumerate([("Arial-BoldMT", "Arial", "Bold"), ("x", "Arial", "Italic"), ("LiberationSans-Bold", "Liberation Sans", "Bold"), ("x", "No Such Font", "Bold")]):
        f = work / f"font{i}.json"
        without_letters(name, family, style, f)
        text = run("info", f)
        must("not found" not in text, text)
        if windows or mac:
            must(("warning" not in text) if i < 2 else ("Arial Bold" in text), text)
        notes.append(next((l.split("drawn with ")[1] for l in text.splitlines() if "drawn with " in l), family + " " + style))
        run("frame", f, 30, out / f"font{i}.png")
    return ", ".join(notes)


def templates():
    shutil.copytree(samples / "promo", work / "promo", dirs_exist_ok=True)
    shutil.copy(samples / "promo.json", work)
    (work / "sub").mkdir(exist_ok=True)
    run("frame", "promo.json", 30, "sub" + os.sep + "größe.png", "--set", "Product=Café 日本", cwd=work)
    must((work / "sub" / "größe.png").stat().st_size > 5000)
    picture = next(p for p in sorted((work / "promo").iterdir()) if p.suffix in (".jpg", ".png"))
    run("frame", "promo.json", 30, "abs.png", "--set", f"Photo={picture}", cwd=work)
    run("frame", "promo.json", 30, "rel.png", "--set", f"Photo=promo{os.sep}{picture.name}", cwd=work)
    must((work / "abs.png").read_bytes() == (work / "rel.png").read_bytes(), "the picture's path matters")
    data = (samples / "promo" / "products.csv").read_text("utf-8").splitlines()
    column = data[0].split(",").index("Product")
    row = data[1].split(",")
    row[column] = "con"
    (work / "promo" / "one.csv").write_text("\n".join([data[0], ",".join(row)]), "utf-8")
    run("batch", "promo.json", "promo" + os.sep + "one.csv", "{Product}.mp4", cwd=work)
    made = work / ("-con.mp4" if windows else "con.mp4")
    must(made.exists() and streams(made) == ["video"], "batch")


def videos():
    for end, want in (("mp4", ["audio", "video"]), ("webm", ["audio", "video"]), ("gif", ["video"])):
        f = work / f"sound.{end}"
        text = run("render", samples / "audio.json", f)
        must(streams(f) == want, f"{end}: {streams(f)} {text}")
    left = [p.name for p in pathlib.Path(os.environ.get("TEMP" if windows else "TMPDIR", "/tmp")).glob("*lottie*")]
    must(not left, f"left behind: {left}")


def refusals():
    d = json.loads((samples / "images.json").read_text("utf-8"))
    secret = work.parent / "secret.png"
    shutil.copy(frames / "gatin-0.png", secret)
    names = ["../secret.png", str(secret)] + (["..\\secret.png", "con", "nul.png", "com1"] if windows else [])
    d["assets"] = [dict(id=f"i{i}", w=10, h=10, u="", p=n, e=0) for i, n in enumerate(names)]
    d["layers"] = [dict(d["layers"][0], ty=2, refId=f"i{i}", ind=i + 1) for i in range(len(names))]
    f = work / "escape.json"
    f.write_text(json.dumps(d), "utf-8")
    text = run("info", f)
    must(text.count("outside the animation's folder") == len(names), text)
    # A program with the right name in the folder one works in must not be started.
    trap = work / "trap"
    trap.mkdir(exist_ok=True)
    shutil.copy(program, trap / ("ffmpeg.exe" if windows else "ffmpeg"))
    empty = work / "empty"
    empty.mkdir(exist_ok=True)
    env = dict(os.environ, PATH=str(empty))
    code, text = run("render", samples / "gatin.json", "x.mp4", cwd=trap, env=env, ok=False)
    must(code == 1 and "cannot start ffmpeg" in text, f"{code} {text}")
    code, text = run("info", "nothing.json", ok=False)
    must(code == 1 and "cannot read" in text, text)


print(run("--version").strip(), sys.platform)
check("frames", draw)
check("fonts", fonts)
check("templates", templates)
check("videos", videos)
check("refusals", refusals)
print("failed: " + ", ".join(failed) if failed else "all ok")
sys.exit(bool(failed))
