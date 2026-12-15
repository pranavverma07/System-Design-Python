#!/usr/bin/env python3
"""
Guided Practice — one exercise at a time.
==========================================

Every Day folder has a `practice/` folder holding a sealed exercise vault.
You only ever see ONE exercise per day: solve it, pass the checks, and the
next one unlocks (together with the reference solution of the one you solved).

Run from the repository root:

    python practice.py                 # dashboard: progress across all days
    python practice.py next            # open the next unfinished exercise anywhere
    python practice.py start 7         # open the current exercise of Day 7
    python practice.py check 7         # test your solution for Day 7
    python practice.py hint 7          # reveal ONE more hint for Day 7
    python practice.py reset 7         # start Day 7 over (your files are backed up)

...or from inside a Day folder (the day number is then implied):

    python practice.py                 # show the current exercise
    python practice.py check
    python practice.py hint

The vault is only encoded, not encrypted: it keeps you from *accidentally*
reading ahead. Peeking only cheats you — struggle is where learning happens.

Requires Python 3.8+ and nothing outside the standard library.
"""

import base64
import json
import os
import shutil
import subprocess
import sys
import textwrap
import time
import zlib

ROOT = os.path.dirname(os.path.abspath(__file__))
PROGRESS_FILE = os.path.join(ROOT, ".practice_progress.json")
VAULT_NAME = "exercises.vault"
VAULT_MAGIC = "PRACTICE-VAULT v1"
TEST_TIMEOUT_SECONDS = 30

# --------------------------------------------------------------------------- #
# Small terminal helpers
# --------------------------------------------------------------------------- #

_USE_COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None


def _c(code, text):
    return "\033[%sm%s\033[0m" % (code, text) if _USE_COLOR else text


def green(t):
    return _c("32", t)


def red(t):
    return _c("31", t)


def yellow(t):
    return _c("33", t)


def cyan(t):
    return _c("36", t)


def bold(t):
    return _c("1", t)


def dim(t):
    return _c("2", t)


def rule(char="─", width=72):
    return char * width


# --------------------------------------------------------------------------- #
# Vault + progress storage
# --------------------------------------------------------------------------- #


def encode_vault(data):
    """Used by authors to seal a day's exercises."""
    payload = base64.b64encode(zlib.compress(json.dumps(data).encode("utf-8"), 9))
    wrapped = "\n".join(textwrap.wrap(payload.decode("ascii"), 76))
    return (
        VAULT_MAGIC + "\n"
        "# Sealed on purpose so you can't read ahead by accident.\n"
        "# Solve the current exercise to unlock the next one:  python practice.py\n"
        + wrapped + "\n"
    )


