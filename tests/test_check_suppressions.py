"""`scripts/check-suppressions.sh` enforces docs/suppressions.md, and nothing else does.

The policy says a suppression names one rule, gives its reason on the same line, and is listed in `.suppressions`.
A script that accepts a form it should refuse lets a suppression into the code without a maintainer seeing it, so each
rule has a case here: the forms that pass when listed, the forms that are refused, and the listing that must match.
A line may carry several suppressions; each is a part with its own form and its own reason, and each is listed.

Each case runs the script in a throwaway git repository in a temporary folder, never in this repository.
The comments the cases write are built from parts: the script reads every tracked .py file line by line, without
parsing Python, so a marker written whole in this file would be a suppression of this file.
Standard library only, like the gate test. Run: python3 -B -m unittest discover -s tests
"""

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "check-suppressions.sh"
DOCS = ROOT / "docs" / "suppressions.md"

H = "#"
NOQA = f"{H} noqa: S603"
NOQA_OTHER = f"{H} noqa: ASYNC110"
TYPE_IGNORE = f"{H} type: ignore[attr-defined]"
PYREFLY = f"{H} pyrefly: ignore[bad-return]"
REASON = "a reason of ten or more characters"
OTHER = "a second reason of enough length"


def part(marker: str, reason: str | None = REASON) -> str:
    """One suppression as the policy writes it: the marker, two spaces, a hash and the reason."""
    return marker if reason is None else f"{marker}  {H} {reason}"


def line(*parts: str) -> str:
    return "x = f()  " + "  ".join(parts) + "\n"


def _run(files: dict[str, str], listed: list[str]) -> subprocess.CompletedProcess[str]:
    """Run the script in a new git repository holding `files`, with `.suppressions` listing `listed`."""
    # The throwaway-repository guard: git runs only in a folder made here, outside this repository, and never
    # through a GIT_DIR or GIT_WORK_TREE inherited from the caller.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    with tempfile.TemporaryDirectory(prefix="check-suppressions-") as name:
        repo = Path(name).resolve()
        assert ROOT not in (repo, *repo.parents) and repo not in ROOT.parents, f"{repo} is not a throwaway folder"
        files = {**files, ".suppressions": "".join(f"{entry}\n" for entry in sorted(listed))}
        for path, text in files.items():
            (repo / path).parent.mkdir(parents=True, exist_ok=True)
            (repo / path).write_text(text)
        for command in (["init", "-q"], ["add", "-A"]):
            subprocess.run(["git", "-C", str(repo), *command], env=env, check=True, capture_output=True, timeout=30)
        return subprocess.run(
            ["sh", str(SCRIPT)], cwd=repo, env=env, check=False, capture_output=True, text=True, timeout=30
        )


