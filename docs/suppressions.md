# Lint suppressions

One policy for suppressing a lint or type-check finding in code, for Python, TypeScript/JavaScript, Rust, Go and
GitHub Actions workflows (zizmor),
adopted by standard §3.2 and linked from [python.md](python.md), [frontend.md](frontend.md), [rust.md](rust.md) and
[go.md](go.md).
Researched 2026-10-21; Pyrefly added 2026-12-11.

## Sources (read 2026-10-21)

Primary:

- [RUFF] ruff: [error suppression](https://docs.astral.sh/ruff/linter/#error-suppression),
  [RUF100 unused-noqa](https://docs.astral.sh/ruff/rules/unused-noqa/), [PGH004 blanket-noqa](https://docs.astral.sh/ruff/rules/blanket-noqa/)
- [MYPY] mypy: [error codes](https://mypy.readthedocs.io/en/stable/error_codes.html),
  [configuration](https://mypy.readthedocs.io/en/stable/config_file.html) (`warn_unused_ignores` is part of `--strict`)
- [PYR] Pyrefly 1.5.0, at its tag (read 2026-12-11):
  [error suppressions](https://github.com/facebook/pyrefly/blob/1.5.0/website/docs/error-suppressions.mdx),
  [`enabled-ignores`, `type-ignore-unknown-tag-behavior` and the `legacy` preset](https://github.com/facebook/pyrefly/blob/1.5.0/website/docs/configuration.mdx),
  [`unused-ignore`](https://github.com/facebook/pyrefly/blob/1.5.0/website/docs/error-kinds.mdx#unused-ignore) and
  `pyrefly check --help`; `ignore-without-code` is "Since version 1.6.0" in the
  [`main` docs](https://github.com/facebook/pyrefly/blob/main/website/docs/error-kinds.mdx#ignore-without-code)
- [BIO] Biome: [suppressions](https://biomejs.dev/analyzer/suppressions/)
- [ESL] ESLint: [disable comments and descriptions](https://eslint.org/docs/latest/use/configure/rules)
- [OXC] Oxlint: [ignore comments](https://oxc.rs/docs/guide/usage/linter/ignore-comments.html)
- [TS] TypeScript 3.9: [`@ts-expect-error`](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-3-9.html)
- [REF] Rust reference: [lint attributes](https://doc.rust-lang.org/reference/attributes/diagnostics.html) (`expect`,
  `reason`); Clippy [lint list](https://clippy.rust-lang.org/master/index.html) (`allow_attributes`)
- [GCI] golangci-lint: [false positives](https://golangci-lint.run/docs/linters/false-positives/) (`//nolint` forms)
  and [nolintlint settings](https://golangci-lint.run/docs/linters/configuration/) (read 2026-11-16)
- [ZIZ] zizmor: [ignoring results](https://docs.zizmor.sh/usage/#ignoring-results) (`# zizmor: ignore[rulename]`,
  several rules comma-separated, "a trailing explanation"; read 2026-11-18)

Practitioner evidence:

- [PDT] pydevtools, [How to suppress a Ruff warning on one line](https://pydevtools.com/handbook/how-to/how-to-suppress-a-ruff-warning-on-one-line/)
  (updated 2026-09-15): a bare `# noqa` "suppresses every rule on the line, including rules that start firing there
  later"; name the code so a dead one is reported.
- [THAI] thai-lint, [lazy ignores linter](https://thai-lint.readthedocs.io/en/latest/lazy-ignores-linter/):
  "Justifications explain WHY, not WHAT"; an inline reason of at least 10 characters.

Compared and not adopted (standard §1.6): thai-lint itself, which declares suppressions in file headers, adds a
dependency and does not cover Rust; Pyrefly's own `ignore-without-code` (from 1.6.0), which refuses only the bare form
[PYR]. Null results: no tool requires a reason on ruff, mypy, Pyrefly, ESLint or Oxlint comments (Biome does), and none
lists suppressions for review, so the check script below does both. No ruff rule was found for `# pyrefly:` comments
(`PGH003` covers `# type: ignore`).

## Rules

A suppression in code is allowed only when all four hold:

1. **It names exactly one rule.** No blanket, file-level or range form. A line may carry several suppressions
   (mypy and ruff, or mypy and Pyrefly): each is a part with its own rule and its own reason, and `# type: ignore[code]`
   starts the line's comment, with no `#` before it, because mypy reads it only at the start of a comment.
2. **It gives the reason on the same line**: why the rule does not apply here, not what the rule says, in at least 10
   characters [THAI].
3. **It fails when it goes stale**, so a suppression cannot outlive its cause. zizmor has no such check (table):
   there, the line in `.suppressions` is the reminder to remove an ignore with its cause.
4. **It is listed in `.suppressions`**, one committed file per repository: each suppression as `path: comment`,
   sorted, duplicates kept, no line numbers. CI regenerates the listing and fails on any difference, so a new,
   changed, swapped or duplicated suppression always changes `.suppressions` in the same pull request, where a
   maintainer approves it. The PR description lists every line it adds (standard §6.10). Where the repository has a
   CODEOWNERS file, it names the maintainers for `.suppressions`.

Config ignores (`per-file-ignores`, Biome `overrides`, ESLint `files` blocks, `[workspace.lints]`) remain only for
whole categories of files, each with a reason (for example: tests assert, so `S101` is off in `tests/`), and for the
"pre-standard code" lists of a repository adopting the standard, which only shrink.

| Tool | Allowed form | Stale check (verified) | Refused |
|---|---|---|---|
| ruff | `# noqa: CODE  # reason` | `RUF100` [RUFF] | bare `# noqa` (also `PGH004`), several codes, `# ruff: noqa` (any form), `# ruff: disable` |
| mypy | `# type: ignore[code]  # reason` | `unused-ignore` (`--strict`) [MYPY] | no code (also `ignore-without-code`), several codes, `# mypy:`, `# pyright:` |
| Pyrefly | `# pyrefly: ignore[code]  # reason`, at the end of the line or alone on the line before | `unused-ignore = "error"` in `[tool.pyrefly.errors]`; its default severity is `ignore` [PYR] | bare `# pyrefly: ignore` (also `ignore-without-code`, from 1.6.0), several codes, the code `unused-ignore` (it turns the stale check off for that comment), `# pyrefly: ignore-errors` (any form), `baseline` |
| Biome | `// biome-ignore lint/<group>/<rule>: reason` | "Suppression comment has no effect" [BIO] | `biome-ignore lint:` with no rule, `biome-ignore-all`, `-start`/`-end`, `biome-ignore format` |
| ESLint | `// eslint-disable-next-line <rule> -- reason` | `reportUnusedDisableDirectives: "error"` [ESL] | `/* eslint-disable */`, `-line`, several rules, no reason |
| Oxlint | `// oxlint-disable-next-line <rule> -- reason` | `--report-unused-disable-directives` [OXC] | as ESLint |
| TypeScript | `// @ts-expect-error -- reason` | "Unused '@ts-expect-error' directive" [TS] | `@ts-ignore`, `@ts-nocheck` |
| Rust | `#[expect(one_lint, reason = "...")]` | `unfulfilled_lint_expectations` [REF] | `#[allow]`, inner `#![allow]`/`#![expect]`, `cfg_attr(..., allow(...))`, several lints |
| golangci-lint | `//nolint:<linter> // reason` at the end of a code line | nolintlint `allow-unused: false` [GCI] | bare `//nolint`, `//nolint:all`, several linters, `// nolint` with a space, the form at the start of a line (it covers the next block, or the file before `package` [GCI]), `//lint:ignore`, `//lint:file-ignore`, `#nosec` |
| zizmor | `# zizmor: ignore[<rule>]  # reason` on a YAML comment in the finding's span | none: zizmor reports no unused ignore [ZIZ] | several rules (`ignore[a,b]`), no reason, a location ignore in `zizmor.yml` |

Formatter ignores (`prettier-ignore`, `biome-ignore format`) name no rule, so they are refused; reformat the code
instead. ruff, mypy and Pyrefly accept the trailing `# reason` but do not require it; Biome requires a reason ("Reason is
missing and can't be empty"); Clippy's `allow_attributes` does not check inner attributes [REF]; nolintlint's
`require-explanation` accepts any text after `//` [GCI]. The script covers each gap, and skips Go files that carry the
generated-code header (`// Code generated ... DO NOT EDIT.`), which are regenerated, never suppressed. zizmor accepts any
text after the rule; the script requires `  # reason`. It reads every tracked `*.yml` and `*.yaml` file, so workflows
and composite actions are covered wherever they are, and it does not read `zizmor.yml`.

Pyrefly reads `# type: ignore` comments by default, and its `legacy` preset (what `pyrefly init` writes for a mypy
project) sets `type-ignore-unknown-tag-behavior = "suppress"`: a mypy-coded ignore then hides every Pyrefly finding
on its line [PYR]. A repository that runs Pyrefly therefore sets `enabled-ignores = ["pyrefly"]`, so Pyrefly reads only
its own comments ([decision](decisions/2026-12-11-pyrefly-as-a-second-type-checker.md)). A Pyrefly `baseline` is
refused like a bare ignore: "one entry suppresses every error that matches it, so a new occurrence of an
already-baselined error is not reported" [PYR]. It is config, like `per-file-ignores`, so the script does not read it.

## Check script

Copy to `scripts/check-suppressions.sh` and run it in CI; commit `.suppressions`, empty if there are none. It needs
`git`, POSIX `sh` and `perl`; perl reads each Rust file whole because rustfmt splits long attributes over lines. In a
Python file it splits a line's comment at each marker (`# noqa`, `# type: ignore`, `# pyrefly:` and the refused ones):
each part must be one complete allowed form with its own reason, which ends at the next marker, `# type: ignore` must
start the line's comment (no `#` before it), and each part is listed as its own line.

```sh
#!/bin/sh
# Every lint suppression names one rule and gives a reason of 10 or more characters, and
# .suppressions lists each one (path: comment, sorted, duplicates kept). A new or changed
# suppression therefore changes .suppressions in the same pull request.
set -eu
export LC_ALL=C
found=$(mktemp)
trap 'rm -f "$found"' EXIT

git ls-files -z -- '*.py' '*.pyi' '*.ts' '*.tsx' '*.js' '*.jsx' '*.mjs' '*.cjs' '*.mts' '*.cts' \
  '*.astro' '*.vue' '*.svelte' '*.rs' '*.go' '*.yml' '*.yaml' | xargs -0 -r perl -e '
my $bad = 0;
my $why = qr/\S.{9,}/;    # the reason: 10 or more characters
sub refuse { my ($p, $n, $c) = @_; warn "$p:$n: refused: $c\n"; $bad = 1 }
for my $p (@ARGV) {
  open my $fh, "<", $p or die "$p: $!\n";
  my $text = do { local $/; <$fh> };
  if ($p =~ /\.go$/) {
    # Generated files carry the Go header and are regenerated, never suppressed by hand.
    next if $text =~ m{^// Code generated .* DO NOT EDIT\.$}m;
    my $n = 0;
    for my $line (split /\n/, $text) {
      $n++;
      next unless $line =~ m{((?://\s*(?:nolint\b|lint:(?:file-)?ignore\b)|#nosec\b).*)$};
      my $c = $1;
      # Only at the end of a code line: at the start of a line it covers a block or the file.
      if ($line =~ m{^\s*(?!//)\S.*?\s(//nolint:(?!all\b)[a-z0-9]+ // $why)$}) {
        print "$p: $1\n";
      } else { refuse($p, $n, $c) }
    }
    next;
  }
  if ($p =~ /\.rs$/) {
    # Attributes may span lines (rustfmt splits long ones), so read the whole file.
    while ($text =~ /#(!?)\[((?:[^\]"]|"(?:[^"\\]|\\.)*")*)\]/g) {
      my ($inner, $body, $at) = ($1, $2, $-[0]);
      next unless $body =~ /\b(?:allow|expect)\s*\(/;
      my $n = 1 + (substr($text, 0, $at) =~ tr/\n//);
      (my $flat = $body) =~ s/\s+/ /g;
      if (!$inner && $flat =~ /^ ?expect\( ?([a-z_]+(?:::[a-z_]+)?) ?, ?reason ?= ?"((?:[^"\\]|\\.){10,})" ?,? ?\) ?$/) {
        print "$p: #[expect($1, reason = \"$2\")]\n";
      } else { refuse($p, $n, "#$inner\[$flat\]") }
    }
    next;
  }
  my $n = 0;
  for my $line (split /\n/, $text) {
    $n++;
    if ($p =~ /\.ya?ml$/) {
      next unless $line =~ /(#\s*zizmor\s*:.*)$/;
      my $c = $1;
      if ($c =~ /^#\s*zizmor:\s*ignore\[[a-z0-9-]+\]\s+#\s+$why$/) {
        print "$p: $c\n";
      } else { refuse($p, $n, $c) }
    } elsif ($p =~ /\.pyi?$/) {
      # A line may carry several suppressions. Split at each marker: each part is one complete form with its
      # own reason, which stops at the next marker, and each part is listed on its own line.
      my $marker = qr/#\s*(?:noqa|ruff\s*:|type\s*:\s*ignore|mypy\s*:|pyright\s*:|pyrefly\s*:)/;
      next unless $line =~ /($marker.*)$/;
      my ($tail, $offset) = ($1, $-[1]);
      my @good;
      for my $raw (split /(?=$marker)/, $tail) {
        (my $c = $raw) =~ s/\s+$//;
        # mypy reads `type: ignore` only at the start of the comment: no `#` may come before it on the line.
        my $starts_comment = substr($line, 0, $offset) !~ /#/;
        $offset += length $raw;
        if ($c =~ /^#\s*noqa:\s*[A-Z]+[0-9]+\s+#\s+$why$/
            || ($starts_comment && $c =~ /^#\s*type:\s*ignore\[[a-z-]+\]\s+#\s+$why$/)
            || $c =~ /^#\s*pyrefly:\s*ignore\[(?!unused-ignore\])[a-z0-9-]+\]\s+#\s+$why$/) {
          push @good, $c;
        } else { refuse($p, $n, $c) }
      }
      print "$p: $_\n" for @good;
    } else {
      next unless $line =~ /((?:\/\/|\/\*|<!--)\s*(?:biome-ignore|(?:eslint|oxlint)-(?:disable|enable)|prettier-ignore|\@ts-(?:ignore|nocheck|expect-error)).*)$/;
      (my $c = $1) =~ s/\s*(?:\*\/\}?|-->)\s*$//;
      if ($c =~ /^(?:\/\/|\/\*|<!--)\s*(?:biome-ignore lint\/[A-Za-z0-9]+\/[A-Za-z0-9]+: $why|(?:eslint|oxlint)-disable-next-line [\w\@\/.-]+ -- $why|\@ts-expect-error -- $why)$/) {
        print "$p: $c\n";
      } else { refuse($p, $n, $c) }
    }
  }
}
exit $bad;
' > "$found"

if ! sort "$found" | diff -u .suppressions -; then
  echo "check-suppressions: .suppressions does not match the code (diff above)" >&2
  exit 1
fi
```

Verified 2026-10-21 on the Python, TypeScript (Biome and Oxlint; ESLint) and Rust sample projects of the language
pages; the Go branch on 2026-11-16 on go.md's sample (a listed `//nolint:errcheck` passes and golangci-lint accepts
it; each refused form in the table is reported; a generated file with a bare `//nolint` is skipped; the Python, Rust
and TypeScript forms behave as before). Passes: no suppressions with an empty listing; one specific suppression with a reason once listed, including a
JSX comment and a Rust `#[expect]` that rustfmt split over four lines. Fails: the same suppression unlisted; a second
identical one in the same file; a changed reason; and every refused form in the table, each reported with its file
and line. Each tool's stale check above was shown to fail on a stale suppression. The zizmor branch on 2026-11-18
with zizmor 1.32.0: a listed `# zizmor: ignore[template-injection]  # reason` passes and zizmor honours it; the
same line unlisted, without a reason, with two rules or with a reason under 10 characters fails.
The Pyrefly branch on 2026-12-11, with Pyrefly 1.5.0, mypy 2.4.1 and ruff 0.17.6 on a throwaway project with
`preset = "legacy"`: `# pyrefly: ignore[code]  # reason` is honoured at the end of a line, alone on the line before,
and after other comment text; at its default severity a stale one is not reported, with `unused-ignore = "error"` it is
and `pyrefly check` exits 1; `# pyrefly: ignore[code, unused-ignore]` silences that report; under `legacy` alone
`# type: ignore[attr-defined]` hid a `bad-return` finding, and with `enabled-ignores = ["pyrefly"]` it did not. ruff
reads `# noqa: CODE` after a `type: ignore` comment, and mypy reads `# type: ignore[code]` only at the start of a
comment (after a `noqa` it suppressed nothing). `tests/test_check_suppressions.py` fails on the previous script for
every Pyrefly and every several-suppression case and passes on this one, and each of six deliberate breaks of the script
(the `unused-ignore` code accepted, `type: ignore` in any position, a 3-character reason, one listing line for two
parts, no split at markers, a refused part let through) is caught by its own test.

## Settled practice and where practitioners disagree

Settled: name the rule instead of a bare suppression, and let the tool report a dead one [PDT], [RUFF];
`@ts-expect-error` over `@ts-ignore` where a fix is expected [TS]; `#[expect]` over `#[allow]` [REF].

Disputed, and what we chose:

- **Inline suppressions at all.** This standard first refused them outright; practitioners name the code and justify
  it [PDT], [THAI]. A total ban pushes exceptions into whole-file config, which hides more than one justified line. We
  allow one rule per line, with a reason and maintainer approval.
- **Approval by count or by listing.** A count misses a swap (one removed, one added). We list each suppression.
- **Where the reason goes.** thai-lint prefers a file-header declaration [THAI]; we keep it on the line, where the
  tool's own syntax puts it.
