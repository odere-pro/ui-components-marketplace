from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from devkit_storybook import states
from devkit_storybook.conftest import Write

pytestmark = pytest.mark.req("SK-07")

STORY = (
    "import Card from './Card.astro';\nexport default { component: Card };\nexport const S = { args: { size: 's' } };\n"
)
LOCAL = (
    "---\nimport type { CardProps } from './types';\ntype Props = CardProps;\n"
    "const { size = 'm' } = Astro.props;\n---\n<b />\n"
)
PACKAGE = LOCAL.replace("./types", "@shop/core")
PLAIN = "export interface CardProps { size?: 's' | 'm' }\n"
MANIFEST = json.dumps({"name": "@shop/core", "exports": {".": {"types": "./dist/index.d.ts"}}})


def _rows(root: Path, capsys: pytest.CaptureFixture[str]) -> list[str]:
    states.main(["--root", str(root)])
    return [row.strip() for row in capsys.readouterr().out.splitlines()]


def _card(site: Write, files: dict[str, str], card: str = LOCAL, story: str = STORY) -> Path:
    return site({"src/Card.astro": card, "src/Card.stories.ts": story, **files})


@pytest.mark.parametrize(
    "files",
    [
        {"src/types.ts": PLAIN},
        {"src/types.d.ts": PLAIN},
        {"src/types/index.ts": PLAIN},
        {"src/types.ts": "export * from './inner.js';\n", "src/inner.ts": PLAIN},
        {
            "src/types.ts": "export type { Own as CardProps } from './own';\n",
            "src/own.ts": "export type Own = { size?: 's' | 'm' };\n",
        },
        {"src/types.ts": "interface CardProps { size?: 's' | 'm' }\nexport { CardProps };\n"},
        {
            "src/types.ts": "import type { Size } from './size';\nexport type CardProps = { size?: Size };\n",
            "src/size.ts": "export type Size = 's' | 'm';\n",
        },
        {
            "src/types.ts": "interface Base { size?: 's' | 'm' }\n"
            "export interface CardProps extends Base { text: string }\n"
        },
    ],
)
def test_a_type_in_a_different_file_gives_its_values(
    site: Write, capsys: pytest.CaptureFixture[str], files: dict[str, str]
) -> None:
    rows = _rows(_card(site, files), capsys)
    assert 'size="s": S' in rows
    assert 'size="m" (default): none' in rows
    assert "props not read" not in rows


@pytest.mark.parametrize(
    "files",
    [
        {},
        {"src/types.ts": PLAIN.replace("export ", "") + "export const other = 1;\n"},
        {"src/types.ts": "export type { CardProps } from './types';\n"},
        {"src/types.ts": "export type CardProps = { size: 's' } | { size: 'm' };\n"},
    ],
)
def test_a_type_that_code_cannot_find_is_named_as_not_read(
    site: Write, capsys: pytest.CaptureFixture[str], files: dict[str, str]
) -> None:
    rows = _rows(_card(site, files), capsys)
    assert "props not read" in rows
    assert not any(row.startswith("size=") for row in rows)