class Suppressions(unittest.TestCase):
    def assertPasses(self, code: str, listed: list[str], path: str = "a.py") -> None:
        result = _run({path: code}, listed)
        self.assertEqual(result.returncode, 0, f"refused or unlisted:\n{result.stderr}{result.stdout}")

    def assertRefused(self, code: str, path: str = "a.py") -> None:
        """Refused whatever `.suppressions` says: the script names the form and exits non-zero."""
        for listed in ([], [f"{path}: {comment}" for comment in re.findall(rf"{H}.*", code)]):
            with self.subTest(code=code, listed=listed):
                result = _run({path: code}, listed)
                self.assertNotEqual(result.returncode, 0, f"accepted: {code!r}")
                self.assertIn("refused", result.stderr)

    # What passes, once listed.

    def test_no_suppression_and_an_empty_listing_pass(self) -> None:
        self.assertPasses("x = 1\n", [])

    def test_a_noqa_with_a_code_and_a_reason_passes_when_listed(self) -> None:  # also passed before Pyrefly
        self.assertPasses(line(part(NOQA)), [f"a.py: {part(NOQA)}"])

    def test_a_type_ignore_with_a_code_and_a_reason_passes_when_listed(self) -> None:  # also passed before Pyrefly
        self.assertPasses(line(part(TYPE_IGNORE)), [f"a.py: {part(TYPE_IGNORE)}"])

    def test_a_pyrefly_ignore_at_the_end_of_the_line_passes_when_listed(self) -> None:
        self.assertPasses(line(part(PYREFLY)), [f"a.py: {part(PYREFLY)}"])

    def test_a_pyrefly_ignore_alone_on_the_line_before_passes_when_listed(self) -> None:
        self.assertPasses(f"{part(PYREFLY)}\nx = f()\n", [f"a.py: {part(PYREFLY)}"])

    def test_a_line_with_two_suppressions_lists_each_part(self) -> None:
        for first, second in ((TYPE_IGNORE, NOQA_OTHER), (TYPE_IGNORE, PYREFLY), (NOQA, PYREFLY), (PYREFLY, NOQA)):
            with self.subTest(first=first, second=second):
                code = line(part(first), part(second, OTHER))
                listed = [f"a.py: {part(first)}", f"a.py: {part(second, OTHER)}"]
                self.assertPasses(code, listed)
                # One line in the listing would hide the second suppression from the maintainer.
                self.assertNotEqual(_run({"a.py": code}, listed[:1]).returncode, 0)

    # What the listing must match.

    def test_an_unlisted_pyrefly_ignore_fails_and_the_diff_names_it(self) -> None:
        result = _run({"a.py": line(part(PYREFLY))}, [])
        self.assertEqual(result.returncode, 1)
        self.assertIn(f"+a.py: {part(PYREFLY)}", result.stdout)

    def test_a_second_identical_suppression_in_a_file_must_be_listed_too(self) -> None:
        listed = [f"a.py: {part(PYREFLY)}"]
        self.assertNotEqual(_run({"a.py": line(part(PYREFLY)) * 2}, listed).returncode, 0)
        self.assertEqual(_run({"a.py": line(part(PYREFLY)) * 2}, listed * 2).returncode, 0)

    def test_a_changed_reason_fails(self) -> None:
        self.assertNotEqual(_run({"a.py": line(part(PYREFLY, OTHER))}, [f"a.py: {part(PYREFLY)}"]).returncode, 0)

    # What is refused, listed or not.

    def test_a_bare_pyrefly_ignore_is_refused(self) -> None:
        self.assertRefused(line(part(f"{H} pyrefly: ignore")))
        self.assertRefused(line(part(f"{H} pyrefly: ignore", None)))

    def test_several_pyrefly_codes_are_refused(self) -> None:
        self.assertRefused(line(part(f"{H} pyrefly: ignore[bad-return, bad-assignment]")))

    def test_the_unused_ignore_code_is_refused_because_it_turns_the_stale_check_off(self) -> None:
        self.assertRefused(line(part(f"{H} pyrefly: ignore[unused-ignore]")))
        self.assertRefused(line(part(f"{H} pyrefly: ignore[bad-return, unused-ignore]")))

    def test_a_pyrefly_file_level_ignore_is_refused(self) -> None:
        self.assertRefused(f"{part(f'{H} pyrefly: ignore-errors')}\nx = 1\n")
        self.assertRefused(f"{part(f'{H} pyrefly: ignore-errors[bad-return]')}\nx = 1\n")

    def test_a_pyrefly_ignore_without_a_reason_or_with_a_short_one_is_refused(self) -> None:
        self.assertRefused(line(part(PYREFLY, None)))
        self.assertRefused(line(part(PYREFLY, "as above")))

    def test_a_pyi_file_is_read_like_a_py_file(self) -> None:
        self.assertRefused(f"x: int  {PYREFLY.replace('[bad-return]', '')}\n", path="a.pyi")

    # What each part of a line with several suppressions must satisfy.

    def test_a_part_without_its_own_reason_is_refused(self) -> None:
        # The first part has none: the second part's reason does not stand for it.
        self.assertRefused(line(part(TYPE_IGNORE, None), part(NOQA_OTHER)))
        self.assertRefused(line(part(NOQA, None), part(PYREFLY)))

    def test_a_part_with_a_short_reason_is_refused(self) -> None:
        self.assertRefused(line(part(TYPE_IGNORE), part(NOQA_OTHER, "as above")))
        self.assertRefused(line(part(TYPE_IGNORE, "as above"), part(NOQA_OTHER)))

    def test_a_marker_hidden_inside_a_reason_is_a_part_of_its_own(self) -> None:
        self.assertRefused(line(part(NOQA, f"{REASON} {PYREFLY}")))

    def test_a_refused_part_after_a_good_one_refuses_the_line(self) -> None:
        self.assertRefused(line(part(NOQA), part(f"{H} noqa", OTHER)))

    def test_a_type_ignore_after_another_suppression_is_refused_because_mypy_does_not_read_it_there(self) -> None:
        self.assertRefused(line(part(NOQA), part(TYPE_IGNORE, OTHER)))
        self.assertRefused(line(part(PYREFLY), part(TYPE_IGNORE, OTHER)))

    def test_a_type_ignore_after_a_remark_is_refused_because_mypy_does_not_read_it_there(self) -> None:
        # The comment starts with the remark, so mypy never reads the type: ignore and would never report it dead.
        self.assertRefused(line(f"{H} see the note above", part(TYPE_IGNORE, OTHER)))
        self.assertRefused(f"{H} see the note above  {part(TYPE_IGNORE, OTHER)}\nx = f()\n")

    def test_a_type_ignore_that_starts_the_comment_passes_when_listed(self) -> None:
        self.assertPasses(f"{part(TYPE_IGNORE)}\nx = f()\n", [f"a.py: {part(TYPE_IGNORE)}"])


class ScriptCopy(unittest.TestCase):
    def test_the_script_is_the_copy_in_the_policy_page(self) -> None:
        """docs/suppressions.md says "Copy to scripts/check-suppressions.sh"; a repository that copies the page's block
        must get the script this repository runs."""
        block = re.search(r"^```sh\n(.*?)^```$", DOCS.read_text(), re.DOTALL | re.MULTILINE)
        assert block is not None, "docs/suppressions.md no longer has its sh block"
        self.assertEqual(block[1], SCRIPT.read_text())


if __name__ == "__main__":
    unittest.main()
