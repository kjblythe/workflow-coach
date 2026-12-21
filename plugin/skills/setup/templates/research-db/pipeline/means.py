#!/usr/bin/env python3
"""Record an average (a mean rating, say) with its n and the blanks left out. Standard library only.

An analysis script calls record_mean; it writes one row of the means table, where the mean is computed
from the total and n, so an average can't be stored without the number of values behind it.

    import means
    means.record_mean(con, "q4-ease-mean", "Average ease rating, 1 to 7", "asked-q4",
                      values=answers, scale=(1, 7), source_id="survey",
                      computed_by="pipeline/analyze_q4.py", data_seen=seen)

values: one raw value per person in the base (everyone asked), as loaded: blanks are left out of the
mean and counted in blanks_excluded, never counted as zero. n + blanks_excluded must equal the base's n.

weighted: when the source already gives averages, one (mean, count) pair per row as loaded (a dashboard
export with an average rating and the number of ratings behind it). The mean is weighted by the counts;
blanks_excluded is stored empty, since the source left its blanks out before it gave the averages, and
n (the sum of the counts) must equal the base's n.

    python3 pipeline/means.py --self-test    prove the refusals, in a scratch database

It refuses (raises Refusal, nothing written) when:
  * a value is neither blank nor a number ("N/A", "five"): decide what it means first, with a decision;
  * a value is outside the scale: a 0 on a scale that starts at 1 is a blank typed as zero;
  * no value is left after the blanks: a mean of nothing;
  * the base's n differs from the values given (everyone asked, blanks included), so two groups would mix;
  * weighted: a row gives an average with no count beside it (a mean without its n), or a count with no
    average; a row with neither, or a count of 0, is a row nobody rated and is left out.
Never compute an average with SQL AVG over records: CAST('' AS REAL) is 0, so blanks count as zeros.
"""
import datetime as dt
import math
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path


class Refusal(Exception):
    def __init__(self, problem, fix):
        super().__init__(problem)
        self.problem = problem
        self.fix = fix


def blank(v):
    return v is None or str(v).strip() == ""


def number(v, what):
    try:
        x = float(str(v).strip())
    except ValueError:
        x = None
    if x is None or not math.isfinite(x):  # float() also reads "nan" and "inf", which no answer is
        raise Refusal(f"{what} {str(v).strip()!r} is neither blank nor a number",
                      "decide what it means (a blank, or an answer), record the decision, and map it in the "
                      "analysis before averaging")
    return x


def record_mean(con, mean_id, label, base_id, *, values=None, weighted=None, scale=(None, None), source_id=None,
                filter_id=None, computed_by, data_seen=None, now=None):
    """Write one row of means. Returns (mean, n, blanks_excluded). Raises Refusal and writes nothing on a fault."""
    if (values is None) == (weighted is None):
        raise Refusal("give values (one per person asked) or weighted ((mean, count) per row), not both or neither",
                      "pass values= for raw answers, weighted= for a source that already gives averages")
    lo, hi = scale

    def in_scale(x, what):
        if (lo is not None and x < lo) or (hi is not None and x > hi):
            zero = " (a blank typed as zero?)" if x == 0 and lo is not None and lo > 0 else ""
            raise Refusal(f"{what} {x:g} is outside the scale {lo:g} to {hi:g}{zero}" if lo is not None and hi is not None
                          else f"{what} {x:g} is outside the scale{zero}",
                          "if these are blanks, load them blank: they are left out and counted. If the scale really "
                          "has that point, give the scale it has, with a decision")
        return x

    if values is not None:
        values = list(values)
        given = [in_scale(number(v, "a value"), "a value") for v in values if not blank(v)]
        n, blanks, base = len(given), len(values) - len(given), len(values)
        total = sum(given)
    else:
        total, n, blanks = 0.0, 0, None
        for m, c in weighted:
            if blank(c) or number(c, "a count") == 0:
                if blank(m) or number(m, "an average") == 0:
                    continue  # nobody rated this row; a 0 average here is a blank typed as zero
                raise Refusal(f"a row gives an average ({str(m).strip()}) with no count beside it, so its n is unknown",
                              "find the count for that row (the export's count column), or leave the row out with a decision")
            count = number(c, "a count")
            if count != int(count) or count < 0:
                raise Refusal(f"a count {str(c).strip()!r} isn't a whole number", "check the count column")
            if blank(m):
                raise Refusal(f"a row counts {int(count)} rating(s) but gives no average", "check the average column")
            total += in_scale(number(m, "an average"), "an average") * int(count)
            n += int(count)
        base = n
    if n == 0:
        raise Refusal(f"'{mean_id}' has no values once blanks are left out: a mean of nothing",
                      "report that nobody answered, not an average")
    row = con.execute("SELECT n FROM bases WHERE base_id = ?", (base_id,)).fetchone()
    if not row:
        raise Refusal(f"base '{base_id}' doesn't exist", "insert the base first (who was asked, and how many)")
    if row[0] != base:
        what = "everyone asked, blanks included" if values is not None else "the sum of the counts"
        raise Refusal(f"base '{base_id}' holds {row[0]}, but the values given come to {base} ({what}): two groups would mix",
                      "give one value per person in the base (blanks as blanks), or use the base these values belong to")
    when = now or dt.datetime.now().astimezone().isoformat(timespec="seconds")
    with con:
        con.execute("INSERT OR REPLACE INTO means (mean_id, label, total, n, blanks_excluded, base_id, base, scale_min,"
                    " scale_max, source_id, filter_id, computed_by, computed_at, data_seen)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (mean_id, label, total, n, blanks, base_id, base, lo, hi, source_id, filter_id, computed_by,
                     when, data_seen))
    return round(total / n, 2), n, blanks


