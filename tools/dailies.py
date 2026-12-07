"""Freeze Daily Bookle puzzles into dailies*.js.

Every Daily is generated once and then stored as data, so later changes to
the generator, titles or wish lines can never change a puzzle people played.

  python tools/dailies.py extend --to 500                # all four levels up to #500
  python tools/dailies.py extend --to 500 --level easy   # one level
  python tools/dailies.py check                          # fail if a committed day changed

Levels: hard -> dailies.js (the original Daily), medium -> dailies-medium.js,
easy -> dailies-easy.js, extreme -> dailies-extreme.js.

The files are append-only: `extend` only adds day numbers that are not in them
yet, and `check` compares every day against the last commit (git HEAD).
Generation runs the real game in headless Edge/Chrome
(index.html?export=A-B&level=L).
"""
import argparse, html, json, os, re, shutil, socket, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEVELS = {"hard": ("dailies.js", "BOOKLE_DAILIES", ""),
          "medium": ("dailies-medium.js", "BOOKLE_DAILIES_MEDIUM", " (Medium)"),
          "easy": ("dailies-easy.js", "BOOKLE_DAILIES_EASY", " (Easy)"),
          "extreme": ("dailies-extreme.js", "BOOKLE_DAILIES_EXTREME", " (EXTREME)")}
LINE = re.compile(r'^"(\d+)":(\{.*\}),?$')


def path(level):
    return os.path.join(ROOT, LEVELS[level][0])


def head(level):
    return (f"// Frozen Daily Bookle puzzles{LEVELS[level][2]}, one per line. APPEND-ONLY: never edit or regenerate\n"
            "// an existing day. Add days with: python tools/dailies.py extend --to N\n"
            f"window.{LEVELS[level][1]}={{\n")


def parse(text):
    days = {}
    for ln in text.splitlines():
        m = LINE.match(ln.strip())
        if m:
            days[int(m.group(1))] = json.loads(m.group(2))
    return days


def load(level="hard"):
    if not os.path.exists(path(level)):
        return {}
    with open(path(level), encoding="utf-8") as f:
        return parse(f.read())


def dump(days, level="hard"):
    rows = [f'"{n}":{json.dumps(days[n], ensure_ascii=False, separators=(",", ":"))}' for n in sorted(days)]
    with open(path(level), "w", encoding="utf-8", newline="\n") as f:
        f.write(head(level) + ",\n".join(rows) + "\n};\n")


def browsers():
    found = []
    for c in [os.environ.get("BOOKLE_BROWSER"),
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              shutil.which("chromium"), shutil.which("google-chrome"), shutil.which("msedge")]:
        if c and os.path.exists(c) and c not in found:
            found.append(c)
    if not found:
        sys.exit("No Chrome/Edge found. Set BOOKLE_BROWSER to a Chromium browser.")
    return found


def render(a, b, level="hard"):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", ROOT],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out = ""
    try:
        time.sleep(1.0)
        for exe in browsers():   # some installs print nothing in headless mode; try the next one
            out = subprocess.run([exe, "--headless=new", "--disable-gpu", "--virtual-time-budget=20000", "--dump-dom",
                                  f"http://127.0.0.1:{port}/index.html?export={a}-{b}&level={level}"],
                                 capture_output=True, text=True, encoding="utf-8", timeout=300).stdout
            if 'id="bookle-export"' in out:
                break
    finally:
        srv.terminate()
    m = re.search(r'<pre id="bookle-export">(.*?)</pre>', out, re.S)
    if not m:
        sys.exit("Export failed: the page did not produce puzzles.")
    return {int(k): v for k, v in json.loads(html.unescape(m.group(1))).items()}


def extend(to, level):
    days = load(level)
    start = max(days, default=0) + 1
    if start > to:
        print(f"{level}: nothing to do, days 1-{start - 1} are already frozen."); return
    new = render(start, to, level)
    for n, p in new.items():
        if n not in days:          # never overwrite a frozen day
            days[n] = p
    dump(days, level)
    print(f"{level}: froze days {start}-{to}. {LEVELS[level][0]} now holds 1-{max(days)}.")


def check():
    failed = False
    for level, (fname, _, _) in LEVELS.items():
        try:
            old = subprocess.run(["git", "show", f"HEAD:{fname}"], cwd=ROOT, capture_output=True,
                                 text=True, encoding="utf-8", check=True).stdout
        except subprocess.CalledProcessError:
            print(f"{level}: no committed {fname} yet, nothing to compare."); continue
        before, now = parse(old), load(level)
        bad = [n for n in before if now.get(n) != before[n]]
        gaps = [n for n in range(1, max(now, default=0) + 1) if n not in now]
        if bad or gaps:
            failed = True
            print(f"{level}: {fname} broke the append-only rule. Changed/removed: {bad[:20]} Missing: {gaps[:20]}")
        else:
            print(f"{level}: OK, all {len(before)} committed days unchanged, {len(now) - len(before)} new.")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("extend"); e.add_argument("--to", type=int, required=True)
    e.add_argument("--level", choices=[*LEVELS, "all"], default="all")
    sub.add_parser("check")
    a = ap.parse_args()
    if a.cmd == "extend":
        for lv in (LEVELS if a.level == "all" else [a.level]):
            extend(a.to, lv)
    else:
        check()
