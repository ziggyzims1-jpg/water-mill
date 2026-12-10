# Making a starter release

For whoever makes a release of the starter (the release maker) and sends it out. This page
is not shipped in the starter (`starter/manifest.txt` does not list it). Nothing here is
run by `make verify`; each step below is run by the release maker, every time.

On a Mac, macOS's own make (3.81) is refused: type `gmake` wherever this page says `make`
(`brew install make`); the block below picks `gmake` itself when there is one. A starter's
`docs/START-HERE.md`, "What you need", has the whole explanation.

A release is a build of one commit of `main`: `bin/watermill starter build <dir>` writes the
starter, and with it `releases/<commit>.sha256`, the checksum of every file it ships. A copy
of the starter takes a later release with `scripts/take_release.py`, run from the later
release (the README of the starter, "Taking a later release"). That script can tell which
files a person changed only if the later release carries the checksum list of the release
their copy is on. Which releases are out is therefore data, not memory:
`starter/released-commits.txt` names each commit a release was sent from, and
`bin/watermill starter build` refuses, writing nothing, while one of them has no list in
`starter/files/releases/`.

## Step 1: build it, check it, and take it into a copy of the release out now

On `main`, clean and up to date, at the commit to release (`git switch main`,
`git pull --ff-only`, `make install`; the block runs `bin/watermill` with this checkout's
`.venv`, which `make install` makes), run this block from the top folder of this
checkout. It stops at the first step that fails.

```bash
set -euo pipefail
NEW=$(git rev-parse HEAD)
MAKE_CMD=$(command -v gmake || echo make)
PREV=$(awk '!/^#/ && NF {c = $1} END {print c}' starter/released-commits.txt)
if [ -n "$(git status --porcelain)" ]; then
  echo "release: the tree is not clean; a release is built from a commit, as it is" >&2
  exit 1
fi
WORK=$(mktemp -d)
echo "release: building $NEW (the release out now is $PREV) in $WORK"
# 1a. the build, and the new release's own gate
.venv/bin/python bin/watermill starter build "$WORK/new"
(cd "$WORK/new" && git init -q -b main && git add -A &&
  git commit -q -m "starter release $NEW" && "$MAKE_CMD" install && "$MAKE_CMD" verify)
# 1b. a copy of the release out now, built from its own commit by its own code
git worktree add --detach "$WORK/prev-source" "$PREV"
.venv/bin/python "$WORK/prev-source/bin/watermill" --root "$WORK/prev-source" \
  starter build "$WORK/copy"
git worktree remove --force "$WORK/prev-source"
(cd "$WORK/copy" && git init -q -b main && git add -A && git commit -q -m "a copy of $PREV")
# 1c. take the new release into it, as a person would, and run that copy's full gate
python3 "$WORK/new/scripts/take_release.py" "$WORK/copy" | tee "$WORK/dry-run.txt"
if grep -q -e "CONFLICT" -e "NO LIST" "$WORK/dry-run.txt"; then
  echo "release: an untouched copy of $PREV does not take $NEW cleanly; see $WORK/dry-run.txt" >&2
  exit 1
fi
python3 "$WORK/new/scripts/take_release.py" --apply "$WORK/copy"
(cd "$WORK/copy" && git add -A && "$MAKE_CMD" install && "$MAKE_CMD" verify)
echo "release: $NEW is ready to send; the starter is in $WORK/new"
```

What each part shows. 1a: the release builds, and its own gate passes in it. 1b and 1c: a
copy of the release out now, taken to the new one exactly as a person would take it,
passes its own full gate. This copy's full gate is the release maker's step and is never
run by `make verify`: this repository's gate takes a release into a copy and runs only a
few of the copy's checks (`tests/instance/test_take_release.py`,
`test_a_copy_that_took_a_release_is_sound`). A copy with no edits must take the release
with no conflict and with its list found; the block stops if it does not.

## Step 2: send it

Send `$WORK/new` the way the last release was sent. This page does not cover publishing.

## Step 3: once it is sent, record it

From the top folder of this checkout, on a branch of `main`, with `NEW` set to the commit
from step 1 (the block prints it) and a few words saying to whom it went:

```bash
set -euo pipefail
NEW=<the commit from step 1>
.venv/bin/python bin/watermill starter release-list "$NEW"
printf '%s  %s  %s\n' "$NEW" "$(date -u +%Y-%m-%d)" "<to whom>" >> starter/released-commits.txt
git add starter/released-commits.txt "starter/files/releases/$NEW.sha256"
git commit -m "starter: record the release built from ${NEW:0:8}"
```

then push the branch and merge it through a pull request as usual. `starter release-list`
writes the list from that commit's own tree (a scratch worktree of it), so it is the list
the build of step 1 wrote, byte for byte, if the tree was clean then. Until this is merged,
the next release's build refuses and names the missing list. Commit the record first, then
run the tests: on a branch whose HEAD is still the released commit, once `release-list` has
written the list the starter build refuses ("releases/<commit>.sha256 is written by the
build") until the list and the `released-commits.txt` line are committed, so every test that
builds the starter errors until then (seen on 2026-12-10).
