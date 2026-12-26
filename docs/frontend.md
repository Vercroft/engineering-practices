# TypeScript and JavaScript standard

The rules for TypeScript and JavaScript, and for the pages they run in ([In the browser](#in-the-browser)), in every
repository that adopts them, adopted by standard §3.2. Short rules, each with its source; where a tool does not enforce a
rule, it says so (standard §4.3). Researched 2026-10-21; "In the browser" 2026-12-24 and
2026-12-26, with its own sources.

## Sources (read 2026-10-21)

Primary:

- [BIO] Biome: [suppressions](https://biomejs.dev/analyzer/suppressions/),
  [language support](https://biomejs.dev/internals/language-support/), [domains](https://biomejs.dev/linter/domains/),
  [Biome v2](https://biomejs.dev/blog/biome-v2/) and [type inference with Vercel](https://biomejs.dev/blog/vercel-partners-biome-type-inference)
- [OXC] Oxlint: [type-aware linting stable](https://oxc.rs/blog/2026-07-22-type-aware-linting-stable) (2026-07-22),
  [CLI](https://oxc.rs/docs/guide/usage/linter/cli.html)
- [ESL] ESLint: [configure rules](https://eslint.org/docs/latest/use/configure/rules) (disable directives)
- [EOPT] TypeScript: [`exactOptionalPropertyTypes`](https://www.typescriptlang.org/tsconfig/exactOptionalPropertyTypes.html);
  library issues: [radix-ui/primitives #3535](https://github.com/radix-ui/primitives/issues/3535) (closed 2026-10-06
  by PR #4173), [strapi/design-system #2045](https://github.com/strapi/design-system/issues/2045),
  [vuejs/router #2820](https://github.com/vuejs/router/issues/2820)
- [TSE] typescript-eslint: [typed linting](https://typescript-eslint.io/getting-started/typed-linting/); its peer
  range, read with `npm view typescript-eslint@8.71.2 peerDependencies`: `typescript: '>=4.8.4 <6.1.0'`
- [TS7] [Announcing TypeScript 7.0](https://devblogs.microsoft.com/typescript/?p=5246) (2026-07-08)
- [NEXT] [Next.js: upgrading to version 16](https://nextjs.org/docs/app/guides/upgrading/version-16)
- [EXPO] [Expo: using ESLint](https://docs.expo.dev/guides/using-eslint/)
- [PNPM] pnpm settings: [dependency resolution](https://pnpm.io/settings/dependency-resolution),
  [build](https://pnpm.io/settings/build)

Practitioner evidence:

- [PKG] pkgpulse, [Biome vs ESLint vs Oxlint 2026](https://www.pkgpulse.com/guides/biome-vs-eslint-vs-oxlint-2026) (2026-03-17)

Null results: no independent benchmark of the three was found, only vendor and blog figures, which disagree.

## Choice

1. **Default: Biome for lint and format.** Evidence: one tool and one config
   replace ESLint plus Prettier [PKG]; it does not load TypeScript's API, so it is unaffected by TypeScript 7 shipping
   without one [TS7]; it lints and formats TypeScript, JSX, JSON and CSS fully [BIO]; its domains turn on Next.js,
   React and React Native rules from `package.json` [BIO]; Next.js 16 removed `next lint` and points to "Biome or the
   ESLint CLI" [NEXT].
2. **Add Oxlint with `--type-aware` beside Biome where code has its own async logic** (API clients, server code, data
   fetching): it runs 59 of typescript-eslint's 61 type-aware rules on TypeScript 7 [OXC], such as
   `no-floating-promises`. Biome's own type inference is deliberately a subset ("we have no intention to rebuild" tsc)
   [BIO]. Oxlint only lints; Biome still formats. A static content site does not need it.
3. **ESLint with typescript-eslint and Prettier only where a framework's official linting is ESLint**: Expo and React
   Native, whose guide is `npx expo lint` with `eslint-config-expo` [EXPO]. Its typed linting needs TypeScript 6 or
   older (the peer range above); under TypeScript 7 that means the `@typescript/typescript6` alias [TS7].
4. **Astro:** Biome lints the `.ts` and `.tsx` files; its `.astro` support is experimental and opt-in [BIO];
   `astro check` does the type check.

## Rules

1. **TypeScript strict, no emit, in CI.** `tsc --noEmit` (or `tsc -b` with project references, `astro check` for
   Astro). `strict` is on by default from TypeScript 7 [TS7]; state it anyway, with the stricter flags below.
2. **Formatting is checked, never left to editors:** `biome ci` checks formatting with linting (Prettier `--check`
   in the ESLint set).
3. **Lint at error level.** Rules are set to `"error"`, and CI fails on any warning (`biome ci --error-on-warnings`,
   `oxlint --deny-warnings`, `eslint --max-warnings 0`).
4. **Suppressions follow [suppressions.md](suppressions.md):** one rule, a reason on the line, a stale check, and a
   line in `.suppressions`. Allowed: `// biome-ignore lint/<group>/<rule>: reason`,
   `// eslint-disable-next-line <rule> -- reason` (or `oxlint-`), and `// @ts-expect-error -- reason`, never
   `@ts-ignore` or `@ts-nocheck`. Stale ones fail: Biome reports "Suppression comment has no effect", ESLint with
   `reportUnusedDisableDirectives: "error"` [ESL], Oxlint with `--report-unused-disable-directives`, and `tsc` with
   "Unused '@ts-expect-error' directive". Config exceptions (Biome `overrides`, ESLint `files` blocks) are only for
   whole categories of files, each with a reason.
5. **pnpm with the supply-chain settings** (standard §7B): `packageManager` names an exact pnpm version; versions are
   exact (`savePrefix: ""`) with the lockfile committed; CI installs with `--frozen-lockfile`. `pnpm-workspace.yaml`
   carries the block below. pnpm 11 and newer default `minimumReleaseAge` to 1440 minutes (one day) [PNPM], so 10080
   must be set. `onlyBuiltDependencies` was removed in pnpm 11; `allowBuilds` replaced it [PNPM].
6. **`exactOptionalPropertyTypes` is on**, unless a dependency's types make it impossible. `strict` does not include
   it (verified: `strict` alone accepts `{ theme: undefined }` for an optional `theme`; the flag rejects it with
   TS2375), and it "makes TypeScript truly enforce the definition provided as an optional property" [EOPT]. Library
   types can break under it ([EOPT]: Radix's issue, fixed 2026-10-06, and others). If one does, the repository leaves
   the flag off with a comment beside it naming the dependency and its upstream issue, and turns it on once a fixed
   release is at least 7 days old.

## In the browser

For any page with movement, pictures, nested boxes, long lists or data that loads. No tool enforces these; they are
checked in review (standard §4.3).
"Measured by us", "seen by us" and "our own" mark a rule, or the part of one, for which we found no source; the measuring was in one browser, Chrome.

1. **A click may move things; a key shows its result at once.** Test every key path (lists, menus, filters, tabs), not
   only the arrows. With reduced motion nothing that is only decoration moves [MOT]. Never animating a key's action is a
   designer's opinion [KEY], which we follow; one design system gives focus 0 ms [ATL]; we found no standard on it.
2. **A key pressed during a movement ends it.** `document.getAnimations()` returns transitions and scripted movements
   too [ANI], and `finish()` ends each one. It throws on an endless one, so cancel that instead [FIN].
3. **A page that depends on today's date takes the new day by itself:** when its tab is shown again, and by a timer. The
   timer alone is not enough: hidden tabs slow timers [VIS] and a frozen page stops them [LIFE]. Test with a moved clock.
4. **Change a class on the one element that changes.** The fewer elements a change invalidates, the better [STY], and
   `:has()` on a broad anchor is costly [HAS]. An attribute on `<html>`, or a `:has()` rule on every row, restyled a
   whole list (measured by us, 2026-12-24).
5. **Measure decoration before keeping it,** at a realistic amount of data and with a slowed processor [CPU]: the work of
   each click and key, not only the frames of a scroll. Rendering work grows with the page's size [INP].
6. **Blur a still background once, in a picture.** Blur is slow to paint [PNT] and `backdrop-filter` "may harm
   performance" [BDF], so keep it for what has something moving behind it. With blurred pictures, scrolling kept 60
   frames a second on a processor slowed four times (measured by us, 2026-12-24).
7. **Words over a picture: score the contrast at the picture's hardest pixel,** not at one place: the lightest for light
   words, the darkest for dark ones [F83]. It is at least 4.5:1 there, 3:1 for large text [CON].
8. **A row that would travel far fades in at its new place instead,** or its words cross other words (seen by us,
   2026-12-24).
9. **Look at a picture of the page after every visual change,** in both schemes, wide and narrow. Tests can pass on a
   broken page, and a strange number is a fault until the picture shows otherwise (seen by us, 2026-12-24).
10. **Made-up data follows the rules of the real data,** or it shows faults that do not exist and hides those that do
    (seen by us, 2026-12-24).
11. **Remove the metadata of a picture or drawing before committing it.** It can add "tens of kilobytes for every image"
    [ENC], and can say more than you want, such as where a photo was taken.
12. **In React, an error boundary stands above what can fail.** It does not catch its own errors, nor those of event
    handlers or of most asynchronous code [ERR].
13. **`history.pushState()` and `replaceState()` can throw,** for example when called too often [PSH], [RPL]. The page
    still shows its data and the person's choice (our own).
14. **A skip link moves the focus to the main content** [SKP]. An ordinary `#main` link also makes a history entry [PSH].
    Where the app keeps its state in the history, move the focus in code and add no entry (our own).
15. **Design and test every state of the data:** empty, loading, failed and shown [STA]. When the view changes without a
    new page, the title changes with it [TTL].
16. **Nested corners follow the outer one.** R is the outer radius, d the outer box's border plus the gap, and own the
    radius the inner box has when it stands alone. The inner radius is R - d [RAD], [MIN]; when that gets too small,
    half of R, but the half is never rounder than own. From a distance of 2 R the box has its own radius; in between, by
    eye. A pill or a circle keeps its shape. In CSS, with a unit on every part, zero included:
    `border-radius: max(var(--radius) - var(--border) - var(--gap), min(var(--radius) / 2, var(--own)));`
    Measure also the mark behind a chosen row, menus and lists that open, wide and narrow (seen by us, 2026-12-26).
    The sum is geometry; the half, own as its limit and the 2 R are our own choice. Apple lets you give a minimum and
    names no value [MIN]; others use 0 [RAD] or a few pixels [NST]. Reasons and examples:
    [the maths](#nested-corners-the-maths).
17. **A switch, a toggle button and a change of the whole page's colours move for 200 to 300 ms.** That is how long the
    movement lasts. The time from the press to the last frame is longer, and is measured by itself. The new state counts
    at once: the person's choice is saved at the press, not when the movement starts or ends, and the movement never
    delays the action. A press during the movement must not be lost: while `document.startViewTransition()` runs, Chrome
    gives every press to the `<html>` element, also with `pointer-events: none` on `::view-transition` (seen by us,
    2026-12-26), so end the transition at that press [SKT] and pass the press on. After a key, or with reduced motion,
    the change shows at once (rule 1). Nielsen Norman Group gives 200 to 300 ms for large changes of the screen and
    about 100 ms for simple feedback such as a toggle [DUR]; the longer time for a toggle is our own choice.

### Nested corners: the maths

R, d and own are those of rule 16; b is the outer box's border, g the gap from the inside of it, r the inner radius.

- **Why the sum:** the outer curve's centre lies R from the edge, the inner one's d + r. They are the same point [CRN]
  only when r = R - d. With the half the centre moves: R 24 and d 18 give 12, and a centre at 30, not 24.
- **Why own is a limit:** a checkbox of 20 px in a card of 24 would otherwise get 12 and look like a radio button. It
  limits only the half: the sum may be rounder than own, as in the fifth example.
- **Two different gaps:** side and top each have their own radius, with a slash: before it the horizontal one, after it
  the vertical one [RAD]. CSS has no keyword for nested corners yet; one is proposed, and it too would need two radii
  for two gaps [NKW].
- **Pills:** a pill of height h has the radius h / 2 [CAP], and the bar around it h / 2 + b + g.
- **Far away:** the CSS line does not know the 2 R. From there, give the box its own radius directly.

| R | b, gap | own | r |
|---|---|---|---|
| 12 | 0, 4 | 12 | 8 |
| 12 | 1, 4 | 12 | 7 |
| 24 | 0, 10 | 14 | 14 |
| 24 | 0, 18 | 12 | 12 (the half) |
| 24 | 0, 18 | 4 | 6 |
| 24 | 0, side 18 and top 10 | 16 | 12 / 14 |
| 29 | 1, 7 | 21 | 21 (a pill 42 high in a bar 58 high) |

Sources of this section (read 2026-12-24; [CAP], [CRN], [DUR], [ERR], [MIN], [NKW], [NST], [PSH], [RAD], [RPL], [SKP],
[SKT], [STA] and [TTL] 2026-12-26):

- W3C, WCAG 2.2: [MOT] [animation from interactions](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html)
  (level AAA), [CON] [contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), [F83]
  [text on background images](https://www.w3.org/WAI/WCAG22/Techniques/failures/F83), [SKP]
  [skip links](https://www.w3.org/WAI/WCAG22/Techniques/general/G1), [TTL]
  [page titles](https://www.w3.org/WAI/WCAG22/Understanding/page-titled.html)
- W3C, CSS: [RAD] [borders and corners](https://www.w3.org/TR/css-backgrounds-3/), [NKW]
  [a value for nested corners](https://github.com/w3c/csswg-drafts/issues/7707) (a proposal, still open)
- MDN: [ANI] [`getAnimations()`](https://developer.mozilla.org/en-US/docs/Web/API/Document/getAnimations), [FIN]
  [`finish()`](https://developer.mozilla.org/en-US/docs/Web/API/Animation/finish), [VIS]
  [page visibility](https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API), [HAS]
  [`:has()`](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Selectors/:has), [PSH]
  [`pushState()`](https://developer.mozilla.org/en-US/docs/Web/API/History/pushState), [RPL]
  [`replaceState()`](https://developer.mozilla.org/en-US/docs/Web/API/History/replaceState), [SKT]
  [`skipTransition()`](https://developer.mozilla.org/en-US/docs/Web/API/ViewTransition/skipTransition)
- React: [ERR] [error boundaries](https://react.dev/reference/react/Component), [STA]
  [visual states](https://react.dev/learn/reacting-to-input-with-state)
- Chrome: [LIFE] [page lifecycle](https://developer.chrome.com/docs/web-platform/page-lifecycle-api), [CPU]
  [slowing the processor](https://developer.chrome.com/docs/devtools/performance/reference)
- web.dev: [STY] [style calculations](https://web.dev/articles/reduce-the-scope-and-complexity-of-style-calculations),
  [PNT] [paint](https://web.dev/articles/simplify-paint-complexity-and-reduce-paint-areas), [BDF]
  [`backdrop-filter`](https://web.dev/articles/backdrop-filter), [INP] [slow interactions](https://web.dev/articles/optimize-inp),
  [ENC] [encoding](https://web.dev/articles/optimizing-content-efficiency-optimize-encoding-and-transfer)
- Design: [KEY] [You Don't Need Animations](https://emilkowal.ski/ui/you-dont-need-animations) (one designer's opinion),
  [ATL] Atlassian, [applying motion](https://atlassian.design/foundations/motion/applying-motion), [DUR] Nielsen Norman
  Group, [animation duration](https://www.nngroup.com/articles/animation-duration/), [NST]
  [radius nesting](https://hype4.academy/articles/design/your-radius-nesting-guide) (one designer's opinion)
- Apple: [CRN] [`ConcentricRectangle`](https://developer.apple.com/documentation/swiftui/concentricrectangle), [MIN]
  [`concentric(minimum:)`](https://developer.apple.com/documentation/swiftui/edge/corner/style/concentric%28minimum:%29),
  [CAP] [the design system](https://developer.apple.com/videos/play/wwdc2025/356/) (a talk)

## Configuration

`tsconfig.json` (compiler options; add the framework's own):

```json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "noImplicitOverride": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noPropertyAccessFromIndexSignature": true,
    "verbatimModuleSyntax": true,
    "isolatedModules": true,
    "noEmit": true
  }
}
```

`biome.jsonc`:

```jsonc
{
  "$schema": "./node_modules/@biomejs/biome/configuration_schema.json",
  "vcs": { "enabled": true, "clientKind": "git", "useIgnoreFile": true },
  "formatter": { "indentStyle": "space", "lineWidth": 100 },
  "assist": { "actions": { "source": { "organizeImports": "on" } } },
  "linter": {
    "rules": {
      "preset": "recommended",
      "suspicious": { "noExplicitAny": "error", "noConsole": "error" },
      "style": { "noNonNullAssertion": "error" },
      "correctness": { "noUnusedImports": "error", "noUnusedVariables": "error" }
    }
  },
  "overrides": [
    {
      // Each override names its files and says why. Example: the CLI's output is console output.
      "includes": ["src/cli.ts"],
      "linter": { "rules": { "suspicious": { "noConsole": "off" } } }
    }
  ]
}
```

`.oxlintrc.json` (only with rule 2 of the choice):

```json
{
  "$schema": "./node_modules/oxlint/configuration_schema.json",
  "categories": { "correctness": "error" },
  "rules": {
    "typescript/no-floating-promises": "error",
    "typescript/no-misused-promises": "error",
    "typescript/await-thenable": "error",
    "typescript/no-unnecessary-type-assertion": "error"
  }
}
```

`eslint.config.js` (only with rule 3 of the choice; Expo adds `eslint-config-expo/flat`):

```js
import js from "@eslint/js";
import { defineConfig } from "eslint/config";
import tseslint from "typescript-eslint";

export default defineConfig([
  { ignores: ["dist/", "eslint.config.js"] },
  {
    // A disable comment names one rule and a reason; one that no longer applies fails.
    linterOptions: { reportUnusedDisableDirectives: "error" },
  },
  js.configs.recommended,
  tseslint.configs.strictTypeChecked,
  {
    languageOptions: {
      parserOptions: {
        projectService: true,
        tsconfigRootDir: import.meta.dirname,
      },
    },
  },
]);
```

`pnpm-workspace.yaml`:

```yaml
# Supply-chain settings, stated even where pnpm's default already matches.
minimumReleaseAge: 10080        # 7 days, in minutes
minimumReleaseAgeStrict: true   # fail rather than pick a too-new version
trustPolicy: no-downgrade       # fail if a release lost the provenance its predecessors had
blockExoticSubdeps: true        # only direct dependencies may come from git or tarball URLs
strictDepBuilds: true           # an unreviewed install script fails the install
savePrefix: ""                  # pnpm add writes exact versions
allowBuilds:
  # Each entry: true (runs) or false (skipped), with the reason.
  {}
```

## CI

```sh
pnpm install --frozen-lockfile
pnpm exec tsc --noEmit
pnpm exec biome ci --error-on-warnings .
pnpm exec oxlint --type-aware --deny-warnings --report-unused-disable-directives  # with Oxlint
sh scripts/check-suppressions.sh  # the script on suppressions.md
```

The ESLint set replaces the Biome line with `pnpm exec prettier --check .` and `pnpm exec eslint --max-warnings 0 .`.

Verified 2026-10-21 on sample projects with pnpm 12.9.1 and Node 24.16.0 (Biome 2.5.15 and TypeScript 7.0.2; Oxlint
1.88.0 with oxlint-tsgolint 7.0.2004; ESLint 10.12.0, typescript-eslint 8.71.2, Prettier 3.9.10, TypeScript 6.0.3;
each the newest release at least 7 days old). Clean code passes. Each set fails on: a `biome-ignore`, `eslint-disable`
or `@ts-expect-error` comment, a lint error, a type error, `as any`, a floating promise (Oxlint, ESLint) and a
formatting difference. The suppression rules were re-verified with the check script: one specific suppression with a
reason passes once listed (Biome, ESLint, Oxlint and `@ts-expect-error` were each shown to accept their form), and
stale, blanket, file-level, reasonless, unlisted and duplicated ones fail. The configuration blocks above pass
`biome ci` and `prettier --check` as written.

## Adopting in an existing repository

1. **Lint findings:** existing ones go into Biome `overrides` or ESLint `files` blocks, each naming its files and
   rules with the reason "pre-standard code"; the list only shrinks, and new files get no entry.
2. **tsconfig flags:** turn the stricter flags on one at a time, each in its own PR with all its errors fixed. A type
   error is never suppressed to adopt a flag. Each PR that turns a flag on says which one.

## Settled practice and where practitioners disagree

Settled: `strict` TypeScript checked by `tsc` in CI (TypeScript 7 makes it the default [TS7]); a formatter checked in
CI; lockfile installs.

Disputed, and what we chose:

- **Default tool.** [PKG] calls ESLint the default "for mature apps with plugin-heavy rules" and Biome the choice for
  new projects; Next.js offers both [NEXT]. We default to Biome: plugin needs are mostly framework rules Biome's domains cover, and it is unaffected by TypeScript 7's missing API.
- **Type-aware rules.** [PKG] (March 2026) rates Oxlint's typed coverage narrower; Oxc's July 2026 release reports 59
  of 61 typescript-eslint rules [OXC]. We take the newer primary source and add Oxlint where async code needs it.
- **Speed figures** (10x to 100x) come from vendors and blogs and disagree; they did not decide anything here.
