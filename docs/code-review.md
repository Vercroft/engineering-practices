# Testing and reviewing a change

How to do what standard §4.8, §4.9 and §5.4 ask: who runs which check, what a reviewer reads and tries, and how to know
that a test can fail. It fits any language and any team, one person included. "Our own" marks what no source gives.

## In short

- The author runs all the tests once, on the finished code. CI runs them once. The reviewer does not run them all again.
- The reviewer reads every changed line.
- The reviewer tries only the changed part, as much as its risk asks for.
- The review ends with three lines: what was tried, what was only read, what nobody tried.

## Who runs which check

**CI** (continuous integration) is a service that runs the checks by itself on every proposed change. The **suite** is
all the tests of a repository. The **head** is the newest commit of the change.

1. While working, the author runs only the tests of the part being changed.
2. When the code is finished, the author runs the whole suite once.
3. CI runs it once, on the head.
4. The reviewer looks at CI's result and does not run the suite again. Apache DataFusion tells its reviewers the same:
   "There is normally no need to rerun locally any tests that CI has already run" [DF].

This holds only where CI runs the whole suite. Where it runs less, someone runs the missing part, once.

These are not repeats, because each tells something new:

- a **regression test** (a test that keeps a fixed fault from coming back), shown to fail before the fix;
- a **planted fault** (a small mistake made on purpose, to see whether a test notices);
- CI on a new head, or on another system or version;
- CI on the default branch after a merge, when branches are merged while they are behind it, or when that run deploys;
- a check of something outside the code that may have changed: links, security advisories, the age of a version.

**A test that fails and then passes on the same code** is a warning, not a pass. Find the cause: it can be in the code
and not in the test, and then "ignoring the test means ignoring a production bug" [FLAKY]. If the cause was outside,
such as a network that was down, say so in the pull request and run it again.

The other side: teams with very many tests do run a failed test again, to sort the results. They then record it and fix
it later. Gradle does this, and says that it alone "only hides the problems and gives you a false sense of security"
[GRADLE].

## What to read, in which order

1. **The description.** Does the change make sense at all?
2. **The main part.** "Look at the most important part of the change first" [NAV]: a wrong design there makes the rest
   not worth reading yet.
3. **The tests.** They say what the change should do. Would each one fail if the code were broken [LOOK]?
4. **Every other changed line** [LOOK], and enough of the file around it to understand it.

Read a change of several commits commit by commit.

## What to try, by risk

The risk grows from top to bottom, and a change takes the last row that fits any part of it. The rows are our own.
Google's guide says only that trying a change matters most "when it has a user-facing impact" [LOOK].

| The change | Read | Try |
|---|---|---|
| Words, moved code | Every line; that moved lines only moved | Nothing |
| Ordinary code | Every line and its tests | The changed part once, when its tests leave a doubt |
| What a person sees | The same | Also use the changed part yourself, as that person would |
| Privacy, security, sign-in, money, data that can be lost, a rule that decides something | The same, and the code that calls it | Also at most three planted faults, author and reviewer together, and broken input: empty, too long, twice, late, without permission |

For the last row, [security-review.md](security-review.md) says what to try for each part that an application can have.

## How to plant a fault

A change gets at most three, on changed lines only, and only where the last row above applies (standard §4.2,
decision, 2027-01-01).

1. Start with everything committed, so that the fault is easy to undo.
2. Change one thing in the changed lines: turn a comparison round, remove a condition, return early.
3. Run the tests of that part. One of them should fail.
4. Undo the fault, and check that no difference is left.

An example. The rule is "an order of 50 or more ships free":

```text
code:  free = total >= 50
test:  an order of 80 ships free
```

Change `>=` to `>`. The test still passes, so nobody checks an order of exactly 50. Add that test, plant the same fault
again, and now it fails. Undo the fault and keep the test.

Choose faults the author did not report trying. Tools can plant them too, which is called mutation testing. Google does
it on changed code only, during review [MUT], and found such faults to be "coupled with real faults" [REAL].

## Why a green run is weak evidence

A passing test shows that the code does what the test says, not that the test says the right thing. When the same
author writes both, one wrong idea can be in both. When someone misread a requirement, "it is likely that the
programmer will carry the same misunderstanding into tests of his or her own program" [MYERS]. The order example shows
it: whoever thinks "more than 50" writes `>` and tests an order of 80. So compare the tests with the requirement, not
with the code.

## A check that can really fail

A fault is seen only if the test reaches it, it changes something, and the test looks at what changed [RIPR].

- **A stand-in reacts to the code.** A stand-in is a simple replacement for a real part, such as a fake server. To
  test a time limit, it stays silent until the code gives up. One that reports "timed out" by itself also passes when
  the code sets no limit. A stand-in that behaves unlike the real part makes tests pass that should not [FAKE].
- **Start from values that are not the default.** To test "clear the search", first search for something (our own rule,
  from [RIPR]).
- **Compare what a person relies on:** the total on the receipt, not whether two lists are the same object in memory.
  In Google's words, "usually you should care only what the result is" [STATE].
- **Check a value at rest.** If something else also sets the value, wait until nothing changes it any more (our own
  rule). Wait for the condition, never for a fixed time [WAIT].

