from __future__ import annotations

from sweagent.utils.patch_formatter import PatchFormatter

PATCH = """\
diff --git a/example.py b/example.py
--- a/example.py
+++ b/example.py
@@ -1,3 +1,3 @@
 line1
-line2
+line2 changed
 line3
"""


def _formatter() -> PatchFormatter:
    return PatchFormatter(PATCH, read_method=lambda path: "line1\nline2 changed\nline3\n")


def test_format_file_counts_lines_below_the_last_hunk():
    text = "\n".join(f"line{i}" for i in range(1, 11))
    # Stops are not inclusive: [1, 6) shows lines 1-5, so 5 lines are below.
    result = _formatter().format_file(text, [1], [6])
    assert result.endswith("[5 lines below omitted]")


def test_format_file_reports_a_single_omitted_line_below():
    text = "\n".join(f"line{i}" for i in range(1, 11))
    # [1, 10) shows lines 1-9; line 10 is still omitted and must be reported.
    result = _formatter().format_file(text, [1], [10])
    assert result.endswith("[1 lines below omitted]")


def test_format_file_reports_nothing_below_when_hunk_reaches_eof():
    text = "\n".join(f"line{i}" for i in range(1, 11))
    result = _formatter().format_file(text, [1], [11])
    assert "lines below omitted" not in result
