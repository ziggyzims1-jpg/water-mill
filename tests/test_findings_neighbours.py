"""Findings worth reading together: the section of `findings-pr` and the notice of `remember`.

Seams (and why there):
  1. `watermill findings-pr` through `cli.main` against a real temporary git repository:
     what the owner reads, and the only seam that sees the base ref and the merge base.
  2. `watermill remember` through `cli.main` with a temporary factory root: stdout, stderr,
     the exit code and the line on disk are what an agent gets.
  3. `findingspr.render`, pure: the two bounds, which need many findings.
The texts are built so the share of words is countable by hand: every word below is one token,
so two findings sharing 4 words of 6 in all share two thirds, 2 of 10 a fifth.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from watermill import cli, findingspr

NEAR = "alpha bravo charlie delta echo"
NEAR_TOO = "alpha bravo charlie delta foxtrot"
FILE = "kilo lima mike november oscar papa"
FILE_TOO = "kilo lima quebec romeo sierra tango"  # 2 of 10 words: enough on a shared file only
APART = "uniform victor whiskey yankee zulu"
HEADING = ("**Worth reading together** (a reading list by shared words, not a claim that any "
           "two findings contradict):")


def row(fid: str, text: str, path: str = "a.py", cell: str = "", **more) -> str:
    return json.dumps({"kind_of_line": "finding", "id": fid, "kind": "lesson", "cell": cell,
                       "text": text, "observed_at": "2026-01-05", "root_cause": "pending",
                       "tags": ["t"], "refs": {"paths": [path]} if path else {}, **more},
                      sort_keys=True)


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                   capture_output=True, text=True, check=True)


def commit(repo: Path, *lines: str) -> None:
    with (repo / "knowledge" / "findings.jsonl").open("a") as f:
        f.writelines(line + "\n" for line in lines)
    git(repo, "add", "-A")
    git(repo, "commit", "-m", "findings")


def branch(tmp_path: Path, base: list[str], added: list[str]) -> Path:
    repo = tmp_path / "repo"
    (repo / "knowledge").mkdir(parents=True)
    git(repo, "init", "-b", "main")
    commit(repo, *base)
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(repo, "checkout", "-b", "claude/x-findings")
    commit(repo, *added)
    return repo


def description(repo: Path, capsys, *args: str) -> str:
    assert cli.main(["--root", str(repo), "findings-pr", *args]) == 0
    return capsys.readouterr().out


def main_line(repo: Path) -> str:
    tip = subprocess.run(["git", "-C", str(repo), "rev-parse", "--short", "origin/main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    return f"This description was worked out against origin/main at {tip}.\n\n"


def pair_lines(out: str) -> list[str]:
    if HEADING not in out:
        return []
    return out.split(HEADING + "\n\n", 1)[1].split("\n\n", 1)[0].splitlines()


LISTING = """### f-new
- kind: lesson; cause: pending; cell: factory; observed: 2026-01-05
- recorded by: not recorded; beads: none; tags: t
- paths: a.py
- text: {text}
"""


def test_a_near_copy_is_listed_after_the_count_and_the_rest_is_byte_for_byte(tmp_path, capsys):
    repo = branch(tmp_path, [row("f-old", NEAR, path="other.py")], [row("f-new", NEAR_TOO)])
    assert description(repo, capsys) == (
        "1 finding(s) appended to `knowledge/findings.jsonl`, no line changed or removed.\n\n"
        + main_line(repo) + HEADING + "\n\n"
        "- f-new with f-old (says nearly the same, already recorded): " + NEAR + "\n\n"
        + LISTING.format(text=NEAR_TOO))


def test_nothing_worth_reading_means_no_section_at_all(tmp_path, capsys):
    repo = branch(tmp_path, [row("f-old", APART)], [row("f-new", FILE)])
    assert description(repo, capsys) == (
        "1 finding(s) appended to `knowledge/findings.jsonl`, no line changed or removed.\n\n"
        + main_line(repo) + LISTING.format(text=FILE))


@pytest.mark.parametrize("typed", ["a.py", "./a.py"])  # paths are typed by hand
def test_one_file_and_a_fair_share_of_words_is_same_files(tmp_path, capsys, typed):
    repo = branch(tmp_path, [row("f-old", FILE, path=typed)], [row("f-new", FILE_TOO)])
    assert pair_lines(description(repo, capsys)) == [
        "- f-new with f-old (same files, already recorded): " + FILE]


@pytest.mark.parametrize("old", [
    row("f-old", FILE, path="b.py"),          # the same words, another file
    row("f-old", FILE, cell="someproject"),   # the same path in another project is another file
    row("f-old", APART),                      # the same file, nothing shared
    row("f-old", FILE, path=""),
], ids=["other-file", "other-project", "no-words", "no-paths"])
def test_a_fair_share_of_words_alone_or_a_file_alone_is_not_enough(tmp_path, capsys, old):
    repo = branch(tmp_path, [old], [row("f-new", FILE_TOO)])
    assert pair_lines(description(repo, capsys)) == []


def test_a_superseded_rejected_or_merely_proposed_finding_is_not_a_neighbour(tmp_path, capsys):
    gone = json.dumps({"kind_of_line": "supersede", "id": "f-gone", "by": "f-else"})
    dropped = json.dumps({"kind_of_line": "reject", "id": "f-dropped"})
    repo = branch(tmp_path, [row("f-gone", NEAR), gone, row("f-guess", NEAR, author="agent"),
                             row("f-dropped", NEAR, author="agent"), dropped],
                  [row("f-new", NEAR_TOO)])
    assert pair_lines(description(repo, capsys)) == []


def test_a_finding_this_pull_request_supersedes_is_not_listed(tmp_path, capsys):
    repo = branch(tmp_path, [row("f-old", NEAR)],
                  [row("f-new", NEAR_TOO),
                   json.dumps({"kind_of_line": "supersede", "id": "f-old", "by": "f-new"})])
    assert pair_lines(description(repo, capsys)) == []


def test_an_appended_finding_the_base_has_since_merged_and_superseded_is_not_listed():
    merged = row("f-new", NEAR_TOO)
    gone = json.dumps({"kind_of_line": "supersede", "id": "f-new", "by": "f-else"})
    base = "\n".join([row("f-old", APART), merged, gone]) + "\n"
    out = findingspr.render([merged, row("f-other", NEAR)], base)
    assert "### f-new" in out and pair_lines(out) == []


def sharing(shared: int, apart: int) -> tuple[str, str]:
    """Two texts with `shared` words in common of `shared + apart` in all."""
    both = " ".join(f"both{n}" for n in range(shared))
    return f"{both} only", both + "".join(f" other{n}" for n in range(apart - 1))


@pytest.mark.parametrize("shared, apart, path, label", [
    (6, 19, "b.py", "says nearly the same"),  # 6 of 25 is 0.24
    (5, 16, "b.py", None),                    # 5 of 21 is 0.238
    (3, 17, "a.py", "same files"),            # 3 of 20 is 0.15
    (2, 12, "a.py", None),                    # 2 of 14 is 0.143
])
def test_where_the_two_thresholds_lie(shared, apart, path, label):
    new, old = sharing(shared, apart)
    listed = pair_lines(findingspr.render([row("f-new", new)], row("f-old", old, path) + "\n"))
    assert [line.split("(")[1].split(",")[0] for line in listed] == ([label] if label else [])


def test_a_finding_appended_and_superseded_in_one_pull_request_is_not_listed():
    gone = json.dumps({"kind_of_line": "supersede", "id": "f-new", "by": "f-else"})
    assert pair_lines(findingspr.render([row("f-new", NEAR), gone], row("f-old", NEAR))) == []


def test_two_new_findings_that_name_each_other_are_one_line(tmp_path, capsys):
    repo = branch(tmp_path, [row("f-old", APART)], [row("f-one", NEAR), row("f-two", NEAR_TOO)])
    assert pair_lines(description(repo, capsys)) == [
        "- f-one with f-two (says nearly the same, in this pull request): " + NEAR_TOO]


def test_findings_that_reached_the_base_after_the_branch_was_cut_are_compared(tmp_path, capsys):
    repo = branch(tmp_path, [row("f-old", APART)], [row("f-new", NEAR_TOO)])
    git(repo, "checkout", "main")
    commit(repo, row("f-later", NEAR))
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(repo, "checkout", "claude/x-findings")
    out = description(repo, capsys)
    assert out.startswith("1 finding(s)") and "### f-later" not in out
    assert pair_lines(out) == [
        "- f-new with f-later (says nearly the same, already recorded): " + NEAR]


def test_long_text_is_cut_to_its_first_words(tmp_path, capsys):
    long = "a1 b2 c3 d4 e5 f6 g7 h8 i9 j10 k11 l12 m13 n14"
    repo = branch(tmp_path, [row("f-old", long)], [row("f-new", long)])
    assert pair_lines(description(repo, capsys))[0].endswith(
        "): a1 b2 c3 d4 e5 f6 g7 h8 i9 j10 k11 l12 ...")


def test_no_new_finding_is_in_more_than_three_lines_and_the_rest_are_counted():
    # Five copies are ten pairs. Closest first, then file order: the first four fill up among
    # themselves (six lines), so the fifth has nobody left with room.
    out = findingspr.render([row(f"f-{n}", NEAR) for n in range(5)])
    listed = pair_lines(out)
    pairs = [line for line in listed if " with " in line]
    assert len(pairs) == 6
    for n in range(5):
        assert sum(f"f-{n}" in line.split(" (")[0] for line in pairs) <= 3
    assert listed[-1] == ("- 4 more pair(s) not listed "
                          "(30 lines at most, 3 for one appended finding).")


def test_a_recorded_finding_may_be_beside_more_than_three_appended_ones():
    new = [row(f"f-{n}", f"{NEAR} own{n} its{n} his{n} her{n}") for n in range(5)]
    listed = pair_lines(findingspr.render(new, row("f-old", NEAR) + "\n"))
    assert sum("with f-old (" in line for line in listed) == 5


def test_thirty_lines_at_most_the_closest_first_and_a_count_of_what_was_left_out():
    # 39 pairs sharing 2 words of 10 on a file of their own, then one exact copy, last in the file.
    base, new = [], []
    for n in range(39):
        base.append(row(f"f-old{n}", f"k{n}a k{n}b c{n} d{n} e{n} f{n}", path=f"{n}.py"))
        new.append(row(f"f-new{n}", f"k{n}a k{n}b g{n} h{n} i{n} j{n}", path=f"{n}.py"))
    base.append(row("f-oldcopy", NEAR, path="copy.py"))
    new.append(row("f-newcopy", NEAR, path="copy.py"))
    listed = pair_lines(findingspr.render(new, "\n".join(base) + "\n"))
    assert len(listed) == 31
    assert listed[0].startswith("- f-newcopy with f-oldcopy (says nearly the same")
    assert listed[-1] == ("- 10 more pair(s) not listed "
                          "(30 lines at most, 3 for one appended finding).")


# -- remember ----------------------------------------------------------------


def remember(root: Path, capsys, text: str, *extra: str) -> tuple[int, str, str]:
    code = cli.main(["--root", str(root), "remember", "", "lesson", text, "--cause", "pending",
                     "--tag", "t", "--path", "a.py", "--on", "2026-01-05", *extra])
    done = capsys.readouterr()
    return code, done.out, done.err


def stored(root: Path) -> list[dict]:
    text = (root / "knowledge" / "findings.jsonl").read_text()
    return [json.loads(line) for line in text.splitlines()]


def seeded(root: Path, *lines: str) -> Path:
    (root / "knowledge").mkdir(parents=True)
    (root / "knowledge" / "findings.jsonl").write_text("".join(x + "\n" for x in lines))
    return root


def test_remember_writes_the_same_line_and_prints_the_notice_only_with_a_neighbour(
        tmp_path, capsys):
    plain = seeded(tmp_path / "plain", row("f-old", APART))
    close = seeded(tmp_path / "close", row("f-old", NEAR))
    code_a, out_a, err_a = remember(plain, capsys, NEAR_TOO)
    code_b, out_b, err_b = remember(close, capsys, NEAR_TOO)
    assert (code_a, code_b) == (0, 0)

    def unstamped(line: dict) -> dict:
        return {k: v for k, v in line.items() if k not in ("id", "recorded_at")}

    new_a, new_b = stored(plain)[-1], stored(close)[-1]
    assert unstamped(new_a) == unstamped(new_b)
    assert out_a.replace(new_a["id"], "ID") == out_b.replace(new_b["id"], "ID")
    assert err_a == ""
    assert err_b == (f"notice: {new_b['id']} says nearly the same as f-old; read it with "
                     "`watermill recall --detail f-old`\n")


def test_remember_names_the_closest_of_several_and_counts_the_rest(tmp_path, capsys):
    root = seeded(tmp_path, row("f-a", NEAR), row("f-b", NEAR_TOO), row("f-c", APART))
    err = remember(root, capsys, NEAR_TOO)[2]
    assert " says nearly the same as f-b (and 1 more); read it with " in err
    assert err.count("\n") == 1


def test_remember_says_nothing_about_a_finding_that_only_shares_the_file(tmp_path, capsys):
    root = seeded(tmp_path, row("f-old", FILE))
    assert remember(root, capsys, FILE_TOO)[2] == ""


def test_remember_does_not_name_the_finding_it_supersedes_or_a_proposal(tmp_path, capsys):
    root = seeded(tmp_path, row("f-old", NEAR), row("f-guess", NEAR, author="agent"))
    code, out, err = remember(root, capsys, NEAR_TOO, "--supersedes", "f-old",
                              "--why", "the echo is a foxtrot now")
    assert (code, err) == (0, "") and "supersedes f-old" in out


def test_a_comparison_that_fails_neither_fails_remember_nor_loses_the_line(
        tmp_path, capsys, monkeypatch):
    def broken(*_):
        raise RuntimeError("boom")

    monkeypatch.setattr("watermill.recall.neighbours", broken)
    root = seeded(tmp_path, row("f-old", NEAR))
    code, out, err = remember(root, capsys, NEAR_TOO)
    new = stored(root)[-1]
    assert code == 0 and new["text"] == NEAR_TOO and new["id"] in out
    assert err == f"notice: could not compare {new['id']} with the graph (RuntimeError)\n"


def test_a_stderr_that_cannot_be_written_does_not_fail_remember(tmp_path, capsys, monkeypatch):
    class Closed:
        def write(self, _):
            raise OSError("closed")

        def flush(self):
            raise OSError("closed")

    root = seeded(tmp_path, row("f-old", NEAR))
    monkeypatch.setattr("sys.stderr", Closed())
    code = cli.main(["--root", str(root), "remember", "", "lesson", NEAR_TOO, "--cause",
                     "pending", "--tag", "t"])
    assert code == 0 and stored(root)[-1]["text"] == NEAR_TOO
