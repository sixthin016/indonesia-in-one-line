#!/usr/bin/env python3
"""Local tests for the Indonesia in One Line entry.

Rebuilt from the prose gate report (no pairwise gate involved): exact
line text, 144 characters / 146 bytes, gate applied to the raw bytes
written, determinism across two runs, destination precedence
argv > $MAKEFUN_OUTPUT_DIR > /output/entry.txt, rejection of empty /
whitespace-only / 281-char / multi-line lines, stdlib-only, and no
trailing newline in the written file.

Run: python3 test_entry.py   (exit 0 when every test passes)
"""

import ast
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "main.py")

sys.path.insert(0, HERE)
import main as entry  # noqa: E402  (the module under test)

LINE = "Float over Raja Ampat's reef at noon and the water turns so clear you can count the fish beneath your own shadow — Indonesia is one flight away."

CLICHES = ("paradise", "hidden gem", "island of the gods", "breathtaking")


def run_main(args, env_extra=None):
    """Run main.py as a subprocess; return (returncode, stdout, stderr)."""
    env = dict(os.environ)
    env.pop("MAKEFUN_OUTPUT_DIR", None)
    if env_extra:
        env.update(env_extra)
    proc = subprocess.run(
        [sys.executable, MAIN] + args,
        capture_output=True, text=True, env=env, timeout=30,
    )
    return proc.returncode, proc.stdout, proc.stderr


def test_line_exact():
    assert entry.LINE == LINE, "LINE differs from the chosen entry"


def test_line_length_chars():
    assert len(entry.LINE) == 144, "expected 144 chars, got %d" % len(entry.LINE)


def test_line_length_bytes():
    raw = entry.LINE.encode("utf-8")
    assert len(raw) == 146, "expected 146 bytes, got %d" % len(raw)


def test_line_single_line():
    assert "\n" not in entry.LINE and "\r" not in entry.LINE


def test_line_not_whitespace_only():
    assert entry.LINE.strip(), "entry must not be whitespace-only"


def test_line_mentions_indonesia():
    assert "Indonesia" in entry.LINE


def test_line_names_concrete_place():
    assert "Raja Ampat" in entry.LINE


def test_line_has_booking_nudge():
    assert "one flight away" in entry.LINE


def test_line_no_cliches():
    lowered = entry.LINE.lower()
    for phrase in CLICHES:
        assert phrase not in lowered, "cliche present: %s" % phrase


def test_main_writes_exact_bytes_argv():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "entry.txt")
        code, _, err = run_main([path])
        assert code == 0, "main.py failed: %s" % err
        with open(path, "rb") as handle:
            raw = handle.read()
        assert raw == LINE.encode("utf-8"), "written bytes differ"


def test_main_no_trailing_newline():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "entry.txt")
        run_main([path])
        with open(path, "rb") as handle:
            raw = handle.read()
        assert not raw.endswith(b"\n"), "written file must not end with a newline"


def test_main_stdout_exact():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "entry.txt")
        code, out, _ = run_main([path])
        assert code == 0
        assert out == LINE + "\n", "stdout must be exactly the line plus newline"


def test_main_env_dir():
    with tempfile.TemporaryDirectory() as tmp:
        code, _, err = run_main([], {"MAKEFUN_OUTPUT_DIR": tmp})
        assert code == 0, "main.py failed: %s" % err
        with open(os.path.join(tmp, "entry.txt"), "rb") as handle:
            assert handle.read() == LINE.encode("utf-8")


def test_main_argv_beats_env():
    with tempfile.TemporaryDirectory() as tmp:
        target = os.path.join(tmp, "chosen.txt")
        other = os.path.join(tmp, "other")
        os.makedirs(other)
        code, _, err = run_main([target], {"MAKEFUN_OUTPUT_DIR": other})
        assert code == 0, "main.py failed: %s" % err
        assert os.path.exists(target), "argv path must win over env"
        assert not os.path.exists(os.path.join(other, "entry.txt"))


def test_main_default_path():
    assert entry.output_path([]) == os.path.join("/output", "entry.txt")


def test_determinism_two_runs():
    with tempfile.TemporaryDirectory() as tmp:
        first = os.path.join(tmp, "a.txt")
        second = os.path.join(tmp, "b.txt")
        run_main([first])
        run_main([second])
        with open(first, "rb") as handle:
            raw_a = handle.read()
        with open(second, "rb") as handle:
            raw_b = handle.read()
        assert raw_a == raw_b, "two runs must write identical bytes"


def test_validate_rejects_empty():
    try:
        entry.validate("")
    except ValueError:
        return
    raise AssertionError("empty line must be rejected")


def test_validate_rejects_whitespace():
    try:
        entry.validate("   \t  ")
    except ValueError:
        return
    raise AssertionError("whitespace-only line must be rejected")


def test_validate_rejects_281_chars():
    try:
        entry.validate("x" * 281)
    except ValueError:
        return
    raise AssertionError("281-char line must be rejected")


def test_validate_rejects_multiline():
    try:
        entry.validate("first line\nsecond line")
    except ValueError:
        return
    raise AssertionError("multi-line text must be rejected")


def test_validate_accepts_280_chars():
    assert entry.validate("x" * 280) == "x" * 280


def test_validate_rejects_non_str():
    for bad in (b"bytes", 123, None):
        try:
            entry.validate(bad)
        except ValueError:
            continue
        raise AssertionError("non-str input must be rejected: %r" % (bad,))


def test_stdlib_only():
    with open(MAIN, "r", encoding="utf-8") as handle:
        tree = ast.parse(handle.read())
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.add((node.module or "").split(".")[0])
    allowed = set(sys.stdlib_module_names)
    assert imported <= allowed, "non-stdlib imports: %s" % (imported - allowed,)


def test_written_file_passes_competition_gate():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "entry.txt")
        run_main([path])
        with open(path, "rb") as handle:
            raw = handle.read()
        text = raw.decode("utf-8")
        assert 1 <= len(text) <= 280, "gate: 1-280 characters"
        assert text.strip(), "gate: not whitespace-only"
        assert text == LINE, "gate file must hold exactly the chosen line"


TESTS = [
    test_line_exact,
    test_line_length_chars,
    test_line_length_bytes,
    test_line_single_line,
    test_line_not_whitespace_only,
    test_line_mentions_indonesia,
    test_line_names_concrete_place,
    test_line_has_booking_nudge,
    test_line_no_cliches,
    test_main_writes_exact_bytes_argv,
    test_main_no_trailing_newline,
    test_main_stdout_exact,
    test_main_env_dir,
    test_main_argv_beats_env,
    test_main_default_path,
    test_determinism_two_runs,
    test_validate_rejects_empty,
    test_validate_rejects_whitespace,
    test_validate_rejects_281_chars,
    test_validate_rejects_multiline,
    test_validate_accepts_280_chars,
    test_validate_rejects_non_str,
    test_stdlib_only,
    test_written_file_passes_competition_gate,
]


def main():
    passed = 0
    for test in TESTS:
        try:
            test()
        except Exception as exc:  # noqa: BLE001 -- report, keep going
            print("FAIL %s: %s" % (test.__name__, exc))
        else:
            passed += 1
            print("OK   %s" % test.__name__)
    total = len(TESTS)
    print("%d/%d OK" % (passed, total))
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