def test_the_type_of_an_installed_package_is_read_from_its_declarations(
    site: Write, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = "node_modules/@shop/core"
    files = {f"{folder}/package.json": MANIFEST, f"{folder}/dist/index.d.ts": PLAIN}
    rows = _rows(_card(site, files, PACKAGE), capsys)
    assert 'size="s": S' in rows
    assert 'size="m" (default): none' in rows


def test_the_type_of_a_linked_package_is_read_from_its_source(site: Write, capsys: pytest.CaptureFixture[str]) -> None:
    schema = (
        "export const cardProps = { size: optional(oneOf(['s', 'm'])) };\n"
        "export type CardProps = Infer<typeof cardProps>;\n"
    )
    built = "export type CardProps = Infer<typeof cardProps>;\n"
    linked = {
        "core/package.json": MANIFEST,
        "core/src/index.ts": "export * from './card.ts';\n",
        "core/src/card.ts": schema,
        "core/dist/index.d.ts": built,
    }
    root = _card(site, linked, PACKAGE)
    (root / "node_modules/@shop").mkdir(parents=True)
    os.symlink(root / "core", root / "node_modules/@shop/core")
    assert 'size="s": S' in _rows(root, capsys)


@pytest.mark.parametrize(
    "schema",
    [
        "export const card = z.object({ size: z.enum(['s', 'm']).optional() });\n"
        "export type CardProps = z.infer<typeof card>;\n",
        "export const card = v.object({ size: v.optional(v.picklist(['s', 'm'])) });\n"
        "export type CardProps = v.InferOutput<typeof card>;\n",
        "const sizes = ['s', 'm'] as const;\n"
        "const card = define({ name: 'Card', props: { size: optional(oneOf(sizes)) } });\n"
        "export type CardProps = PropsOf<typeof card>;\n",
    ],
)
def test_a_type_from_a_schema_gives_its_values(site: Write, capsys: pytest.CaptureFixture[str], schema: str) -> None:
    rows = _rows(_card(site, {"src/types.ts": schema}), capsys)
    assert 'size="s": S' in rows
    assert 'size="m" (default): none' in rows


@pytest.mark.parametrize(
    ("field", "row"),
    [
        ("z.boolean()", "size=true: none"),
        ("z.string().min(1)", "open: size"),
        ("z.array(z.enum(['s', 'm']))", "open: size"),
        ("z.enum(['s', 'm']).transform(up)", "type not read: size"),
        ("size()", "type not read: size"),
        ("z.enum(sizes)", "type not read: size"),
    ],
)
def test_only_a_closed_field_of_a_schema_gives_values(
    site: Write, capsys: pytest.CaptureFixture[str], field: str, row: str
) -> None:
    schema = f"export const card = z.object({{ size: {field} }});\nexport type CardProps = z.infer<typeof card>;\n"
    card = LOCAL.replace("const { size = 'm' }", "const { size }")
    assert row in _rows(_card(site, {"src/types.ts": schema}, card), capsys)


def test_the_other_part_of_a_joined_type_is_named(site: Write, capsys: pytest.CaptureFixture[str]) -> None:
    card = LOCAL.replace("= CardProps;", "= CardProps & Omit<HTMLAttributes<'b'>, keyof CardProps>;")
    rows = _rows(_card(site, {"src/types.ts": PLAIN}, card), capsys)
    assert 'size="s": S' in rows
    assert "other props not read: Omit<HTMLAttributes<'b'>, keyof CardProps>" in rows


@pytest.mark.parametrize(
    "story",
    [
        "import { samples } from './samples';\n{meta}export const S = { args: samples.small };\n",
        "import { card } from './samples';\nconst samples = card.samples;\n"
        "{meta}export const S = { args: samples.small };\n",
        "import { samples } from './samples';\n{meta}export const S = { args: { ...samples.small, text: 'x' } };\n",
        "const small = { size: 's' };\n{meta}export const S = { args: small };\n",
        "import { card } from './samples';\nconst { samples } = card;\n"
        "{meta}export const S = { args: samples.small };\n",
        "import { card } from './samples';\nconst {\n  name,\n  samples: own,\n} = card;\n"
        "{meta}export const S = { args: { ...own.small, text: 'x' } };\n",
    ],
)
def test_args_from_a_shared_object_prove_their_values(
    site: Write, capsys: pytest.CaptureFixture[str], story: str
) -> None:
    samples = (
        "export const samples = { small: { size: 's' } } satisfies Samples;\n"
        "export const card = define({ name: 'Card', samples: samples });\n"
    )
    meta = "import Card from './Card.astro';\nexport default { component: Card };\n"
    files = {"src/types.ts": PLAIN, "src/samples.ts": samples}
    rows = _rows(_card(site, files, story=story.replace("{meta}", meta)), capsys)
    assert 'size="s": S' in rows


@pytest.mark.parametrize("args", ["samples.gone", "samples['small']", "make()", "{ ...samples.gone }"])
def test_args_that_code_cannot_follow_prove_nothing(site: Write, capsys: pytest.CaptureFixture[str], args: str) -> None:
    story = STORY.replace("{ size: 's' }", args) + "const samples = { small: { size: 's' } };\n"
    rows = _rows(_card(site, {"src/types.ts": PLAIN}, story=story), capsys)
    assert 'size="s": not proven' in rows
    assert "story not read: S (args)" in rows


@pytest.mark.parametrize("taken", ["{ samples = {} } = card", "{ ...samples } = card", "{ samples } = make()"])
def test_a_taken_name_that_code_cannot_follow_proves_nothing(
    site: Write, capsys: pytest.CaptureFixture[str], taken: str
) -> None:
    story = STORY.replace("{ size: 's' }", "samples.small")
    story += f"const card = {{ samples: {{ small: {{ size: 's' }} }} }};\nconst {taken};\n"
    rows = _rows(_card(site, {"src/types.ts": PLAIN}, story=story), capsys)
    assert 'size="s": not proven' in rows


@pytest.mark.parametrize(
    "props",
    [
        "{ ...shared, text: string() }",
        "{ size, text: string() }",
        "{ size: shared.size }",
        "{ size: own }",
    ],
)
def test_a_schema_that_takes_a_shared_prop_gives_its_values(
    site: Write, capsys: pytest.CaptureFixture[str], props: str
) -> None:
    schema = (
        "import { shared } from './shared';\n"
        "const { size, size: own } = shared;\n"
        f"const card = define({{ name: 'Card', props: {props} }});\n"
        "export type CardProps = PropsOf<typeof card>;\n"
    )
    shared = "export const shared = { size: optional(oneOf(['s', 'm'])) };\n"
    rows = _rows(_card(site, {"src/types.ts": schema, "src/shared.ts": shared}), capsys)
    assert 'size="s": S' in rows
    assert 'size="m" (default): none' in rows


def test_a_shared_part_of_a_schema_that_code_cannot_follow_is_named(
    site: Write, capsys: pytest.CaptureFixture[str]
) -> None:
    schema = (
        "const card = define({ name: 'Card', props: { size: optional(oneOf(['s', 'm'])), ...make() } });\n"
        "export type CardProps = PropsOf<typeof card>;\n"
    )
    rows = _rows(_card(site, {"src/types.ts": schema}), capsys)
    assert 'size="s": S' in rows
    assert "other props not read: ...make()" in rows


def test_2_schemas_that_take_each_other_end_with_a_name(site: Write, capsys: pytest.CaptureFixture[str]) -> None:
    schema = (
        "const one = { ...two };\nconst two = { ...one };\n"
        "const card = define({ name: 'Card', props: { ...one } });\n"
        "export type CardProps = PropsOf<typeof card>;\n"
    )
    rows = _rows(_card(site, {"src/types.ts": schema}), capsys)
    assert any(row.startswith("other props not read: ...") for row in rows)


def test_an_import_wins_over_a_local_name_in_a_function(site: Write, capsys: pytest.CaptureFixture[str]) -> None:
    story = (
        "import { samples } from './samples';\n"
        + STORY.replace("{ size: 's' }", "samples.small")
        + "const play = () => {\n  const samples = find('b');\n  return samples;\n};\n"
    )
    files = {"src/types.ts": PLAIN, "src/samples.ts": "export const samples = { small: { size: 's' } };\n"}
    assert 'size="s": S' in _rows(_card(site, files, story=story), capsys)
