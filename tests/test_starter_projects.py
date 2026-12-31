# test_starter_projects.py for cookiecutter-cookiecutter
#
# SPDX-FileCopyrightText: Copyright (c) 2025-2026, Jared W. Cook
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""Verify that second-stage projects contain the selected, usable scaffold."""

import hashlib
import json
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import yaml

from starter_fixture import bake_generator, bake_starter


@pytest.fixture(scope="module")
def starter_generator(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Bake one generator in CI mode without external tool installation."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("CI", "true")
        return bake_generator(tmp_path_factory.mktemp("starter-generator"))


@pytest.mark.parametrize(
    "case",
    [
        ("python", "src/demo_project/__init__.py", "pytest-run"),
        ("c/c++", "CMakeLists.txt", "ctest-run"),
        ("typescript", "package.json", "npm-test"),
        ("ruby", "Gemfile", "rspec-test"),
        ("rust", "Cargo.toml", "cargo-build"),
        ("ansible", "galaxy.yml", "galaxy-build"),
        ("ros2", "src/demo_project/package.xml", "colcon-build"),
        ("documentation", "docs/index.md", "help"),
        ("cookiecutter", "cookiecutter.json", "cookiecutter-render"),
    ],
)
def test_starter_projects(
    starter_generator: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case: tuple[str, str, str],
) -> None:
    """CI renders real manifests and registry recipes, but never runs setup."""
    monkeypatch.setenv("CI", "true")
    kind, manifest, target = case
    project = bake_starter(starter_generator, tmp_path, kind)
    assert (project / manifest).is_file()
    assert (project / "LICENSE.md").is_file()
    assert (project / "STARTER.md").is_file()
    assert not (project / ".git").exists()
    assert not (project / ".venv").exists()
    assert not (project / "Dockerfile").exists()
    with (project / "pyproject.toml").open("rb") as stream:
        assert tomllib.load(stream)["project"]["name"] == "demo-project"
    result = subprocess.run(
        ["make", "-n", target],
        cwd=project,
        check=True,
        capture_output=True,
        text=True,
    )
    assert not result.stderr
    if kind == "c/c++":
        assert "cmake --build" in result.stdout
    if kind != "cookiecutter":
        assert "cookiecutter-render:" not in (project / "Makefile").read_text()


def test_explicit_tool_choices(
    starter_generator: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An explicit false overrides automatic tool selection."""
    monkeypatch.setenv("CI", "true")
    project = bake_starter(
        starter_generator,
        tmp_path,
        "c/c++",
        __gcc={"cmake": False, "ctest": True},
        __tools={"docker": True, "podman": True},
    )
    makefile = (project / "Makefile").read_text()
    assert "cmake-build:" not in makefile
    assert "ctest-run:" in makefile
    assert "docker-build:" in makefile
    assert "podman-build:" in makefile
    assert (project / "Dockerfile").is_file()
    context = json.loads((project / "docs/cookiecutter_input.json").read_text())
    assert context["__gcc"]["cmake"] is False
    assert context["__gcc"]["ctest"] is True
    for engine in ("docker", "podman"):
        result = subprocess.run(
            ["make", "-n", f"{engine}-run", "CONTAINER_RUN_ARGS=--rm"],
            cwd=project,
            check=True,
            capture_output=True,
            text=True,
        )
        assert f"{engine} run --rm " in result.stdout
        assert "--rm -it" not in result.stdout


