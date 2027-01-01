# Starting a new repository

From an empty repository to the first merged pull request. Each step names its rule or template; the rule itself is
there. Rules are numbers in [STANDARD.md](../STANDARD.md).

## Which kind is it?

Answer this first, because it decides the CI. Public only on purpose, never to save minutes (§0.6). GitHub offers
rulesets for a private repository with Pro, Team or Enterprise Cloud, not with Free
([about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets),
read 2026-12-30).

| Kind | A job costs | GitHub can require checks | CI to copy | Before a merge |
|---|---|---|---|---|
| **Public** | Nothing on GitHub's standard runners, the only ones allowed (§7B.15) | Yes | [One `Repository checks` job](required-checks.md#where-a-check-lives) and [the gate](required-checks.md#the-gate-job) | The ruleset holds the rules |
| **Private, Pro, Team or Enterprise Cloud** | Each job a whole minute or more | Yes | [Few jobs](required-checks.md#a-private-repository-where-every-job-bills), each required by its name, no gate | The ruleset holds the rules; the maintainer looks at the checks that have `paths` |
| **Private, Free** | The same | No | [Few jobs](required-checks.md#a-private-repository-where-every-job-bills), nothing required, no gate | The maintainer looks: every check green, branch up to date |
| **Private, on a runner of our own** | No minutes | As its plan says | As for a public one; the gate only where checks can be required | As its plan says |

Never put `paths` on a check that a ruleset requires: when it is skipped, the pull request stays blocked
([why](required-checks.md#a-private-repository-where-every-job-bills)).

## The steps

1. **Choose the licence** by the kind of repository (§7F.2).
2. **Create the repository** as private, or as public on purpose (§0.6), and name it by product and purpose (§3.5).
3. **Make one first commit** on `main` with `README.md` (§11.6), `LICENSE` and `.gitignore`, after a scan for secrets
   (§7C.6). Everything after it comes by pull request (§6.14).
4. **Open the first branch** with the files of steps 5 to 9.
5. **Write `CONTRIBUTING.md`** from [the template](documentation.md#template-contributingmd). It links to the rules and
   adds only what is specific.
6. **Add the leak patterns:** a `.gitleaks.toml` that keeps the default rules and adds your own formats (§7C.6).
7. **Add the hooks:** `.pre-commit-config.yaml` from [the hooks](required-checks.md#where-a-check-lives), with the check
   of commit messages (§6.8), which refuses what the shared check of the next step refuses. A repository that reads real
   records also gets, on the maintainer's machine, the check that compares them with the repository's values (§7A.4).
8. **Add the CI of your kind** from the table, the shared check of files and credits
   ([check-files-and-credits](https://github.com/Vercroft/.github/tree/main/check-files-and-credits), §6.8), and the
   settings of your language: [Python](python.md), [TypeScript](frontend.md), [Go](go.md), [Rust](rust.md).
9. **If it has dependencies or workflows,** add [the Dependabot file](dependabot.md#template), and for packages or images
   [the package age check](dependabot.md#the-dependency-age-workflow) (§7B.13).
10. **Open the pull request** and wait for its checks (§6.4).
11. **Set GitHub's settings** (§7C):
    - Public: secret scanning with push protection, private vulnerability reporting, CodeQL, and who may open pull
      requests (§7F.4).
    - Where GitHub can require checks: the ruleset (§7C.5), with the checks of your kind by name.
    - Where GitHub cannot require an up-to-date branch: switch on "Always suggest updating pull request branches"
      (Settings, under "Pull Requests"). The pull request then offers the update when its branch is behind `main`
      ([GitHub's page](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-suggestions-to-update-pull-request-branches)).
    - All: Dependabot alerts on (§7C.4), and no paid feature by accident (§7C.7).
12. **Merge it** with a merge commit, after the approval on its newest commit (§6.3, §6.13).
13. **Prove that CI can fail** (§4.2): on a second branch plant one small fault that a check should find, such as a
    failing test. CI must turn red. Close that pull request without merging. Never plant a real secret or a private name:
    GitHub keeps what was pushed.

A rule that comes later reaches the repository with its next change to that part (§1.9).
