# test_no_owner_values.py for cookiecutter-cookiecutter
#
# SPDX-FileCopyrightText: Copyright (c) 2026, Jared W. Cook
# SPDX-License-Identifier: AGPL-3.0-or-later
"""A generated project names the person who made it, never the owner of this template.

The owner's values are not written here: a list of them would publish them again. They are read from
docs/cookiecutter_input.json, the recorded answers this repository itself was made with.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from cookiecutter.environment import StrictEnvironment
from cookiecutter.main import cookiecutter

from starter_fixture import NO_SETUP

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ("docs/cookiecutter_input.json", "docs/jekyll/docs/cookiecutter_input.json")
PERSONAL = (
    "author",
    "email",
    "github_username",
    "linkedin_usercode",
    "buymeacoffee_username",
    "ga_tracking",
)
CUSTOMER = {
    "author": "Robin Example",
    "email": "robin@customer.example",
    "github_username": "robin-example",
    "github_org": "customer-org",
}
# Where a project finds this template when it was made from a copy on a disk.
ADDRESS = "https://github.com/cookscodeinc/cookiecutter-cookiecutter.git"
CONTACTS = (".github/SECURITY.md", ".github/CONTRIBUTING.md")
# Everything a project is made from.
HANDED_ON = (
    "cookiecutter.json",
    "hooks",
    ".cookiecutter_includes",
    "{{ cookiecutter.project_slug }}",
    "tests",
)
# The licence keeps the author's copyright notice in copied source files.
NOTICE = "spdx-filecopyrighttext: copyright (c) "
# The approved licence text gives its licensor's contact address, and only that is allowed there.
LICENSOR = "source-code-commercial-1.0.j2"


def owner_values() -> tuple[str, set[str]]:
    """The owner's name, and every value that must not reach anybody else's project."""
    answers = json.loads((ROOT / RECORDS[0]).read_text())
    values = {str(answers[key]).casefold() for key in PERSONAL}
    if "+" in answers["email"]:  # a personal mailbox; a role address such as contact@ names nobody
        values.add(answers["email"].casefold().split("+")[0])
    assert all(len(value) > 5 for value in values), "a recorded answer is missing"
    return answers["author"].casefold(), values


def leaks(*roots: Path) -> list[str]:
    """Name every line, and every file name, that holds one of the owner's values."""
    author, values = owner_values()
    contact = json.loads((ROOT / RECORDS[0]).read_text())["email"].casefold()
    found = []
    for root in roots:
        for path in [root, *sorted(root.rglob("*"))]:
            name = str(path.relative_to(root.parent))
            if ".git" in path.parts or "__pycache__" in path.parts:
                continue
            if ".egg-info" in name:
                continue  # Written beside the hooks when this repository is installed.
            if any(value in name.casefold() for value in values):
                found.append(name)
            if not path.is_file():
                continue
            # Where this repository itself lies on the disk is the tester's own business.
            text = path.read_text(encoding="utf-8", errors="replace")
            text = text.replace(str(ROOT), "").casefold()
            for number, line in enumerate(text.splitlines(), 1):
                kept = line.replace(author, "") if NOTICE in line else line
                if path.name == LICENSOR:
                    kept = kept.replace(f"<{contact}>", "")
                if any(value in kept for value in values):
                    found.append(f"{name}:{number}")
    return found