def decode_vault(path):
    with open(path, "r", encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    if not lines or lines[0].strip() != VAULT_MAGIC:
        raise SystemExit(red("Corrupted vault: %s" % path))
    payload = "".join(l.strip() for l in lines[1:] if l and not l.startswith("#"))
    return json.loads(zlib.decompress(base64.b64decode(payload)).decode("utf-8"))


def discover_days():
    """Return a list of dicts: {key, number, folder, vault} sorted by day number."""
    days = []
    for phase in sorted(os.listdir(ROOT)):
        phase_path = os.path.join(ROOT, phase)
        if not (phase.startswith("Phase") and os.path.isdir(phase_path)):
            continue
        for day in sorted(os.listdir(phase_path)):
            vault = os.path.join(phase_path, day, "practice", VAULT_NAME)
            if day.startswith("Day") and os.path.isfile(vault):
                number = int("".join(ch for ch in day[3:6] if ch.isdigit()))
                days.append({
                    "key": "Day%02d" % number,
                    "number": number,
                    "folder": os.path.join(phase_path, day),
                    "name": day,
                    "phase": phase,
                    "vault": vault,
                })
    days.sort(key=lambda d: d["number"])
    return days


def load_progress():
    if os.path.isfile(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def save_progress(progress):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as fh:
        json.dump(progress, fh, indent=2, sort_keys=True)
        fh.write("\n")


def day_state(progress, key):
    state = progress.setdefault(key, {})
    state.setdefault("current", 0)       # index of the unlocked exercise
    state.setdefault("hints", {})        # slug -> number of hints revealed
    state.setdefault("completed", [])    # slugs solved
    state.setdefault("attempts", {})     # slug -> number of `check` runs
    return state


# --------------------------------------------------------------------------- #
# Rendering exercise files
# --------------------------------------------------------------------------- #


def _is_prose(line):
    stripped = line.strip()
    if not stripped or line[:1] in (" ", "\t"):
        return False
    return not (stripped[:1] in "-•|*>" or stripped[:2] in ("1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9."))


def _wrap_block(text, indent="  "):
    """Re-flow plain paragraphs to 74 columns; keep indented/list/code lines exactly as written."""
    out, para = [], []

    def flush():
        if para:
            out.extend(textwrap.wrap(" ".join(para), 74, initial_indent=indent, subsequent_indent=indent))
            del para[:]

    for line in textwrap.dedent(text).strip("\n").split("\n"):
        if _is_prose(line):
            para.append(line.strip())
            continue
        flush()
        out.append(indent + line if line.strip() else "")
    flush()
    return "\n".join(out)


def render_exercise(day, data, index):
    ex = data["exercises"][index]
    total = len(data["exercises"])
    title_line = "Day %02d · %s · Exercise %d of %d · %s" % (
        day["number"], data["title"], index + 1, total, ex["level"])
    think = "\n".join(textwrap.fill(q, 74, initial_indent="  %d. " % (i + 1), subsequent_indent="     ")
                      for i, q in enumerate(ex.get("think", [])))
    header = [
        '"""',
        rule("="),
        "  " + title_line,
        "  " + ex["title"].upper(),
        rule("="),
        "",
        "CONCEPT IN ONE LINE",
        _wrap_block(ex["concept"]),
        "",
        "THE STORY & YOUR TASK",
        _wrap_block(ex["story"]),
        "",
    ]
    if think:
        header += ["THINK BEFORE YOU CODE  (answer these in your head — or in comments)", think, ""]
    header += [
        "HOW TO WORK",
        "  • Write your code in this file. Run it directly to experiment:",
        "        python %s" % (ex["slug"] + ".py"),
        "  • When you think you're done, from the Day folder run:",
        "        python practice.py check",
        "  • Stuck for more than 15 minutes? Reveal ONE hint at a time:",
        "        python practice.py hint          (%d hints available)" % len(ex["hints"]),
        "  • The next exercise unlocks only when every check passes.",
        rule("="),
        '"""',
        "",
        "",
    ]
    return "\n".join(header) + textwrap.dedent(ex["starter"]).strip("\n") + "\n"


def render_solution(day, data, index):
    ex = data["exercises"][index]
    return (
        '"""\n'
        "REFERENCE SOLUTION — Day %02d · Exercise %d: %s\n"
        "%s\n\n"
        "Your solution passed the checks, so it is correct. Compare the two:\n"
        "different is fine — but ask yourself WHY each choice below was made.\n\n"
        "KEY INSIGHT\n%s\n"
        '"""\n\n' % (day["number"], index + 1, ex["title"], rule("-"), _wrap_block(ex["insight"]))
        + textwrap.dedent(ex["solution"]).strip("\n") + "\n"
    )


def exercise_path(day, ex):
    return os.path.join(day["folder"], "practice", ex["slug"] + ".py")


def solution_path(day, ex):
    return os.path.join(day["folder"], "practice", "solutions", ex["slug"] + "_solution.py")


def rel(path):
    return os.path.relpath(path, os.getcwd())


# --------------------------------------------------------------------------- #
# Test runner (executed in a child process so a bad loop can't hang you)
# --------------------------------------------------------------------------- #

_HELPERS = r'''
import io as _io, contextlib as _contextlib

def capture(fn, *args, **kwargs):
    """Call fn and return (result, printed_text)."""
    buf = _io.StringIO()
    with _contextlib.redirect_stdout(buf):
        result = fn(*args, **kwargs)
    return result, buf.getvalue()

def raises(exc_type, fn, *args, **kwargs):
    """Assert that fn(*args) raises exc_type; returns the exception."""
    try:
        fn(*args, **kwargs)
    except exc_type as exc:
        return exc
    except Exception as exc:
        raise AssertionError("expected %s but got %s: %s" % (exc_type.__name__, type(exc).__name__, exc))
    raise AssertionError("expected %s to be raised, but nothing was raised" % exc_type.__name__)

def approx(a, b, tol=1e-6):
    return abs(a - b) <= tol

class FakeClock:
    """A controllable clock: call it to get the time, advance() to move it."""
    def __init__(self, start=0.0):
        self.now = float(start)
    def __call__(self):
        return self.now
    def advance(self, seconds):
        self.now += seconds
'''


def _child_run_tests():
    """Entry point of the child process: read job from stdin, print JSON result."""
    import importlib.util
    import traceback

    sys.dont_write_bytecode = True
    job = json.loads(sys.stdin.read())
    path = job["path"]
    sys.path.insert(0, os.path.dirname(path))
    results = []
    try:
        spec = importlib.util.spec_from_file_location("solution_under_test", path)
        module = importlib.util.module_from_spec(spec)
        sys.modules["solution_under_test"] = module
        spec.loader.exec_module(module)
    except BaseException as exc:  # noqa — report anything, including SyntaxError
        tb = traceback.format_exc(limit=3)
        print(json.dumps({"load_error": "%s: %s" % (type(exc).__name__, exc), "traceback": tb}))
        return

    ns = {}
    exec(compile(_HELPERS + "\n" + job["tests"], "<checks>", "exec"), ns)
    tests = [(name, fn) for name, fn in ns.items() if name.startswith("test_") and callable(fn)]
    for name, fn in tests:
        doc = (fn.__doc__ or name[5:].replace("_", " ")).strip()
        try:
            fn(module)
            results.append({"name": doc, "ok": True})
        except AssertionError as exc:
            results.append({"name": doc, "ok": False, "why": str(exc) or "assertion failed"})
        except NotImplementedError:
            results.append({"name": doc, "ok": False, "why": "not implemented yet (NotImplementedError)"})
        except BaseException as exc:  # noqa
            frames = traceback.extract_tb(exc.__traceback__)
            where = ""
            for fr in reversed(frames):
                if fr.filename == path:
                    where = " (your code, line %d: %s)" % (fr.lineno, (fr.line or "").strip())
                    break
            results.append({"name": doc, "ok": False, "why": "%s: %s%s" % (type(exc).__name__, exc, where)})
    print(json.dumps({"results": results}))


def run_checks(path, tests):
    job = json.dumps({"path": path, "tests": tests})
    try:
        proc = subprocess.run(
            [sys.executable, os.path.abspath(__file__), "_child"],
            input=job, capture_output=True, text=True, timeout=TEST_TIMEOUT_SECONDS,
            cwd=os.path.dirname(path),
        )
    except subprocess.TimeoutExpired:
        return {"load_error": "Timed out after %ds — look for an infinite loop or a deadlock." % TEST_TIMEOUT_SECONDS}
    lines = [l for l in proc.stdout.splitlines() if l.startswith("{")]
    if not lines:
        return {"load_error": "The checker crashed.\n" + proc.stderr[-2000:]}
    return json.loads(lines[-1])


# --------------------------------------------------------------------------- #
# Commands
# --------------------------------------------------------------------------- #


def find_day(days, ident):
    if ident is None:
        return None
    ident = str(ident).lower().replace("day", "")
    try:
        number = int(ident)
    except ValueError:
        raise SystemExit(red("Unknown day: %r  (try a number like 7)" % ident))
    for d in days:
        if d["number"] == number:
            return d
    raise SystemExit(red("Day %s has no practice vault." % number))


def ensure_exercise_file(day, data, state):
    """Make sure the currently unlocked exercise exists on disk. Returns its path or None if day finished."""
    idx = state["current"]
    if idx >= len(data["exercises"]):
        return None
    ex = data["exercises"][idx]
    path = exercise_path(day, ex)
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(render_exercise(day, data, idx))
    return path


def warn_if_previous_unfinished(days, day, progress):
    for d in days:
        if d["number"] >= day["number"]:
            break
        st = progress.get(d["key"], {})
        total = len(decode_vault(d["vault"])["exercises"])
        if len(st.get("completed", [])) < total:
            print(yellow("  Heads-up: %s isn't finished yet. Each day builds on the previous one —"
                         " consider finishing it first." % d["name"]))
            return


def cmd_start(days, day, progress, quiet=False):
    data = decode_vault(day["vault"])
    state = day_state(progress, day["key"])
    path = ensure_exercise_file(day, data, state)
    save_progress(progress)
    total = len(data["exercises"])
    if path is None:
        print(green("  ✔ %s is complete — all %d exercises solved." % (day["name"], total)))
        print("    Solutions to compare with: %s" % rel(os.path.join(day["folder"], "practice", "solutions")))
        return
    ex = data["exercises"][state["current"]]
    if not quiet:
        warn_if_previous_unfinished(days, day, progress)
    print()
    print(bold("  %s — Exercise %d of %d: %s  [%s]" % (day["name"], state["current"] + 1, total, ex["title"], ex["level"])))
    print("  " + dim(ex["concept"]))
    print()
    print("  Open and edit:  " + cyan(rel(path)))
    print("  Then check:     " + cyan("python practice.py check" + ("" if _IN_DAY_FOLDER else " %d" % day["number"])))
    shown = state["hints"].get(ex["slug"], 0)
    print("  Hints revealed: %d/%d" % (shown, len(ex["hints"])))
    print()


def cmd_hint(days, day, progress):
    data = decode_vault(day["vault"])
    state = day_state(progress, day["key"])
    if state["current"] >= len(data["exercises"]):
        print(green("  This day is complete — no hints needed!"))
        return
    ex = data["exercises"][state["current"]]
    shown = state["hints"].get(ex["slug"], 0)
    if shown < len(ex["hints"]):
        shown += 1
        state["hints"][ex["slug"]] = shown
        save_progress(progress)
    print()
    print(bold("  Hints for: %s" % ex["title"]))
    for i in range(shown):
        label = "Hint %d/%d" % (i + 1, len(ex["hints"]))
        text = textwrap.fill(ex["hints"][i], 70, initial_indent="    ", subsequent_indent="    ")
        print(("  " + yellow(label) if i == shown - 1 else "  " + dim(label)))
        print(text if i == shown - 1 else dim(text))
    if shown >= len(ex["hints"]):
        print(dim("\n  That was the last hint. Re-read the story, then trust yourself."))
    else:
        print(dim("\n  Try again before asking for the next hint."))
    print()


def cmd_check(days, day, progress):
    data = decode_vault(day["vault"])
    state = day_state(progress, day["key"])
    path = ensure_exercise_file(day, data, state)
    if path is None:
        print(green("  %s is already complete." % day["name"]))
        return
    idx = state["current"]
    ex = data["exercises"][idx]
    state["attempts"][ex["slug"]] = state["attempts"].get(ex["slug"], 0) + 1
    save_progress(progress)

    print()
    print(bold("  Checking %s ..." % rel(path)))
    outcome = run_checks(path, ex["tests"])
    if "load_error" in outcome:
        print(red("\n  ✘ Your file could not be loaded:"))
        print("    " + outcome["load_error"])
        if outcome.get("traceback"):
            print(dim(textwrap.indent(outcome["traceback"], "    ")))
        print(dim("  Tip: code that should only run when you execute the file belongs under"
                  " `if __name__ == \"__main__\":`"))
        return
    results = outcome["results"]
    passed = sum(r["ok"] for r in results)
    for r in results:
        if r["ok"]:
            print("   " + green("✔ ") + r["name"])
        else:
            print("   " + red("✘ ") + r["name"])
            print("       " + yellow(r["why"]))
    print()
    if passed != len(results):
        print("  %d/%d checks passed. Keep going — read the failing message carefully." % (passed, len(results)))
        if state["hints"].get(ex["slug"], 0) < len(ex["hints"]) and state["attempts"][ex["slug"]] >= 3:
            print(dim("  (Several attempts in — a hint might help:  python practice.py hint)"))
        print()
        return

    # ---- Passed: unlock ---------------------------------------------------- #
    if ex["slug"] not in state["completed"]:
        state["completed"].append(ex["slug"])
    sol = solution_path(day, ex)
    os.makedirs(os.path.dirname(sol), exist_ok=True)
    with open(sol, "w", encoding="utf-8") as fh:
        fh.write(render_solution(day, data, idx))
    state["current"] = idx + 1
    save_progress(progress)

    print(green(bold("  ★ All %d checks passed! Exercise %d of %d solved." % (len(results), idx + 1, len(data["exercises"])))))
    print()
    print(bold("  KEY INSIGHT"))
    print(_wrap_block(ex["insight"], "    "))
    print()
    print("  Reference solution unlocked: " + cyan(rel(sol)))
    if state["current"] < len(data["exercises"]):
        nxt = ensure_exercise_file(day, data, state)
        print("  Next exercise unlocked:      " + cyan(rel(nxt)))
    else:
        print(green(bold("\n  ✔ %s COMPLETE. Tick it off in the README progress tracker!" % day["name"])))
        later = [d for d in days if d["number"] > day["number"]]
        if later:
            print("  Up next: %s  →  python practice.py start %d" % (later[0]["name"], later[0]["number"]))
    print()


def cmd_reset(days, day, progress):
    answer = input("  Reset all progress for %s? Your files are moved to a backup folder. [y/N] " % day["name"])
    if answer.strip().lower() != "y":
        print("  Nothing changed.")
        return
    practice_dir = os.path.join(day["folder"], "practice")
    backup = os.path.join(practice_dir, "_backup_%s" % time.strftime("%Y%m%d_%H%M%S"))
    for name in os.listdir(practice_dir):
        if name == VAULT_NAME or name.startswith("_backup_"):
            continue
        os.makedirs(backup, exist_ok=True)
        shutil.move(os.path.join(practice_dir, name), os.path.join(backup, name))
    progress.pop(day["key"], None)
    save_progress(progress)
    print(green("  Reset done. Backup: %s" % rel(backup)))
    cmd_start(days, day, progress)


def cmd_status(days, progress):
    print()
    print(bold("  GUIDED PRACTICE — progress"))
    print("  " + rule())
    phase = None
    grand_done = grand_total = 0
    for d in days:
        if d["phase"] != phase:
            phase = d["phase"]
            print("  " + cyan(phase.replace("_", " ")))
        total = len(decode_vault(d["vault"])["exercises"])
        done = len(progress.get(d["key"], {}).get("completed", []))
        grand_done += done
        grand_total += total
        bar = "■" * done + "□" * (total - done)
        mark = green("✔") if done == total else (yellow("…") if done else " ")
        print("   %s %-40s %s  %d/%d" % (mark, d["name"], bar, done, total))
    print("  " + rule())
    print("  %d/%d exercises solved.  Continue with:  %s" % (grand_done, grand_total, cyan("python practice.py next")))
    print()


def cmd_next(days, progress):
    for d in days:
        total = len(decode_vault(d["vault"])["exercises"])
        if len(progress.get(d["key"], {}).get("completed", [])) < total:
            cmd_start(days, d, progress, quiet=True)
            return
    print(green("  Every exercise in the bootcamp is solved. Outstanding work!"))


_IN_DAY_FOLDER = False


def main(argv=None, day_folder=None):
    global _IN_DAY_FOLDER
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["_child"]:
        _child_run_tests()
        return
    days = discover_days()
    progress = load_progress()

    command = argv[0] if argv else ("start" if day_folder else "status")
    if command.isdigit() or command.lower().startswith("day"):
        argv = ["start"] + argv
        command = "start"
    ident = argv[1] if len(argv) > 1 else None

    day = None
    if day_folder:
        _IN_DAY_FOLDER = True
        matches = [d for d in days if os.path.samefile(d["folder"], day_folder)]
        day = matches[0] if matches else None
    if ident is not None:
        day = find_day(days, ident)

    if command in ("status", "dashboard"):
        cmd_status(days, progress)
    elif command == "next":
        cmd_next(days, progress)
    elif command in ("start", "show", "open", "check", "hint", "reset"):
        if day is None:
            raise SystemExit(red("Which day? e.g.  python practice.py %s 3" % command))
        {"start": cmd_start, "show": cmd_start, "open": cmd_start,
         "check": cmd_check, "hint": cmd_hint, "reset": cmd_reset}[command](days, day, progress)
    elif command in ("help", "-h", "--help"):
        print(__doc__)
    else:
        print(__doc__)
        raise SystemExit(red("Unknown command: %s" % command))


if __name__ == "__main__":
    main()
