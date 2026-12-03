"""Prove tracker limits in lines alongside the unchanged byte limits.

Agent: tests
Role: exercise Sprint 299's line counting, limits and reports.
External I/O: temporary files only.
"""

from __future__ import annotations

import importlib

from tests.tracker_size_fixtures import CHARTER, load_checker, plant


def test_state_is_held_by_lines_not_bytes(tmp_path, capsys):
    """L1: OPS-TRIM holds a large tracker by lines, never by its bytes."""
    checker = load_checker()
    plant(
        tmp_path,
        "| `docs/a.md` | 200 lines |",
        {"docs/a.md": (b"x" * 399 + b"\n") * 130},
    )
    assert checker.main([str(tmp_path)]) == 0
    assert capsys.readouterr().out == "[OK] docs/a.md: 130 of 200 lines (65 %)\n"


def test_one_line_over_fails_and_exact_limit_warns(tmp_path, capsys):
    """L2: OPS-TRIM rejects one line over and warns at the exact limit."""
    checker = load_checker()
    plant(
        tmp_path,
        "| `docs/over.md` | 200 lines |\n| `docs/at.md` | 200 lines |",
        {"docs/over.md": b"x\n" * 201, "docs/at.md": b"x\n" * 200},
    )
    assert checker.main([str(tmp_path)]) == 1
    output = capsys.readouterr().out
    assert "[FAIL] docs/over.md: 201 of 200 lines, over by 1." in output
    assert "do not raise the limit" in output
    assert "[WARN] docs/at.md: 200 of 200 lines (100 %)\n" in output


def test_line_limit_warns_from_seventy_five_percent(tmp_path, capsys):
    """L3: OPS-TRIM reports a line limit due from seventy-five percent."""
    checker = load_checker()
    plant(
        tmp_path,
        "| `docs/low.md` | 200 lines |\n| `docs/due.md` | 200 lines |",
        {"docs/low.md": b"x\n" * 149, "docs/due.md": b"x\n" * 150},
    )
    assert checker.main([str(tmp_path)]) == 0
    assert capsys.readouterr().out == (
        "[OK] docs/low.md: 149 of 200 lines (74 %)\n"
        "[WARN] docs/due.md: 150 of 200 lines (75 %)\n"
    )


def test_line_ends_and_a_last_line_without_one(tmp_path, capsys):
    """L4: OPS-TRIM counts mixed line ends and an unterminated last line."""
    checker = load_checker()
    plant(
        tmp_path,
        "| `docs/a.md` | 3 lines |",
        {"docs/a.md": b"x" * 50000 + b"\r\ntwo\nthree"},
    )
    assert checker.stored_lines(tmp_path / "docs/a.md") == 3
    assert checker.main([str(tmp_path)]) == 0
    assert capsys.readouterr().out == "[WARN] docs/a.md: 3 of 3 lines (100 %)\n"


def test_lines_count_as_the_module_size_check_counts(tmp_path):
    """L5: OPS-TRIM counts every separator as the module size check does."""
    checker = load_checker()
    module_checker = importlib.import_module("scripts.check_module_size")
    path = tmp_path / "tracker.md"
    for text in ("a\nb\n", "a\r\nb\r\n", "a\nb", "\n\n\n", "a\n\n", "", "a\u2028b\n"):
        path.write_bytes(text.encode("utf-8"))
        assert checker.stored_lines(path) == module_checker._line_count(path)


def test_kb_and_lines_rows_read_side_by_side(tmp_path, capsys):
    """L6: OPS-TRIM reads and reports line and KB limits in the same table."""
    checker = load_checker()
    plant(
        tmp_path,
        "| `docs/a.md` | 200 lines |\n| `docs/b.md` | 2 KB |",
        {"docs/a.md": b"x\n" * 10, "docs/b.md": b"x" * 500},
    )
    assert checker.read_limits((tmp_path / CHARTER).read_text()) == {
        "docs/a.md": checker.Limit(200, "lines"),
        "docs/b.md": checker.Limit(2000, "bytes"),
    }
    assert checker.main([str(tmp_path)]) == 0
    assert capsys.readouterr().out == (
        "[OK] docs/a.md: 10 of 200 lines (5 %)\n"
        "[OK] docs/b.md: 500 of 2,000 bytes (25 %)\n"
    )


def test_undecodable_tracker_is_counted_not_crashed(tmp_path, capsys):
    """L7: OPS-TRIM counts undecodable bytes and rejects too many lines."""
    checker = load_checker()
    plant(tmp_path, "| `docs/a.md` | 2 lines |", {"docs/a.md": b"\xff\xfe\n" * 3})
    assert checker.main([str(tmp_path)]) == 1
    assert "[FAIL] docs/a.md: 3 of 2 lines, over by 1." in capsys.readouterr().out


def test_missing_tracker_with_a_line_limit_fails(tmp_path, capsys):
    """L8: OPS-TRIM rejects a missing tracker even with a line limit."""
    checker = load_checker()
    plant(tmp_path, "| `docs/gone.md` | 200 lines |")
    assert checker.main([str(tmp_path)]) == 1
    assert "[FAIL] docs/gone.md: named in" in capsys.readouterr().out
