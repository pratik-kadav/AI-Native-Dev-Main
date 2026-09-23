# Resolving merge conflicts (and avoiding them)

Git conflicts have tripped up a few people this week even when the code itself was fine: committed conflict markers, branches that carry another branch's commits, files deleted by accident while cleaning up. None of that is a coding problem, it is git mechanics, and this page is the fix.

## The one habit that prevents most conflicts

Branch fresh from an up-to-date main, every time.

```
git checkout main
git pull
git checkout -b your-ticket-name
```

If you always start from the latest main, your branch holds only your work, and there is usually nothing to conflict with. Most of the trouble this week came from branching off another branch instead of main.

## What a conflict looks like

When git cannot merge two changes automatically, it writes markers into the file:

```
<<<<<<< HEAD
your version
=======
the other version
>>>>>>> main
```

These markers are not code. If you commit them, the file is broken and the review gate will block you. Remove them and keep the correct content before you commit.

## If your branch is tangled, the simplest recovery

Do not hand-edit a messy merge. Start clean:

1. Note what you changed (copy the files your ticket touched).
2. `git checkout main`, then `git pull` to get the latest.
3. `git checkout -b your-ticket-name-v2`, a fresh branch from main.
4. Re-add only your ticket's files.
5. Commit, push, open the merge request.

This takes about five minutes and avoids every conflict-marker and accidental-deletion problem.

## The proper rebase, once you are comfortable

```
git checkout main
git pull
git checkout your-branch
git rebase main
```

If git reports a conflict, open the file, remove the `<<<<<<<`, `=======`, and `>>>>>>>` markers, keep the right content, then `git add` the file and `git rebase --continue`. When in doubt, `git rebase --abort` and use the fresh-branch recovery above.

## Two rules that would have saved this week

- Never commit a file that still contains `<<<<<<<`, `=======`, or `>>>>>>>`. Check first: `git grep -n "<<<<<<<"`.
- Cleaning up a branch is not the same as deleting files. If `git status` or your diff shows files being removed that you did not mean to touch, stop, those are probably your already-merged work.

## Before every push

- `git status`: are only the files you intended changed?
- Read your own diff: does it add your ticket and nothing else?
- `git grep "<<<<<<<"`: no conflict markers.

If any of this is unclear, ask your mentor. A two-minute question now beats a rejected merge request later.