# ---------------------------------------------------------------- self-test

def self_test():
    here = Path(__file__).resolve().parent
    results = []

    def expect(label, ok):
        results.append((label, ok))
        print(f"  {'ok  ' if ok else 'FAIL'}  {label}")

    def refused(label, *args, **kwargs):
        try:
            record_mean(*args, **kwargs)
            expect(label, False)
        except Refusal:
            expect(label, True)
        except Exception as e:  # a crash is not a refusal: the user would see a traceback, not a fix
            expect(f"{label} (crashed instead: {type(e).__name__}: {e})", False)

    tmp = Path(tempfile.mkdtemp(prefix="means-self-test-"))
    try:
        con = sqlite3.connect(tmp / "research.db")
        con.executescript((here.parent / "schema.sql").read_text())
        con.execute("PRAGMA foreign_keys = ON")
        with con:
            con.execute("INSERT INTO bases VALUES ('asked', 5, 'Everyone asked q4', NULL, 'x')")
            con.execute("INSERT INTO bases VALUES ('rated', 12, 'Ratings counted in the export', NULL, 'x')")
        kw = dict(computed_by="self-test", now="x")
        mean, n, blanks = record_mean(con, "q4", "Ease", "asked", values=["6", "", "4", " ", "5"], scale=(1, 7), **kw)
        expect("blanks are left out and counted, never averaged as zero (mean 5 of 3, 2 blanks)",
               (mean, n, blanks) == (5.0, 3, 2))
        expect("the stored mean is computed from total and n",
               con.execute("SELECT mean, n, blanks_excluded, base FROM means WHERE mean_id = 'q4'").fetchone() == (5.0, 3, 2, 5))
        refused("refuses a 0 on a scale that starts at 1 (a blank typed as zero)",
                con, "q4b", "Ease", "asked", values=["6", "0", "4", "5", "7"], scale=(1, 7), **kw)
        refused("refuses a value that is neither blank nor a number",
                con, "q4c", "Ease", "asked", values=["6", "N/A", "4", "5", "7"], scale=(1, 7), **kw)
        refused("refuses 'nan', which float() reads as a number, plainly (not a database error)",
                con, "q4n", "Ease", "asked", values=["6", "nan", "4", "5", "7"], scale=(1, 7), **kw)
        refused("refuses 'inf' when no scale is given",
                con, "q4i", "Ease", "asked", values=["6", "inf", "4", "5", "7"], **kw)
        refused("weighted: refuses an average of 'NaN'",
                con, "stars4", "Stars", "rated", weighted=[("NaN", "12")], scale=(1, 5), **kw)
        refused("refuses values that don't cover the base (two groups would mix)",
                con, "q4d", "Ease", "asked", values=["6", "4", "5"], scale=(1, 7), **kw)
        refused("refuses a mean of nothing (every value blank)",
                con, "q4e", "Ease", "asked", values=["", "", "", "", ""], scale=(1, 7), **kw)
        mean, n, blanks = record_mean(con, "stars", "Star rating", "rated",
                                      weighted=[("4.0", "10"), ("", ""), ("3.0", "2"), ("0", "0")], scale=(1, 5), **kw)
        expect("weighted rows: the mean is weighted by count, and a row nobody rated is left out (n 12)",
               (mean, n, blanks) == (3.83, 12, None))
        refused("weighted: refuses an average with no count beside it (a mean without its n)",
                con, "stars2", "Stars", "rated", weighted=[("4.0", "10"), ("3.5", "")], scale=(1, 5), **kw)
        refused("weighted: refuses a count with no average",
                con, "stars3", "Stars", "rated", weighted=[("4.0", "10"), ("", "2")], scale=(1, 5), **kw)
        try:
            with con:
                con.execute("INSERT INTO means (mean_id, label, total, n, base_id, base, computed_by, computed_at)"
                            " VALUES ('bare', 'x', 9, NULL, 'asked', 5, 'x', 'x')")
            expect("the schema refuses a mean stored without its n", False)
        except sqlite3.IntegrityError:
            expect("the schema refuses a mean stored without its n", True)
        try:
            with con:
                con.execute("INSERT INTO means (mean_id, label, total, n, blanks_excluded, base_id, base, computed_by,"
                            " computed_at) VALUES ('odd', 'x', 15, 3, 0, 'asked', 5, 'x', 'x')")
            expect("the schema refuses n and blanks that don't add up to the base", False)
        except sqlite3.IntegrityError:
            expect("the schema refuses n and blanks that don't add up to the base", True)
        con.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    failed = [label for label, ok in results if not ok]
    if failed:
        print(f"REFUSING: self-test failed {len(failed)} of {len(results)}")
        return 1
    print(f"self-test passed: {len(results)} of {len(results)}")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        sys.exit(self_test())
    print(__doc__)
    sys.exit(0)
