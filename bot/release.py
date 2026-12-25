"""Read release metadata shipped with this installation, including offline images."""

import tomllib
from functools import cache
from pathlib import Path
from typing import Any


@cache
def project_metadata() -> dict[str, Any]:
    with (Path(__file__).resolve().parents[1] / "pyproject.toml").open("rb") as source:
        return tomllib.load(source)["project"]


def installed_tag() -> str:
    return "v" + project_metadata()["version"]
