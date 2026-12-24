from __future__ import annotations

from pathlib import Path

import pytest

from devkit_storybook.bodies import Member, named
from devkit_storybook.conftest import Write
from devkit_storybook.jstext import source
from devkit_storybook.schema import inferred, values_of
from devkit_storybook.typefiles import Scope, TypeFiles
from devkit_storybook.values import reference

pytestmark = pytest.mark.req("SK-07")


def _no_alias(_: Path, __: str) -> list[Path]:
    return []


def _scope(write: Write, text: str, name: str, others: dict[str, str] | None = None) -> tuple[TypeFiles, Scope]:
    root = write({"a.ts": text, **(others or {})})
    return TypeFiles({}, _no_alias), Scope(root / "a.ts", source("a.ts", text), name)


def test_a_renamed_export_is_found_under_its_own_name(write: Write) -> None:
    files, scope = _scope(
        write,
        "import { Big as Size } from './b';\n",
        "Size",
        {"b.ts": "export { Own as Big } from './c';", "c.ts": "export type Own = 's';"},
    )
    found = files.find(scope)
    assert found is not None
    assert (found.path.name, found.name) == ("c.ts", "Own")


def test_two_files_that_export_each_other_end_with_no_result(write: Write) -> None:
    loop = {"b.ts": "export * from './c';", "c.ts": "export * from './b';"}
    files, scope = _scope(write, "import { Size } from './b';\n", "Size", loop)
    assert files.find(scope) is None


@pytest.mark.parametrize(
    ("path", "found"), [("card.samples.small", True), ("card.samples.gone", False), ("card.name", False)]
)
def test_a_path_leads_to_its_object_only(write: Write, path: str, found: bool) -> None:
    text = "const card = define({ name: 'Card', samples: { small: { size: 's' } } });\n"
    files, scope = _scope(write, text, "")
    assert (reference(files, scope, path) is not None) is found


@pytest.mark.parametrize(
    ("text", "values"),
    [
        ("z.enum(['s', 'm'])", (["'s'", "'m'"], False)),
        ("optional(z.string())", (None, True)),
        ("make()", (None, False)),
    ],
)
def test_a_schema_field_is_closed_open_or_not_read(text: str, values: tuple[list[str] | None, bool]) -> None:
    found, opened = values_of(source("a.ts", text), (0, len(text)))
    assert ([value.replace('"', "'") for value in found] if found else None, opened) == values


@pytest.mark.parametrize(
    ("text", "name"), [("z.infer<typeof card>", "card"), ("PropsOf<typeof card>", "card"), ("Pick<Card, 'a'>", None)]
)
def test_only_an_inferred_type_names_a_schema(text: str, name: str | None) -> None:
    assert inferred(text) == name


def test_a_later_part_of_a_joined_type_wins_and_an_unknown_part_is_kept(write: Write) -> None:
    text = "type Card = { size: 's' } & { size: 'm'; text: string } & Omit<Rest, 'x'>;\n"
    body = named(*_scope(write, text, "Card"))
    assert body is not None
    assert body.members["text"] == Member((), False, True)
    assert "m" in "".join(body.members["size"].values)
    assert body.more == ["Omit<Rest, 'x'>"]
