"""Regression tests for TemplateReplacer placeholder fallback and Settings isolation."""

from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

from ableppt.operations import generate_ppt
from ableppt.template.replacer import TemplateReplacer


def _make_template(path: Path, lines: list[str], *, table_rows: list[list[str]] | None = None) -> Path:
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    box = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(8), Inches(3))
    tf = box.text_frame
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        run = p.add_run()
        run.text = line
    if table_rows:
        tbl_shape = slide.shapes.add_table(
            len(table_rows),
            len(table_rows[0]),
            Inches(1),
            Inches(4.2),
            Inches(8),
            Inches(1.5),
        )
        for r_idx, row in enumerate(table_rows):
            for c_idx, cell_text in enumerate(row):
                tbl_shape.table.cell(r_idx, c_idx).text = cell_text
    prs.save(str(path))
    return path


def _read_textbox_lines(path: Path) -> list[str]:
    prs = Presentation(str(path))
    for shape in prs.slides[0].shapes:
        if shape.has_text_frame:
            return [p.text for p in shape.text_frame.paragraphs]
    return []


def _read_table_rows(path: Path) -> list[list[str]]:
    prs = Presentation(str(path))
    for shape in prs.slides[0].shapes:
        if shape.has_table:
            return [[cell.text for cell in row.cells] for row in shape.table.rows]
    return []


def test_generate_ppt_preserves_missing_placeholders_and_clears_explicit_empty(tmp_path: Path):
    template = _make_template(
        tmp_path / "tpl.pptx",
        [
            "项目名称 {project_name}",
            "签字日 {sign_day}",
            "作废金额 {void_amount}",
            "备注 {note}",
            "{standalone_empty}",
            "{standalone_missing}",
        ],
        table_rows=[
            ["字段", "数值"],
            ["金额", "{known_num}"],
            ["未定", "{missing_cell}"],
            ["清空", "{empty_cell}"],
        ],
    )
    config = tmp_path / "config.json"
    config.write_text(
        json.dumps(
            {
                "text_data": {
                    "project_name": "Alpha",
                    "note": "",
                    "standalone_empty": "",
                    "known_num": 0,
                    "empty_cell": "",
                }
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    output = tmp_path / "out.pptx"

    res = generate_ppt(template, config, output)
    assert res["status"] == "ok"
    assert output.is_file()

    assert _read_textbox_lines(output) == [
        "项目名称 Alpha",
        "签字日 {sign_day}",
        "作废金额 {void_amount}",
        "备注 ",
        "",
        "{standalone_missing}",
    ]
    assert _read_table_rows(output) == [
        ["字段", "数值"],
        ["金额", "0"],
        ["未定", "{missing_cell}"],
        ["清空", ""],
    ]


def test_dict_data_provider_preserves_missing_and_none_keys(tmp_path: Path):
    template = _make_template(
        tmp_path / "tpl.pptx",
        [
            "A={a}",
            "B={b}",
            "C={c}",
            "D={d}",
            "E={e}",
            "F={f}",
        ],
    )
    replacer = TemplateReplacer(
        template,
        data_provider={"b": "from_provider", "c": "", "d": None, "f": "fallback"},
    )
    replacer.replace(data={"a": "from_data", "f": None})
    output = tmp_path / "out.pptx"
    replacer.save(output)

    assert _read_textbox_lines(output) == [
        "A=from_data",
        "B=from_provider",
        "C=",
        "D={d}",
        "E={e}",
        "F=fallback",
    ]


def test_callable_data_provider_none_and_error_preserve_placeholder(tmp_path: Path):
    template = _make_template(
        tmp_path / "tpl.pptx",
        [
            "ok={ok}",
            "empty={empty}",
            "none={returns_none}",
            "boom={raises}",
            "zero={zero}",
        ],
    )

    def provider(key: str):
        if key == "ok":
            return "filled"
        if key == "empty":
            return ""
        if key == "returns_none":
            return None
        if key == "raises":
            raise KeyError(key)
        if key == "zero":
            return 0
        return None

    replacer = TemplateReplacer(template, data_provider=provider)
    replacer.replace(data={})
    output = tmp_path / "out.pptx"
    replacer.save(output)

    assert _read_textbox_lines(output) == [
        "ok=filled",
        "empty=",
        "none={returns_none}",
        "boom={raises}",
        "zero=0",
    ]


def test_split_run_missing_placeholder_is_preserved(tmp_path: Path):
    template = tmp_path / "split.pptx"
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    box = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(6), Inches(1))
    p = box.text_frame.paragraphs[0]
    for part in ("签字日 {", "sign_day", "}"):
        run = p.add_run()
        run.text = part
    prs.save(str(template))

    replacer = TemplateReplacer(template)
    replacer.replace(data={})
    output = tmp_path / "split_out.pptx"
    replacer.save(output)

    assert _read_textbox_lines(output) == ["签字日 {sign_day}"]