def bake(template: Path, output: Path, answers: dict[str, object]) -> Path:
    """Make a project without external setup; questions left out get the template's defaults."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("CI", "true")
        return Path(
            cookiecutter(
                str(template),
                no_input=True,
                default_config=True,
                output_dir=str(output),
                extra_context={**NO_SETUP, **answers},
            )
        )


def test_project_names_its_own_maker(tmp_path: Path) -> None:
    """The contacts are the maker's own, also in a project made from the maker's template."""
    template = bake(ROOT, tmp_path / "template", {**CUSTOMER})
    project = bake(template, tmp_path / "project", {"template_type": "python"})
    for made, names in ((template, CONTACTS), (project, ("cla/v2/privacy.md",))):
        for name in names:
            assert f"mailto:{CUSTOMER['email']}" in (made / name).read_text(), name
        assert leaks(made) == []


def test_default_answers_are_neutral(tmp_path: Path) -> None:
    """Who presses Enter at every question gets example values."""
    template = bake(ROOT, tmp_path / "template", {})
    assert leaks(template) == []
    assert leaks(bake(template, tmp_path / "project", {})) == []


def test_nothing_handed_on_names_the_owner() -> None:
    """Also what one bake does not reach: all includes, hooks, defaults and tests of the template."""
    assert leaks(*(ROOT / name for name in HANDED_ON)) == []


def folders_in(record: Path) -> str:
    """What to do about folders of a computer in a record; empty when there are none."""
    answers = json.loads(record.read_text())
    keys = [key for key, value in answers.items() if str(value).startswith("/")]
    if not keys:
        return ""
    return (
        f"{record} holds folders of the computer this was made on: {', '.join(keys)}. "
        "Take _output_dir and _repo_dir out: nothing reads them, and they would be "
        "published with the repository. In _template write the template's address, "
        "because make project-upgrade reads it. An update from an older template "
        "writes the two folders again."
    )


def test_records_hold_no_folder_of_a_machine() -> None:
    """The recorded answers do not say where on somebody's computer the repository was made."""
    for name in RECORDS:
        if (ROOT / name).exists():
            found = folders_in(ROOT / name)
            assert not found, found


def test_a_project_records_no_folder(tmp_path: Path) -> None:
    """The record says where the template lives, not where on a computer the project was made."""
    project = bake(ROOT, tmp_path, {**CUSTOMER})
    found = folders_in(project / RECORDS[0])
    assert not found, found
    text = (project / RECORDS[0]).read_text()
    answers = json.loads(text)
    assert str(tmp_path) not in text and str(ROOT) not in text
    assert not {"_output_dir", "_repo_dir"} & set(answers)
    assert answers["_template"] == ADDRESS
    assert answers["author"] == CUSTOMER["author"]


@pytest.mark.parametrize(
    "source",
    [
        "https://git.example.com/fork.git",
        "git@git.example.com:me/fork.git",
        "gh:me/fork",
    ],
)
def test_a_typed_in_address_is_recorded_as_it_is(source: str) -> None:
    """project-upgrade goes back to the template the project was made from."""
    record = "{{ cookiecutter.project_slug }}/" + RECORDS[0]
    answers = {
        "_template": source,
        "_output_dir": "/home/example/out",
        "_repo_dir": "/home/example/template",
        "project_name": "demo",
    }
    env = StrictEnvironment(
        context={"cookiecutter": {"_extensions": ["jinja2.ext.do"]}}
    )
    made = env.from_string((ROOT / record).read_text()).render(cookiecutter=answers)
    assert json.loads(made) == {"_template": source, "project_name": "demo"}


def test_the_check_finds_the_owner() -> None:
    """The check is not empty: this repository's own package data names its owner."""
    assert leaks(ROOT / "pyproject.toml")


@pytest.mark.parametrize("coffee", ["", "robin-coffee"])
def test_funding_files_with_and_without_a_name(tmp_path: Path, coffee: str) -> None:
    """Both files end in one line end, so the project's own checks pass from the start."""
    project = bake(ROOT, tmp_path, {**CUSTOMER, "buymeacoffee_username": coffee})
    for name in (".github/FUNDING.yml", ".github/SUPPORT.md"):
        text = (project / name).read_text()
        assert text.endswith("\n") and not text.endswith("\n\n"), name
        assert ("robin-coffee" in text) == bool(coffee), name
    # As the generated lint-check runs it.
    lint = subprocess.run(
        [sys.executable, "-m", "yamllint", ".github/FUNDING.yml"],
        cwd=project,
        capture_output=True,
        text=True,
        check=False,
    )
    assert lint.returncode == 0, lint.stdout + lint.stderr


def test_made_template_keeps_its_makers_names_to_itself(tmp_path: Path) -> None:
    """Statistics and donations of other people's projects must not go to a template's maker."""
    private = {
        "ga_tracking": "G-ROBIN",
        "linkedin_usercode": "robin-link",
        "buymeacoffee_username": "robin-coffee",
    }
    template = bake(ROOT, tmp_path, {**CUSTOMER, **private})
    questions = json.loads((template / "cookiecutter.json").read_text())
    assert {key: questions[key] for key in private} == dict.fromkeys(private, "")
    assert questions["email"] == CUSTOMER["email"]
