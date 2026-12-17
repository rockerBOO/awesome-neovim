#!/usr/bin/env python
"""Auto-sort entries for the Awesome-Neovim list."""

import re
import sys

NO_DEDUP: list[str] = [
    "",  # Empty lines
    "<!--lint disable awesome-spell-check-->",
    "<!--lint enable awesome-spell-check-->",
    "<!--lint disable double-link -->",
    "[**⬆ back to top**](#contents)",
    "<!--lint enable double-link -->",
]


def dedup(split_data: list[str]) -> list[str]:
    """Deduplicate data."""
    new_data: list[str] = []
    unique_values: list[str] = []
    for v in split_data:
        append: bool = False
        if v in NO_DEDUP:
            append = True
        elif v not in unique_values:
            unique_values.append(v)
            append = True

        if append:
            new_data.append(v)

    return new_data


def divide_sections(data: str) -> list[str]:
    """Divide data into sections."""
    split_data: list[str] = data.split("\n")
    result: dict[str, dict[str, tuple[int, str]]] = {}
    section: str = ""
    is_sortable: bool = False
    for i, value in enumerate(split_data):
        if not is_sortable:
            if re.match(r"^###*\s(?!Contents)", value):
                is_sortable = True
            else:
                continue

        # The following assumes `is_sortable` to be `True`
        if re.match(r"^##\s[a-zA-Z0-9\s\-_\!\+\[\]\(\)\{\}]+", value):
            section = value
            result[section] = {}
        elif section != "":
            if re.match(r"^\s*-\s\[.*/.*\]\(.*\)\s-\s", value):
                key = (
                    value.lstrip(" ")
                    .lstrip("-")
                    .lstrip(" ")
                    .split(" ")[0]
                    .split("/")[1]
                    .split("]")[0]
                    .lstrip("[")
                )
                result[section][key] = (i, value)
            elif re.match(r"^\s*-\s\[.*\]\(.*\)\s-\s", value):
                key = (
                    value.lstrip(" ")
                    .lstrip("-")
                    .lstrip(" ")
                    .split(" ")[0]
                    .split("]")[0]
                    .lstrip("[")
                )
                result[section][key] = (i, value)

    for k1 in result.keys():
        keys: list[str] = list(result[k1].keys())
        keys.sort()

        linenrs: list[tuple[int, str]] = [tup for tup in result[k1].values()]
        linenrs.sort(key=lambda tup: tup[0])

        j: int = 0
        for k2 in keys:
            for line in linenrs:
                if re.search(k2, line[1]):
                    print((linenrs[j][0], line[1]))
                    result[k1][k2] = (linenrs[j][0], line[1])
                    break

            j += 1

    for v1 in result.values():
        for i, v in v1.values():
            split_data[i] = v

    return split_data


def main() -> int:
    """Execute main workflow."""
    with open("./README.md", "r") as file:
        new_data: str = "\n".join(dedup(divide_sections(file.read())))

    with open("./README.md", "w") as file:
        file.write(new_data)

    return 0


if __name__ == "__main__":
    sys.exit(main())
