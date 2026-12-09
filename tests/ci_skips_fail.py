"""A skip is a failure when the suite runs in CI.

A test that skips because a tool is missing cannot fail, and CLAUDE.md's rule is
that a step that cannot fail must not be part of a green result. On GitHub's
runner 25 tests skipped on every run for want of `bd` while the check stayed
green. GitHub sets `CI=true`; with it set, every skipped test is reported as a
failure that says what it skipped for, so the hole cannot reopen silently. On a
person's machine (no `CI`, or `CI=false` or `0`) a skip stays a skip.

A whole module skipped while it is collected (`pytest.importorskip`, or
`pytest.skip(..., allow_module_level=True)`) fails the same way, as a collection
error. An expected failure (`xfail`) is not a skip and is left alone. Loaded by
tests/conftest.py (`pytest_plugins`); tests/test_ci_skips_fail.py runs it in a
child pytest, in both settings.
"""

from __future__ import annotations

import os

import pytest


def in_ci(environ=os.environ) -> bool:
    return environ.get("CI", "").strip().lower() not in ("", "0", "false", "no")


def _refusal(longrepr) -> str:
    reason = longrepr[2] if isinstance(longrepr, tuple) else str(longrepr)
    return (
        f"skipped in CI (CI={os.environ.get('CI')}): {reason}. A skip cannot fail, so CI "
        "refuses it: install the missing tool on the runner, or remove the skip."
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.skipped and not hasattr(report, "wasxfail") and in_ci():
        report.outcome = "failed"
        report.longrepr = _refusal(report.longrepr)


@pytest.hookimpl(hookwrapper=True)
def pytest_make_collect_report(collector):
    outcome = yield
    report = outcome.get_result()
    if report.skipped and in_ci():
        report.outcome = "failed"
        report.longrepr = _refusal(report.longrepr)