def test_relative_template_source(
    starter_generator: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A generated template resolves its source when invoked with a relative path."""
    monkeypatch.setenv("CI", "true")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "cookiecutter",
            ".",
            "--no-input",
            "--output-dir",
            str(tmp_path),
            "project_name=relative-starter",
            "template_type=python",
        ],
        cwd=starter_generator,
        check=True,
        capture_output=True,
        text=True,
    )
    project = tmp_path / "relative-starter"
    assert (project / "Makefile").is_file()
    assert (project / "src/relative_starter/__init__.py").is_file()
    assert not (project / ".git").exists()


def assert_cla_policy(project: Path) -> None:
    """Verify the generated workflow is bound to the actual agreement."""
    data = (project / "cla/v2/agreement.md").read_bytes()
    digest = hashlib.sha1(
        f"blob {len(data)}\0".encode() + data, usedforsecurity=False
    ).hexdigest()
    workflow = yaml.safe_load((project / ".github/workflows/cla.yml").read_text())
    job = workflow["jobs"]["CLAAssistant"]
    assert job["timeout-minutes"] == 5
    steps = job["steps"]
    assert digest in steps[0]["run"]
    assert "CLA_AGREEMENT_BLOB_SHA" not in steps[0]["run"]
    branch = "${{ github.event.repository.default_branch }}"
    assert steps[0]["env"]["AGREEMENT_BRANCH"] == branch
    options = steps[-1]["with"]
    assert options["branch"] == "cla-signatures"
    assert steps[2]["env"]["SIGNATURE_BRANCH"] == "cla-signatures"
    assert options["path-to-signatures"] == "cla/v2/signatures.json"
    assert options["path-to-document"] == (
        "https://github.com/${{ github.repository }}/blob/"
        f"{branch}/cla/v2/agreement.md"
    )
    assert options["custom-pr-sign-comment"].encode() in data
    assert (project / "cla/v2/privacy.md").is_file()
    assert not (project / "cla/v2/signatures.json").exists()


def test_generated_cla_policy(
    starter_generator: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify parent and second-stage CLA output without generated website docs."""
    monkeypatch.setenv("CI", "true")
    assert_cla_policy(starter_generator)
    project = bake_starter(
        starter_generator,
        tmp_path,
        "python",
        company="Cook's Code, Inc.",
        github_org="cookscodeinc",
        _default_branch="master",
    )
    assert_cla_policy(project)
    agreement = (project / "cla/v2/agreement.md").read_text()
    assert "an agreement with Cook's Code, Inc." in agreement
    workflow = yaml.safe_load((project / ".github/workflows/cla.yml").read_text())
    allowlist = workflow["jobs"]["CLAAssistant"]["steps"][-1]["with"]["allowlist"]
    assert "cookscodeinc-bot" in allowlist.split(",")


def test_commercial_licence_choice(
    starter_generator: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The commercial choice writes the approved licence text and no AGPL notice."""
    monkeypatch.setenv("CI", "true")
    spdx = "LicenseRef-CooksCodeInc-Source-Code-Commercial"
    project = bake_starter(starter_generator, tmp_path, "python", license=spdx)
    licence = project / "LICENSE.md"
    assert hashlib.sha256(licence.read_bytes()).hexdigest() == (
        "7b74c9cd5329061db7e424451d3a73b8e86937c1171ec80ad79c5595a65dfbe8"
    )
    assert f"SPDX-License-Identifier: {spdx}\n" in (project / "Makefile").read_text()
    assert_cla_policy(project)
    assert (
        "The project is licensed under the Cook's Code, Inc. "
        "Source Code Commercial Licence."
    ) in (project / "cla/v2/agreement.md").read_text()
    for path in project.rglob("*"):
        if path.is_file() and path != licence:
            data = path.read_bytes()
            assert b"AGPL" not in data and b"Affero" not in data, path


def test_readme_names_the_licence(
    starter_generator: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """For every choice the README and LICENSE.md name the same licence."""
    monkeypatch.setenv("CI", "true")
    titles = {
        "AGPL-3.0-or-later": "GNU AFFERO GENERAL PUBLIC LICENSE",
        "AGPL-3.0-only": "GNU AFFERO GENERAL PUBLIC LICENSE",
        "GPL-3.0-or-later": "GNU GENERAL PUBLIC LICENSE",
        "GPL-3.0-only": "GNU GENERAL PUBLIC LICENSE",
        "Apache-2.0": "Apache License",
        "BSD-3-Clause": "BSD 3-Clause License",
        "BSD-2-Clause": "BSD 2-Clause License",
        "0BSD": "BSD Zero Clause License",
        "MIT": "MIT License",
        "Unlicense": "This is free and unencumbered software",
        "LicenseRef-CooksCodeInc-Source-Code-Commercial": (
            "Cook's Code, Inc. Source Code Commercial Licence"
        ),
    }
    questions = json.loads((starter_generator / "cookiecutter.json").read_text())
    assert questions["license"] == list(titles)
    offer = "also available under a commercial licence from Cook's Code, Inc.: "
    for number, (spdx, title) in enumerate(titles.items()):
        project = bake_starter(
            starter_generator,
            tmp_path / str(number),
            "python",
            license=spdx,
            company="Cook's Code, Inc.",
            email="contact@example.invalid",
        )
        assert title in (project / "LICENSE.md").read_text()[:200], spdx
        readme = (project / "README.md").read_text()
        named = title if spdx.startswith("LicenseRef-") else f"{spdx} License"
        assert f"licensed under the **{named}**" in readme
        assert "](LICENSE.md)" in readme
        assert readme.endswith(f"\nSPDX-License-Identifier: {spdx}\n")
        assert (f"{offer}contact@example.invalid." in readme) == (
            spdx == "AGPL-3.0-or-later"
        )
    # Another maker's project offers nothing in the company's name.
    other = bake_starter(starter_generator, tmp_path / "other", "python")
    assert offer not in (other / "README.md").read_text()


def test_support_and_source_header_follow_the_licence(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A commercial project is not called open source; an AGPL project reads as before."""
    monkeypatch.setenv("CI", "true")
    spdx = "LicenseRef-CooksCodeInc-Source-Code-Commercial"
    supports = {
        "": "8643a48b27f5863efcd8e5bd7e624a7c31fc7e44890ef8d35f63241d216ff271",
        "example-coffee": "14ddeab3bc3a32da82b58d9c59bcdbd9a05fa48152f062cb4c1297d2c0ad3c99",
    }
    for number, (coffee, digest) in enumerate(supports.items()):
        commercial = bake_generator(
            tmp_path / f"commercial-{number}",
            license=spdx,
            buymeacoffee_username=coffee,
        )
        support = (commercial / ".github/SUPPORT.md").read_text()
        assert "This project is maintained by Cook's Code, Inc. We try" in support
        assert "open-source" not in support
        source = (commercial / "cookiecutter_template_source/__init__.py").read_text()
        assert f"# SPDX-License-Identifier: {spdx}\n" in source
        assert "AGPL" not in source and "Affero" not in source
        compile(source, "__init__.py", "exec")
        agpl = bake_generator(
            tmp_path / f"agpl-{number}",
            license="AGPL-3.0-or-later",
            buymeacoffee_username=coffee,
        )
        support = (agpl / ".github/SUPPORT.md").read_bytes()
        assert hashlib.sha256(support).hexdigest() == digest
        source = (agpl / "cookiecutter_template_source/__init__.py").read_text()
        assert "# SPDX-License-Identifier: AGPL-3.0-or-later\n" in source


def test_dco_remains_separate(
    starter_generator: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """DCO selections must not create CLA agreements or signature records."""
    monkeypatch.setenv("CI", "true")
    project = bake_starter(
        starter_generator,
        tmp_path,
        "python",
        contribution_model="DCO",
    )
    assert not (project / "cla").exists()
    assert not (project / ".github/workflows/cla.yml").exists()

    workflow = yaml.safe_load((project / ".github/workflows/dco.yml").read_text())
    assert workflow["permissions"] == {"pull-requests": "read", "contents": "read"}
    assert list(workflow["jobs"]) == ["DCO"]
    assert "git commit -s" in (project / "CONTRIBUTING.md").read_text()
    run = workflow["jobs"]["DCO"]["steps"][0]["run"]
    script = run.split("\n", 1)[1].rsplit("\nPYTHON", 1)[0]
    namespace: dict[str, object] = {"__name__": "dco_fixture"}
    exec(compile(script, "<generated-dco>", "exec"), namespace)
    head = "a" * 40
    monkeypatch.setenv("PR_NUMBER", "1")
    monkeypatch.setenv("EXPECTED_HEAD", head)
    monkeypatch.setenv("GITHUB_REPOSITORY", "example/project")
    author = {"name": "Example Contributor", "email": "example@example.invalid"}
    commit: dict[str, object] = {"author": author, "message": "message"}
    entry = {"sha": head, "commit": commit}

    def fake_api(endpoint: str) -> object:
        if "/commits?" in endpoint:
            return [entry]
        return {"head": {"sha": head}, "commits": 1}

    namespace["api"] = fake_api
    main = namespace["main"]
    assert callable(main)
    for message in (
        "message",
        "message\n\nSigned-off-by: Other <other@example.invalid>",
        "Signed-off-by: Example Contributor <example@example.invalid>\n\nbody",
    ):
        commit["message"] = message
        with pytest.raises(SystemExit, match="lack the author's sign-off"):
            main()
    commit["message"] = (
        "message\n\nSigned-off-by: Example Contributor <example@example.invalid>"
    )
    main()
    monkeypatch.setenv("EXPECTED_HEAD", "b" * 40)
    with pytest.raises(SystemExit, match="head changed"):
        main()


def test_documentation_dependency_selection(
    starter_generator: Path, tmp_path: Path
) -> None:
    """Select the validated theme and install the Sphinx build dependencies."""
    enabled = bake_starter(
        starter_generator,
        tmp_path / "enabled",
        "python",
        add_github_docs=True,
        add_sphinx_docs=True,
    )
    context = json.loads((enabled / "docs/cookiecutter_input.json").read_text())
    assert context["theme"] == "just-the-docs/just-the-docs@v0.12.0"
    config = tomllib.loads((enabled / "pyproject.toml").read_text())
    dependencies = config["project"]["optional-dependencies"]["docs"]
    assert {"myst-parser>=4.0", "PyYAML>=6.0", "nutri-matic>=0.1.15"} <= set(
        dependencies
    )
    makefile = (enabled / "Makefile").read_text()
    assert "jekyll-build: sphinx" in makefile
    disabled = bake_starter(
        starter_generator,
        tmp_path / "disabled",
        "python",
        add_github_docs=False,
        add_sphinx_docs=False,
        theme="just-the-docs/just-the-docs@v0.11.0",
    )
    context = json.loads((disabled / "docs/cookiecutter_input.json").read_text())
    assert context["theme"] == "just-the-docs/just-the-docs@v0.11.0"
    config = tomllib.loads((disabled / "pyproject.toml").read_text())
    assert config["project"]["optional-dependencies"]["docs"] == []
