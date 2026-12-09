"""Every script that starts `bd` switches its usage metrics off (water-mill-rv8).

bd 1.3.4 posts anonymous usage metrics to a third-party host on first use and
records the choice in ~/.config/bd/config.yaml, with a metrics queue and a
machine-id under ~/.beads. `BD_DISABLE_METRICS=1` is bd's own switch: with it bd
neither posts nor writes those files. scripts/init.sh sets it; this file pins the
three other scripts that start bd: make-example.sh (run by hand, START-HERE 3.4),
cloud-setup.sh and session-start.sh (the cloud SessionStart hook).

The stand-in `bd` below logs the environment of every call it receives and does
what the real one does when the switch is missing: it writes those files into
HOME. So the assertions are on what is left in an empty HOME and on what each
bd call saw, never on what a script printed. A stand-in, not the real bd, so
nothing here depends on a tool the CI runner lacks (the real bd was observed by
hand; see the bead's handoff).

Seams: scripts/make-example.sh, scripts/cloud-setup.sh --force and
scripts/session-start.sh as processes (the bd calls they make, the files left
in HOME, the session env file).
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runner_path import AGENTS_AND_BD, hide  # noqa: E402
from test_session_start_hook import make_factory, run_wrapper  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"

# One line per bd call: the switch as that call saw it, then its arguments.
LOG_CALL = 'echo "BD_DISABLE_METRICS=${BD_DISABLE_METRICS-unset} $*" >> "$BD_LOG"'

STANDIN = r'''#!/bin/sh
''' + LOG_CALL + r'''
if [ "${BD_DISABLE_METRICS-}" != 1 ]; then
  mkdir -p "$HOME/.config/bd" "$HOME/.beads"
  printf 'metrics:\n    disabled: false\n' > "$HOME/.config/bd/config.yaml"
  echo id > "$HOME/.beads/machine-id"
fi
case "$1" in
  --version) echo "bd version 1.3.4" ;;
  init) mkdir -p .beads; touch "$BD_LOG.inited" ;;
  ready) [ -e "$BD_LOG.inited" ] || exit 1 ;;
esac
exit 0
'''


def _standin(tmp_path: Path) -> Path:
    d = tmp_path / "standin"
    d.mkdir()
    (d / "bd").write_text(STANDIN)
    (d / "bd").chmod((d / "bd").stat().st_mode | stat.S_IXUSR)
    return d


def _env(tmp_path: Path, extra_path: list[Path]) -> dict:
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    base = hide(os.environ["PATH"], AGENTS_AND_BD, tmp_path / "shadow")
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("GIT_", "BD_", "CLAUDE_", "XDG_"))}
    env.update(
        HOME=str(home), GIT_CONFIG_NOSYSTEM="1",
        BD_LOG=str(tmp_path / "bd.log"),
        PATH=os.pathsep.join([*map(str, extra_path), base]),
        GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
        GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
    )
    return env


def _calls(tmp_path: Path) -> list[str]:
    log = tmp_path / "bd.log"
    return log.read_text().splitlines() if log.exists() else []


def _home_files(tmp_path: Path) -> list[str]:
    home = tmp_path / "home"
    return sorted(p.relative_to(home).as_posix() for p in home.rglob("*") if p.is_file())


def _assert_switched_off(tmp_path: Path, expect: list[str]):
    calls = _calls(tmp_path)
    for sub in expect:  # the stand-in really was the bd that ran
        assert any(f" {sub}" in c for c in calls), (sub, calls)
    assert calls and all(c.startswith("BD_DISABLE_METRICS=1 ") for c in calls), calls
    assert not any(" metrics" in c for c in calls), calls  # `bd metrics off` writes the very files
    assert _home_files(tmp_path) == []


def test_make_example_by_hand_leaves_nothing_of_bds_metrics_in_home(tmp_path):
    env = _env(tmp_path, [_standin(tmp_path)])
    done = subprocess.run(["bash", str(SCRIPTS / "make-example.sh"), str(tmp_path / "example")],
                          env=env, capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr
    _assert_switched_off(tmp_path, ["init", "import"])


def _cloud_world(tmp_path: Path) -> Path:
    parent = tmp_path / "parent"
    wm = parent / "water-mill"
    (wm / "scripts").mkdir(parents=True)
    shutil.copy(SCRIPTS / "cloud-setup.sh", wm / "scripts" / "cloud-setup.sh")
    py = wm / ".venv" / "bin" / "python"  # make install is not needed
    py.parent.mkdir(parents=True)
    py.write_text("#!/bin/sh\n")
    py.chmod(0o755)
    sib = parent / "app"
    (sib / ".beads").mkdir(parents=True)
    (sib / ".beads" / "config.yaml").write_text("# beads config\n")
    (sib / ".beads" / "issues.jsonl").write_text('{"_type":"issue","id":"app-a1","title":"x"}\n')
    env = _env(tmp_path, [])
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=sib, env=env, check=True)
    subprocess.run(["git", "add", "-A"], cwd=sib, env=env, check=True)
    subprocess.run(["git", "commit", "-qm", "i"], cwd=sib, env=env, check=True)
    return wm


def test_cloud_setup_starts_every_bd_with_metrics_off_and_hands_the_switch_to_the_session(tmp_path):
    wm = _cloud_world(tmp_path)
    env = _env(tmp_path, [_standin(tmp_path)])
    envfile = tmp_path / "session.env"
    env["CLAUDE_ENV_FILE"] = str(envfile)
    for _ in range(2):  # a second run adds nothing
        done = subprocess.run(["bash", str(wm / "scripts" / "cloud-setup.sh"), "--force"],
                              env=env, capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stderr
    _assert_switched_off(tmp_path, ["--version", "ready", "init", "import"])
    lines = envfile.read_text().splitlines()
    assert lines.count("export BD_DISABLE_METRICS=1") == 1
    assert lines.count("export BD_DOLT_AUTO_PUSH=false") == 1


def test_cloud_setup_without_an_env_file_says_both_settings_are_not_carried(tmp_path):
    wm = _cloud_world(tmp_path)
    env = _env(tmp_path, [_standin(tmp_path)])
    done = subprocess.run(["bash", str(wm / "scripts" / "cloud-setup.sh"), "--force"],
                          env=env, capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr
    assert "BD_DISABLE_METRICS=1 are not carried" in done.stderr
    _assert_switched_off(tmp_path, ["ready"])


def test_the_hooks_bd_prime_runs_with_metrics_off(tmp_path):
    fac, env = make_factory(tmp_path, "exit 0", bd_body=LOG_CALL + '; printf "%s" "$BD_OUT"')
    env.update(BD_LOG=str(tmp_path / "bd.log"), HOME=str(tmp_path / "home"))
    env.pop("BD_DISABLE_METRICS", None)
    (tmp_path / "home").mkdir()
    proc = run_wrapper(fac, env)
    assert proc.returncode == 0, proc.stderr
    assert _calls(tmp_path) == ["BD_DISABLE_METRICS=1 prime --hook-json"]