## How to end a review

Say what you did, so that the next person knows what is still open. Google asks a reviewer who read only a part to
"note in a comment which parts you reviewed" [LOOK]. For example:

```text
Tried: three faults in the discount rule; two were caught, the third now has a test.
Only read: the change to the invoice text.
Tried by nobody: an order in a second currency.
```

## For your situation

- **You work alone.** You are the author and the reviewer (standard §5.1). Run the suite once, then read the whole
  difference from top to bottom as if someone else had written it, after a break if you can (our own experience). GitHub
  suggests the same reading, and "checking for accidental changes" [SELF]. Plant the faults the table asks for and write
  the three lines in the pull request.
- **A small team.** Each author does the same. A high-risk change also gets one other person (standard §5.2), who reads
  every line and tries the changed part.
- **A large team.** One reviewer answers for the whole change. For a part that person cannot judge, ask someone who
  knows it, one after the other and not in parallel (standard §5.2). Each says which part they read.
- **An open source project with changes from strangers.** Read the change before you run any of it on your machine.
  Build scripts and tests are code too. Let CI wait for your approval, and be "especially alert" to changed workflow
  files [FORK]. Plant faults only after reading.
- **A repository without CI** (standard §4.6). The hook that runs before a push checks a clean copy of the pushed
  commit. That one run is the author's and CI's. Post its result on the pull request, so that the reviewer can see it.

## The other side

Some projects ask a reviewer to run the code. One says reviewers "should not assume that the code works, but should
run and test it themselves" [ART]. Python asks for the whole suite "if you have time" [PY]. In Bitcoin Core, "I have
tested the code" means trying the change and running the tests [BTC]. GitLab asks reviewers to test the change locally
[GL]. Developers who were asked are split: many leave it to CI, others always run what a person sees [HN].

They are right where CI is missing or runs less than the suite, where a fault cannot be taken back, or where results
depend on the machine. Then agree who runs what, and write it down. Very large projects go the other way and do not run
every test before a merge, because it is "too expensive" [CI].

## If part of the code was written by an AI tool

You can skip this section if you use none. Everything above stays the same, and a person still answers for every line.
Two things need more care:

- **Tests written after the code by the same tool.** Code and tests "may share similar assumptions or errors" [AI1].
  In one study, tests generated after faulty code detected faults at a rate of 14%, tests generated independently at
  25% [AI2]. Write the expected results from the requirement, before or apart from the code.
- **Planted faults.** They matter more here. The operator in one case study put it so: "I don't trust a test just
  because it passes" [AI3].

## Sources (read 2026-12-26)

- Google's review guide: [LOOK] [what to look
  for](https://google.github.io/eng-practices/review/reviewer/looking-for.html), [NAV] [navigating a
  change](https://google.github.io/eng-practices/review/reviewer/navigate.html)
- Software Engineering at Google: [STATE] [chapter 12](https://abseil.io/resources/swe-book/html/ch12.html), [FAKE]
  [chapter 13](https://abseil.io/resources/swe-book/html/ch13.html), [CI]
  [chapter 23](https://abseil.io/resources/swe-book/html/ch23.html)
- Tests: [MYERS] The Art of Software Testing, chapter 2, in a [university's
  summary](https://www.cs.purdue.edu/homes/bxd/307/MyersChap02.html), [RIPR]
  [arXiv:2210.17215](https://arxiv.org/abs/2210.17215), [MUT] [arXiv:2102.11378](https://arxiv.org/abs/2102.11378),
  [REAL] [arXiv:2103.07189](https://arxiv.org/abs/2103.07189), [WAIT] Martin Fowler, [non-determinism in
  tests](https://martinfowler.com/articles/nonDeterminism.html)
- Failing and passing on the same code: [FLAKY]
  [Google Testing Blog](https://testing.googleblog.com/2017/04/where-do-our-flaky-tests-come-from.html) (2017), [GRADLE]
  [Gradle](https://blog.gradle.org/how-we-handle-flaky-tests-in-gradle) (2022)
- Projects: [DF] [Apache DataFusion](https://datafusion.apache.org/contributor-guide/pr_review.html), [ART]
  [Adversarial Robustness Toolbox](https://github.com/Trusted-AI/adversarial-robustness-toolbox/wiki/Code-Reviews), [PY]
  [Python](https://devguide.python.org/getting-started/pull-request-lifecycle/), [BTC]
  [Bitcoin Core](https://github.com/bitcoin/bitcoin/blob/master/CONTRIBUTING.md), [GL]
  [GitLab](https://docs.gitlab.com/development/code_review/)
- GitHub: [SELF] [helping others review your
  changes](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/getting-started/helping-others-review-your-changes),
  [FORK] [runs from forks](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks)
- People's experience only: [HN] [a Hacker News thread](https://news.ycombinator.com/item?id=30577735) (2022)
- The section on AI tools only: [AI1] [arXiv:2606.15283](https://arxiv.org/abs/2606.15283), [AI2]
  [arXiv:2607.05139](https://arxiv.org/abs/2607.05139), [AI3] [arXiv:2610.08651](https://arxiv.org/abs/2610.08651)
