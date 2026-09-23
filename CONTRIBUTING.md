# How we contribute

This is the contribution standard for the Allerin in-house training program. It applies to every ticket, in both streams. Read it once, then follow it every time. Your mentor will hold you to it, and the review gate enforces parts of it automatically.

## The one rule that prevents most problems

One ticket, one branch, one merge request.

Each ticket is a single logical change, so it gets its own branch cut fresh from an up-to-date main, and its own merge request. Do not stack a new ticket on a previous ticket's branch. Do not bundle several tickets into one merge request. If a merge request covers more than one ticket, split it.

## How to submit your work

Every ticket produces a committed artifact in the repository. Nothing is delivered as a comment.

1. Start from the latest main: `git checkout main`, then `git pull`.
2. Cut a fresh branch named for the ticket: `git checkout -b a1-2-2-metaprogramming`. Always from main, never from another ticket's branch.
3. Do the work as real files, committed in small steps with clear messages.
4. Push, open the merge request, and fill in the template. The review agent runs automatically.
5. Address what the agent and your mentor flag, then it is ready to merge.

For a research or conceptual ticket that has no code, the deliverable is a short markdown writeup committed under `docs/`, still on its own branch and its own merge request. The form is the same. Only the artifact changes.

## How to ask a question

The comment thread on a ticket or merge request is for questions and discussion, not for delivering work. When you ask, ask well. A good question carries everything the mentor needs to answer it without opening your code:

- What you are trying to do.
- What you expected to happen.
- What actually happened, including the exact error or output.
- What you have already tried.
- The specific decision or answer you need.

Written that way, you get an answer in minutes. Written as a vague aside, your question waits, because someone has to reconstruct what you meant before they can help.

## Definition of done

A ticket is done when all of the following are true:

- The work is committed on its own branch and opened as a merge request from an up-to-date main.
- The merge request template is filled in honestly.
- Linters and formatters pass for whatever you touched, or you have marked them not applicable.
- No secrets, keys, or credentials are committed, and `.gitignore` covers them.
- You can explain every line of your change. If you cannot explain it, it is not done.
- The review gate passes and the mentor merges it.

A claim of done is not a deliverable. Accepted, merged work is.

## Make it fail before you call it done

Passing is not evidence. A check you have only ever watched succeed proves nothing, and a document written before your last commit describes code that no longer exists. Three things before you declare a merge request ready.

**Make every check fail on purpose.** Take each assertion you wrote and run four inputs through it: the exact opposite of the correct answer; an answer that keeps every technical term but inverts the claim; the empty or missing input; and a correct answer phrased differently from the one in your dataset. One should pass and three should fail. Put those four results in the merge request. If you cannot construct an input that makes your check fail, the check is measuring nothing, and saying so is a better deliverable than reporting a score.

**Read what came back.** Running something is not evaluating it. When a number moves, find out which case moved it before you write the sentence explaining it. When you compare two options, confirm that the better-scoring one is actually the better one, because the metric and the truth are not the same thing.

**Regenerate what you invalidated.** If you changed code that produces a file, a score, a prompt or a document, then everything describing that output is stale until you regenerate it or prove it did not move. Every number in a document needs a committed file behind it on this branch, and you must open that file rather than assume it agrees. A before-and-after taken across a change to the measuring instrument measures the instrument, not the change.

The full standard, with worked examples taken from this repository, is in the issue titled "Stream B working standard: make it fail before you call it done".

## Why we work this way

The one-ticket-one-branch rule is not bureaucracy, it is practice for real project work. On a live codebase, every feature or fix goes on its own branch cut from an up-to-date main, is reviewed on its own, and merges independently. You are building that habit now. A branch is a unit of work, not a unit of time, so we do not batch by day. Always branch from a fresh main, never from a previous branch.
