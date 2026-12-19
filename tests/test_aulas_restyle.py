from colorsys import rgb_to_hls
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.dml import MSO_FILL, MSO_THEME_COLOR
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.oxml import serialize_part_xml
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt
import pytest


CLI = Path(__file__).resolve().parents[1] / "skills/aulas/scripts/aulas.py"
CUSTOM_TABLE_STYLE = "{B57B5B66-607D-4D58-ABFC-B740DDD1FF2C}"


def run_cli(*args):
    return subprocess.run([sys.executable, str(CLI), *map(str, args)], capture_output=True, text=True)


@pytest.fixture
def preservation_deck(tmp_path):
    deck = Presentation()
    image = tmp_path / "ilustracao.png"
    Image.new("RGB", (32, 24), "white").save(image)
    for kind in ("one", "two", "dots", "group", "outside", "table", "three", "hidden"):
        slide = deck.slides.add_slide(deck.slide_layouts[5])
        slide.shapes.title.text = "Ilustração anatômica"
        if kind == "table":
            slide.shapes.add_table(1, 1, Inches(1), Inches(2), Inches(4), Inches(1)).table.cell(0, 0).text = "Dado"
            continue
        for index in range({"two": 2, "three": 3}.get(kind, 1)):
            slide.shapes.add_picture(str(image), Inches(1 + 3 * index), Inches(2), Inches(2))
        if kind in {"dots", "group", "outside", "hidden"}:
            shapes = slide.shapes
            if kind in {"group", "outside"}:
                shapes = shapes.add_group_shape().shapes
            for x in ((0.2, 3.5) if kind == "outside" else (1.5, 2.5)):
                dot = shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(2.5), Pt(6), Pt(6))
                if kind == "hidden":
                    dot._element.nvSpPr.cNvPr.set("hidden", "1")
    source = tmp_path / "original.pptx"
    deck.save(source)
    return source


@pytest.mark.parametrize("style", ["padrao", "ousado"])
@pytest.mark.parametrize("source_slide,allowed", [(1, False), (3, True), (4, True), (6, True), (7, True)])
def test_generate_validates_preserved_content(tmp_path, preservation_deck, style, source_slide, allowed):
    script = tmp_path / "roteiro.json"
    script.write_text(json.dumps({
        "estilo": style, "parcerias": False, "precificacao": False,
        "slides": [{"tipo": "capa"}, {"tipo": "sumario"}, {"tipo": "modulo"}, {
            "tipo": "preservado", "deck": preservation_deck.name, "slide": source_slide,
            "titulo": "Ilustração anatômica",
        }, {"tipo": "encerramento"}],
    }), encoding="utf-8")
    out = tmp_path / "aula.pptx"
    result = run_cli("gerar", script, out, "--sem-conferir")

    if allowed:
        assert result.returncode == 0, result.stderr
        assert len(Presentation(out).slides) == 5
    else:
        assert result.returncode == 2, result.stdout + result.stderr
        assert not out.exists()
        assert "esqueleto inválido" in result.stderr
        assert any(line.startswith("slide 4:") and all(term in line for term in (
            "preservado", "tabela", "marcação", "texto_imagem", "imagem_modo",
        )) for line in result.stderr.splitlines())


@pytest.mark.parametrize("third", ["narrow", "repeated", "hidden", "hidden_copy", "content"])
def test_extraction_and_generation_agree_on_decorative_images(tmp_path, third):
    original = Presentation()
    source = tmp_path / "original.pptx"
    first = original.slides.add_slide(original.slide_layouts[6])
    slide = original.slides.add_slide(original.slide_layouts[6])
    for index, color in enumerate(("red", "green", "blue")):
        image = tmp_path / f"{color}.png"
        Image.new("RGB", (24, 24), color).save(image)
        width = 0.4 if index == 2 and third == "narrow" else 2
        picture = slide.shapes.add_picture(str(image), Inches(1 + 3 * index), Inches(2), Inches(width), Inches(2))
        if index == 2 and third == "hidden":
            picture._element.nvPicPr.cNvPr.set("hidden", "1")
            slide.shapes.add_picture(str(image), Inches(7), Inches(2), Inches(0.4), Inches(2))
        if index == 2 and third in {"repeated", "hidden_copy"}:
            other = first.shapes.add_picture(str(image), Inches(1), Inches(2), Inches(2), Inches(2))
            if third == "hidden_copy":
                other._element.nvPicPr.cNvPr.set("hidden", "1")
    original.save(source)

    folder = tmp_path / "rascunho"
    extracted = run_cli("extrair", source, folder, "--slides", "2")
    assert extracted.returncode == 0, extracted.stderr
    draft, = json.loads((folder / "roteiro-rascunho.json").read_text(encoding="utf-8"))["slides"]
    eligible = third in {"content", "hidden_copy"}
    assert (draft["tipo"] == "preservado") == eligible

    script = tmp_path / "roteiro.json"
    script.write_text(json.dumps({
        "parcerias": False, "precificacao": False,
        "slides": [{"tipo": "capa"}, {"tipo": "sumario"}, {"tipo": "modulo"},
                   {"tipo": "preservado", "deck": source.name, "slide": 2}, {"tipo": "encerramento"}],
    }), encoding="utf-8")
    out = tmp_path / "aula.pptx"
    result = run_cli("gerar", script, out, "--sem-conferir")
    assert result.returncode == (0 if eligible else 2), result.stdout + result.stderr
    assert out.exists() == eligible
    if not eligible:
        assert "slide 4: preservado exige" in result.stderr


def test_generate_accumulates_preservation_and_structure_errors(tmp_path, preservation_deck):
    script = tmp_path / "roteiro.json"
    script.write_text(json.dumps({
        "parcerias": False, "precificacao": False,
        "slides": [{"tipo": "preservado", "deck": preservation_deck.name, "slide": i}
                   for i in (2, 5, 8)],
    }), encoding="utf-8")
    result = run_cli("gerar", script, tmp_path / "aula.pptx", "--sem-conferir")

    assert result.returncode == 2, result.stdout + result.stderr
    assert "slide 1: deve ser capa" in result.stderr
    assert "slide 4: falta encerramento" in result.stderr
    for i in (1, 2, 3):
        assert any(line.startswith(f"slide {i}:") and "imagem_modo" in line for line in result.stderr.splitlines())


def test_extract_suggests_preservation_only_for_eligible_content(tmp_path, preservation_deck):
    folder = tmp_path / "rascunho"
    result = run_cli("extrair", preservation_deck, folder)

    assert result.returncode == 0, result.stderr
    slides = json.loads((folder / "roteiro-rascunho.json").read_text(encoding="utf-8"))["slides"]
    assert [slide["tipo"] for slide in slides] == [
        "capa", "texto_imagem", "preservado", "preservado", "texto_imagem", "preservado", "preservado", "texto_imagem",
    ]
    assert slides[1]["imagem_modo"] == "conter"
    assert len(slides[1]["imagens"]) == 2
    assert slides[1]["imagem"] == slides[1]["imagens"][0]["caminho"]
    assert slides[1]["revisar"] is True


def restyle_one(tmp_path, original, style, title="Novo título"):
    source = tmp_path / "original.pptx"
    original.save(source)
    script = tmp_path / "roteiro.json"
    script.write_text(json.dumps({
        "estilo": style, "avulso": True,
        "slides": [{"tipo": "preservado", "deck": source.name, "slide": 1, "titulo": title}],
    }), encoding="utf-8")
    out = tmp_path / "restyle.pptx"
    result = run_cli("gerar", script, out)
    assert result.returncode == 0, result.stderr
    return list(Presentation(out).slides[0].shapes)


@pytest.mark.parametrize("style,skip_check", [("padrao", False), ("ousado", True)])
def test_preserved_overflow_saves_editable_draft_and_continues(tmp_path, style, skip_check):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    box = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(6), Inches(2))
    box.name = "Lista original"
    box.text_frame.auto_size = MSO_AUTO_SIZE.NONE
    box.text = "\v".join(["Item"] * 220)
    source = tmp_path / "original.pptx"
    original.save(source)
    script = tmp_path / "roteiro.json"
    script.write_text(json.dumps({
        "estilo": style, "avulso": True,
        "slides": [
            {"tipo": "frase", "frase": "Antes"},
            {"tipo": "preservado", "deck": source.name, "slide": 1, "titulo": "Material"},
            {"tipo": "frase", "frase": "Depois"},
        ],
    }), encoding="utf-8")
    out = tmp_path / "aula.pptx"
    out.write_bytes(b"previous version")
    result = run_cli("gerar", script, out, *(["--sem-conferir"] if skip_check else []))

    assert result.returncode == 1, result.stdout + result.stderr
    assert out.read_bytes() == b"previous version"
    draft, = tmp_path.glob("aula - revisar-*.pptx")
    assert str(draft) in result.stderr
    assert "slide 2" in result.stderr and "divida" in result.stderr
    assert "ok:" not in result.stdout
    if not skip_check:
        assert "Texto provavelmente estourado" in result.stdout
    slides = Presentation(draft).slides
    assert len(slides) == 3
    copied = next(shape for shape in slides[1].shapes if shape.name == box.name)
    assert copied.text == box.text
    assert copied.width > Inches(1) and copied.height > Inches(1)
    assert any(shape.has_text_frame and "Depois" in shape.text for shape in slides[2].shapes)


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_standalone_preserved_chart_keeps_editable_series_and_workbook(tmp_path, style):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    data = CategoryChartData()
    data.categories = ["Primeiro", "Segundo"]
    data.add_series("Exemplo", (3, 7))
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1), Inches(2), Inches(6), Inches(4), data,
    ).chart
    workbook = chart.part.chart_workbook.xlsx_part.blob

    shapes = restyle_one(tmp_path, original, style)
    copied, = [shape.chart for shape in shapes if shape.has_chart]
    assert copied.chart_type == chart.chart_type
    assert [category.label for category in copied.plots[0].categories] == ["Primeiro", "Segundo"]
    assert copied.series[0].name == "Exemplo"
    assert copied.series[0].values == (3, 7)
    assert copied.part.chart_workbook.xlsx_part.blob == workbook


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_preserved_removes_slide_links_but_keeps_external_links(tmp_path, style):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    destination = original.slides.add_slide(original.slide_layouts[6])
    internal = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(4), Inches(1))
    internal.text = "Próximo tópico"
    internal.click_action.target_slide = destination
    external = slide.shapes.add_textbox(Inches(1), Inches(4), Inches(4), Inches(1))
    external.text = "Material de apoio"
    url = "https://example.org/material"
    external.click_action.hyperlink.address = url

    copied = {shape.name: shape for shape in restyle_one(tmp_path, original, style)}
    label = copied[internal.name]
    assert label.text == internal.text
    assert not list(label.element.iter(qn("a:hlinkClick")))
    assert all(rel.reltype != RT.SLIDE for rel in label.part.rels.values())
    assert copied[external.name].click_action.hyperlink.address == url


def contrast_ratio(first, second):
    def luminance(color):
        channels = [channel / 255 for channel in color]
        linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
                  for value in channels]
        return sum(value * weight for value, weight in zip(linear, (0.2126, 0.7152, 0.0722)))

    low, high = sorted(map(luminance, (first, second)))
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_preserved_maps_box_and_table_paint_to_model_palette(tmp_path, style):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2), Inches(2), Inches(4), Inches(1))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor.from_string("EEECE1")
    box.line.color.rgb = RGBColor.from_string("999999")
    box.text = "Painel"
    box.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string("FFFFFF")
    table = slide.shapes.add_table(1, 1, Inches(2), Inches(4), Inches(4), Inches(1))
    cell = table.table.cell(0, 0)
    cell.text = "Célula"
    cell.fill.solid()
    cell.fill.fore_color.rgb = RGBColor.from_string("999999")
    cell._tc.tcPr.insert(0, parse_xml(
        f'<a:lnL {nsdecls("a")}><a:solidFill><a:srgbClr val="EEECE1"/></a:solidFill></a:lnL>'
    ))

    copied = {shape.name: shape for shape in restyle_one(tmp_path, original, style)}
    copied_box = copied[box.name]
    copied_cell = copied[table.name].table.cell(0, 0)
    assert str(copied_box.fill.fore_color.rgb) == "FAF6F4"
    assert str(copied_box.line.color.rgb) == "B68B85"
    assert str(copied_cell.fill.fore_color.rgb) == "B68B85"
    border = copied_cell._tc.tcPr.find(f"{qn('a:lnL')}/{qn('a:solidFill')}/{qn('a:srgbClr')}")
    assert border.get("val") == "FAF6F4"
    for item in (copied_box, copied_cell):
        foreground = item.text_frame.paragraphs[0].runs[0].font.color.rgb
        assert contrast_ratio(foreground, item.fill.fore_color.rgb) >= 4.5


@pytest.mark.parametrize("style", ["padrao", "ousado"])
@pytest.mark.parametrize("invisible", ["no_fill", "transparent"])
def test_preserved_keeps_empty_placeholder_only_with_own_fill(tmp_path, style, invisible):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[3])
    painted, transparent = slide.placeholders[1], slide.placeholders[2]
    painted.name, transparent.name = "Painel colorido", "Painel transparente"
    painted.fill.solid()
    painted.fill.fore_color.rgb = RGBColor.from_string("9C4C48")
    if invisible == "no_fill":
        transparent.fill.background()
    else:
        transparent.fill.solid()
        transparent.fill.fore_color.rgb = RGBColor.from_string("9C4C48")
        transparent._element.spPr.solidFill[0].append(parse_xml(f'<a:alpha {nsdecls("a")} val="0"/>'))
    slide.shapes.add_table(1, 1, Inches(1), Inches(3), Inches(3), Inches(1)).table.cell(0, 0).text = "Item"

    copied = {shape.name: shape for shape in restyle_one(tmp_path, original, style)}
    panel = copied[painted.name]
    assert not panel.is_placeholder
    assert not panel.text
    assert str(panel.fill.fore_color.rgb) == "9C4C48"
    assert transparent.name not in copied


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_preserved_normalizes_and_checks_table_cell_text_color(tmp_path, style):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    cell = slide.shapes.add_table(1, 1, Inches(2), Inches(3), Inches(4), Inches(1)).table.cell(0, 0)
    cell.fill.solid()
    cell.fill.fore_color.rgb = RGBColor.from_string("FFFFFF")
    cell.text = "Item de exemplo"
    cell.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string("2E2E2E")

    restyle_one(tmp_path, original, style)
    path = tmp_path / "restyle.pptx"
    deck = Presentation(path)
    copied = next(shape.table.cell(0, 0) for shape in deck.slides[0].shapes if shape.has_table)
    run = copied.text_frame.paragraphs[0].runs[0]
    assert run.text == cell.text
    assert str(run.font.color.rgb) == "404040"

    run.font.color.rgb = RGBColor.from_string("2E2E2E")
    deck.save(path)
    checked = run_cli("conferir", path, "--estilo", style)
    assert checked.returncode == 1
    assert "Cor de texto 2E2E2E fora da paleta" in checked.stdout


@pytest.mark.parametrize("style", ["padrao", "ousado"])
@pytest.mark.parametrize("kind", [MSO_SHAPE.RECTANGLE, MSO_SHAPE.RIGHT_ARROW])
def test_preserved_large_overlay_allows_legend_color_for_arrow_but_not_panel(tmp_path, style, kind):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    image = tmp_path / "foto.png"
    Image.new("RGB", (32, 24), "white").save(image)
    slide.shapes.add_picture(str(image), Inches(1), Inches(1), Inches(6))
    overlay = slide.shapes.add_shape(kind, Inches(2), Inches(2), Inches(4), Inches(2))
    purple = RGBColor.from_string("682FAA")
    overlay.fill.solid()
    overlay.fill.fore_color.rgb = purple
    overlay.line.fill.background()
    label = slide.shapes.add_textbox(Inches(1), Inches(6), Inches(4), Inches(0.5))
    label.text = "Legenda"
    label.text_frame.paragraphs[0].runs[0].font.color.rgb = purple

    copied = {shape.name: shape for shape in restyle_one(tmp_path, original, style)}
    assert copied[overlay.name].fill.fore_color.rgb == purple
    font = copied[label.name].text_frame.paragraphs[0].runs[0].font
    assert str(font.color.rgb) == ("682FAA" if kind == MSO_SHAPE.RIGHT_ARROW else "404040")
    if kind == MSO_SHAPE.RECTANGLE:
        path = tmp_path / "restyle.pptx"
        deck = Presentation(path)
        changed = next(shape for shape in deck.slides[0].shapes if shape.name == label.name)
        changed.text_frame.paragraphs[0].runs[0].font.color.rgb = purple
        deck.save(path)
        checked = run_cli("conferir", path, "--estilo", style)
        assert checked.returncode == 1
        assert "Cor de texto 682FAA fora da paleta" in checked.stdout


def test_preserved_keeps_annotations_over_picture(tmp_path):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    image = tmp_path / "foto.png"
    Image.new("RGB", (20, 20), "white").save(image)
    group = slide.shapes.add_group_shape()
    picture = group.shapes.add_picture(str(image), Inches(2), Inches(2), Inches(3))
    marker = group.shapes.add_shape(MSO_SHAPE.OVAL, Inches(3), Inches(3), Inches(0.12), Inches(0.12))
    marker.fill.solid()
    marker.fill.fore_color.rgb = RGBColor.from_string("FFFF00")
    marker.line.fill.background()
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(2), Inches(2), Inches(5), Inches(5))
    line.line.color.rgb = RGBColor.from_string("FFFF00")

    copied = {shape.name: shape for shape in restyle_one(tmp_path, original, "ousado")}
    copied_picture, copied_marker = copied[group.name].shapes
    assert copied_picture.image.blob == picture.image.blob
    assert str(copied_marker.fill.fore_color.rgb) == "FFFF00"
    assert str(copied[line.name].line.color.rgb) == "FFFF00"
    checked = run_cli("conferir", tmp_path / "restyle.pptx", "--estilo", "ousado")
    assert checked.returncode == 0, checked.stderr or checked.stdout
    assert "conteúdo preservado com 1 preenchimento fora da paleta" in checked.stdout
    assert "conteúdo preservado com 1 contorno fora da paleta" in checked.stdout


@pytest.mark.parametrize("case", [
    "yellow", "blue", "purple", "office-rgb", "office-theme", "white-on-wine", "white-over-wine", "title",
])
def test_preserved_normalizes_text_on_its_surface(tmp_path, case):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[1 if case == "title" else 6])
    geometry = (Inches(2), Inches(3), Inches(4), Inches(1))
    wine = RGBColor.from_string("6E2F2C")
    if case.startswith("white"):
        rectangle = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *geometry)
        rectangle.fill.solid()
        rectangle.fill.fore_color.rgb = wine
        shape = rectangle if case == "white-on-wine" else slide.shapes.add_textbox(*geometry)
    elif case == "title":
        slide.shapes.title.text = "Título original"
        shape = slide.placeholders[1]
        shape._element.ph.set("type", "title")
        shape.left, shape.top, shape.width, shape.height = geometry
    else:
        shape = slide.shapes.add_textbox(*geometry)
    frame = shape.text_frame
    frame.auto_size = MSO_AUTO_SIZE.NONE
    paragraph = frame.paragraphs[0]
    paragraph.font.bold = case != "blue"
    paragraph.font.italic = True
    run = paragraph.add_run()
    run.text = "Projeção"
    run.font.name = "Calibri"
    run.font.size = Pt(20)
    yellow = RGBColor.from_string("FFF4A3")
    purple = RGBColor.from_string("682FAA")
    if case in {"yellow", "purple"}:
        marker = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1.7), Inches(3), Inches(0.15), Inches(0.15))
        marker.fill.solid()
        marker.fill.fore_color.rgb = yellow if case == "yellow" else purple
        marker.line.fill.background()
    if case == "office-theme":
        run.font.color.theme_color = MSO_THEME_COLOR.DARK_2
        run.font.color.brightness = 0.4
    else:
        source_colors = {"yellow": yellow, "purple": purple, "blue": RGBColor.from_string("1769F2"),
                         "office-rgb": RGBColor.from_string("1F497D"),
                         "title": RGBColor.from_string("666666")}
        run.font.color.rgb = source_colors.get(case, RGBColor.from_string("FFFFFF"))

    shapes = {item.name: item for item in restyle_one(tmp_path, original, "ousado")}
    copied = shapes[shape.name]
    font = copied.text_frame.paragraphs[0].runs[0].font
    color = font.color.rgb
    if case == "yellow":
        assert 4.5 <= contrast_ratio(color, RGBColor.from_string("FAF6F4")) < 4.6
        assert rgb_to_hls(*color)[0] == pytest.approx(rgb_to_hls(*yellow)[0], abs=0.003)
    elif case == "purple":
        assert color == purple
    elif case.startswith("white"):
        assert str(color) == "FFFFFF"
        assert shapes[rectangle.name].fill.fore_color.rgb == wine
    elif case == "blue":
        assert str(color) == "404040"
    else:
        assert str(color) == "9C4C48"
    assert font.name == ("Montserrat ExtraBold" if case == "title" else "Montserrat")
    assert font.bold == (case != "blue") and font.italic
    assert font.size.pt == pytest.approx(20 * copied.width / shape.width, abs=0.005)


@pytest.mark.parametrize("color, source_dk2, expected", [
    ('<a:schemeClr val="dk2"/>', None, "404040"),
    ('<a:schemeClr val="dk2"/>', "682FAA", "682FAA"),
    ('<a:srgbClr val="1769F2"/>', None, "404040"),
    ('<a:srgbClr val="682FAA"/>', None, "682FAA"),
])
def test_preserved_normalizes_explicit_bullet_color(tmp_path, color, source_dk2, expected):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    if source_dk2:
        part = slide.slide_layout.slide_master.part.part_related_by(RT.THEME)
        theme = parse_xml(part.blob)
        theme.find(f".//{qn('a:clrScheme')}/{qn('a:dk2')}/{qn('a:srgbClr')}").set("val", source_dk2)
        part.blob = serialize_part_xml(theme)
    box = slide.shapes.add_textbox(Inches(2), Inches(3), Inches(4), Inches(1))
    box.text_frame.auto_size = MSO_AUTO_SIZE.NONE
    box.text = "Item"
    paragraph = box.text_frame.paragraphs[0]
    paragraph._p.get_or_add_pPr().extend(parse_xml(node) for node in (
        f'<a:buClr {nsdecls("a")}>{color}</a:buClr>',
        f'<a:buChar {nsdecls("a")} char="•"/>',
    ))
    marker = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1.7), Inches(3), Inches(0.15), Inches(0.15))
    marker.fill.solid()
    marker.fill.fore_color.rgb = RGBColor.from_string("682FAA")
    marker.line.fill.background()

    copied = next(shape for shape in restyle_one(tmp_path, original, "padrao") if shape.name == box.name)
    bullet = copied.text_frame.paragraphs[0]._p.pPr.find(qn("a:buClr"))
    assert len(bullet) == 1
    assert bullet[0].tag == qn("a:srgbClr")
    assert bullet[0].get("val") == expected


def picture_fill(slide, image):
    _, rid = slide.part.get_or_add_image_part(str(image))
    slide._element.cSld.insert(0, parse_xml(
        f'<p:bg {nsdecls("p", "a", "r")}><p:bgPr><a:blipFill><a:blip r:embed="{rid}"/>'
        '<a:stretch><a:fillRect/></a:stretch></a:blipFill></p:bgPr></p:bg>'
    ))


@pytest.mark.parametrize("picture_kind", ["shape", "fill"])
def test_preserved_copies_full_slide_picture_behind_labels(tmp_path, picture_kind):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    image = tmp_path / "photo.png"
    Image.new("RGB", (32, 24), "#9C4C48").save(image)
    label = slide.shapes.add_textbox(Inches(2), Inches(3), Inches(1), Inches(0.5))
    label.text = "Rótulo"
    if picture_kind == "shape":
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor.from_string("101010")
        picture = slide.shapes.add_picture(str(image), 0, 0, original.slide_width, original.slide_height)
        picture.name = "Fundo foto"
    else:
        picture_fill(slide, image)

    shapes = restyle_one(tmp_path, original, "ousado")
    pictures = [shape for shape in shapes
                if shape.shape_type == MSO_SHAPE_TYPE.PICTURE and shape.image.blob == image.read_bytes()]
    assert len(pictures) == 1
    picture = pictures[0]
    copied_label = next(shape for shape in shapes if shape.has_text_frame and shape.text == label.text)
    assert shapes.index(picture) < shapes.index(copied_label)
    assert picture.top == pytest.approx(Inches(1.35), abs=1)
    assert picture.height == pytest.approx(Inches(5.375 - 1.35), abs=1)
    scale = picture.height / original.slide_height
    assert copied_label.left - picture.left == pytest.approx(label.left * scale, abs=2)
    assert copied_label.top - picture.top == pytest.approx(label.top * scale, abs=2)
    assert all(shape.name != "Preserved content background" for shape in shapes)


@pytest.mark.parametrize("style, panel_color", [("padrao", "141211"), ("ousado", "1C1212")])
@pytest.mark.parametrize("surface", ["slide", "layout", "master", "rectangle", "layout-image", "shaded", "light"])
def test_preserved_matches_effective_background_contrast(tmp_path, style, panel_color, surface):
    original = Presentation()
    layout = original.slide_layouts[6]
    slide = original.slides.add_slide(layout)
    if surface == "layout-image":
        image = tmp_path / "dark.png"
        Image.new("RGB", (32, 24), "#151515").save(image)
        picture_fill(layout, image)
    elif surface == "rectangle":
        rectangle = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, original.slide_width, original.slide_height)
        rectangle.name = "Retângulo original"
        rectangle.fill.solid()
        rectangle.fill.fore_color.rgb = RGBColor.from_string("303030")
    else:
        fill = {"slide": slide, "layout": layout, "master": layout.slide_master, "shaded": slide,
                "light": layout.slide_master}[surface].background.fill
        fill.solid()
        fill.fore_color.theme_color = MSO_THEME_COLOR.DARK_1
        if surface == "shaded":
            fill.fore_color.theme_color = MSO_THEME_COLOR.LIGHT_1
            fill.fore_color.brightness = -0.8
        if surface == "light":
            slide.background.fill.solid()
            slide.background.fill.fore_color.rgb = RGBColor.from_string("F0F0F0")
    label = slide.shapes.add_textbox(Inches(2), Inches(3), Inches(3), Inches(1))
    run = label.text_frame.paragraphs[0].add_run()
    run.text = "Texto branco"
    run.font.color.rgb = RGBColor.from_string("FFFFFF")

    shapes = restyle_one(tmp_path, original, style)
    copied_label = next(shape for shape in shapes if shape.has_text_frame and shape.text == label.text)
    color = copied_label.text_frame.paragraphs[0].runs[0].font.color.rgb
    if surface != "light":
        assert str(color) == "FFFFFF"
    else:
        background = RGBColor.from_string("FAF6F4" if style == "ousado" else "FFFFFF")
        assert contrast_ratio(color, background) >= 4.5
    assert all(shape.name != "Retângulo original" for shape in shapes)
    if surface == "layout-image":
        assert all(shape.shape_type != MSO_SHAPE_TYPE.PICTURE or shape.image.blob != image.read_bytes()
                   for shape in shapes)
    panels = [shape for shape in shapes if shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE
              and shape.fill.type == MSO_FILL.SOLID and str(shape.fill.fore_color.rgb) == panel_color]
    if surface == "light":
        assert panels == []
        return
    assert len(panels) == 1
    panel = panels[0]
    assert shapes.index(panel) < shapes.index(copied_label)
    assert panel.left <= copied_label.left <= copied_label.left + copied_label.width <= panel.left + panel.width
    assert panel.top <= copied_label.top <= copied_label.top + copied_label.height <= panel.top + panel.height


@pytest.fixture
def source_deck(tmp_path):
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    background = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    background.name = "Fundo"
    background.fill.solid()
    background.fill.fore_color.rgb = RGBColor.from_string("FFFFFF")
    slide.shapes.title.text = "Título de teste"
    image = tmp_path / "foto.png"
    Image.new("RGB", (32, 16), "#9C4C48").save(image)
    logo = slide.shapes.add_picture(str(image), Inches(9), 0, Inches(0.3))
    logo.name = "Logo"
    page = slide.shapes.add_textbox(Inches(9), Inches(7), Inches(0.5), Inches(0.3))
    page.name = "Número de página"
    page.text = "1"
    slide.shapes.add_picture(str(image), Inches(1), Inches(2), Inches(4))
    for y, value in ((3, "Depois"), (2, "Antes")):
        textbox = slide.shapes.add_textbox(Inches(6), Inches(y), Inches(3), Inches(0.3))
        textbox.text_frame.auto_size = MSO_AUTO_SIZE.NONE
        textbox.text = value
    group = slide.shapes.add_group_shape()
    group.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2), Inches(2.5), Inches(0.8), Inches(0.3)).text = "Rótulo"
    group.shapes.add_picture(str(image), Inches(2), Inches(3), Inches(0.5))
    for x in (1.5, 2.5, 3.5):
        connector = slide.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(2), Inches(x), Inches(3),
        )
        connector.name = f"Conector original {x}"
        connector.end_connect(group.shapes[0], 0)
    table = slide.shapes.add_table(1, 2, Inches(1), Inches(5), Inches(4), Inches(0.5)).table
    table.cell(0, 0).text = "Célula A"
    table.cell(0, 1).text = "Célula B"
    table._tbl.tblPr.find(qn("a:tableStyleId")).text = CUSTOM_TABLE_STYLE
    style_part = prs.part.part_related_by(RT.TABLE_STYLES)
    styles = parse_xml(style_part.blob)
    styles.append(parse_xml(
        f'<a:tblStyle {nsdecls("a")} styleId="{CUSTOM_TABLE_STYLE}" styleName="Teste">'
        '<a:wholeTbl><a:tcStyle><a:tcBdr><a:top><a:ln><a:solidFill>'
        '<a:srgbClr val="999999"/></a:solidFill></a:ln></a:top></a:tcBdr>'
        '<a:fill><a:solidFill><a:srgbClr val="9C4C48"/>'
        '</a:solidFill></a:fill></a:tcStyle></a:wholeTbl></a:tblStyle>'
    ))
    style_part.blob = serialize_part_xml(styles)
    for number in range(2, 6):
        other = prs.slides.add_slide(prs.slide_layouts[5])
        other.shapes.title.text = f"Slide {number}"
        if number in (2, 3):
            drawing = other.shapes.add_group_shape().shapes if number == 2 else other.shapes
            drawing.add_picture(str(image), Inches(1), Inches(2), Inches(4))
            y = Inches(2.5 if number == 2 else 5)
            for x in (1.5, 2.5, 3.5, 4.5):
                drawing.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), y, Inches(x), y + Inches(0.5))
    path = tmp_path / "original.pptx"
    prs.save(path)
    return path, image.read_bytes()


def test_extract_retains_text_and_filters_slides(tmp_path, source_deck):
    source, image = source_deck
    folder = tmp_path / "rascunho"
    result = run_cli("extrair", source, folder, "--slides", "1-3,5")
    assert result.returncode == 0, result.stderr
    draft = json.loads((folder / "roteiro-rascunho.json").read_text(encoding="utf-8"))
    assert draft["avulso"] is True
    assert [slide["origem"] for slide in draft["slides"]] == [1, 2, 3, 5]
    first = draft["slides"][0]
    assert first["titulo"] == "Título de teste"
    assert first["textos"] == ["Título de teste", "Antes", "Rótulo", "Depois", "Célula A", "Célula B", "1"]
    assert first["formas_desenhadas"] == 4
    assert first["tipo"] == "preservado"
    assert len(first["imagens"]) == 3
    assert all((folder / item["caminho"]).read_bytes() == image for item in first["imagens"])
    assert [slide["tipo"] for slide in draft["slides"]] == ["preservado", "preservado", "texto_imagem", "modulo"]
    assert [slide["revisar"] for slide in draft["slides"]] == [False, False, True, False]
    assert draft["slides"][2]["imagem_modo"] == "conter"
    assert draft["slides"][1]["formas_desenhadas"] == 5
    out = folder / "rascunho.pptx"
    generated = run_cli("gerar", folder / "roteiro-rascunho.json", out)
    assert generated.returncode == 0, generated.stderr
    assert len(Presentation(out).slides) == 4
    bad = run_cli("extrair", source, tmp_path / "invalido", "--slides", "4-6")
    assert bad.returncode == 2
    assert "6" in bad.stderr
    assert not (tmp_path / "invalido").exists()


@pytest.mark.parametrize("extension, image_format", [("png", "PNG"), ("jpg", "JPEG")])
def test_extract_applies_crop_per_picture(tmp_path, extension, image_format):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    image = tmp_path / f"photo.{extension}"
    with Image.new("RGB", (96, 64), "blue") as pixels:
        pixels.paste("red", (12, 8, 60, 56))
        pixels.save(image)
    slide.shapes.add_picture(str(image), Inches(1), Inches(1), Inches(3))
    cropped = slide.shapes.add_picture(str(image), Inches(1), Inches(4), Inches(2), Inches(2))
    cropped.crop_left, cropped.crop_top = 0.125, 0.125
    cropped.crop_right, cropped.crop_bottom = 0.375, 0.125
    source = tmp_path / "original.pptx"
    original.save(source)
    folder = tmp_path / "rascunho"

    result = run_cli("extrair", source, folder)

    assert result.returncode == 0, result.stderr
    draft = json.loads((folder / "roteiro-rascunho.json").read_text(encoding="utf-8"))
    untouched, cropped = draft["slides"][0]["imagens"]
    assert (folder / untouched["caminho"]).read_bytes() == image.read_bytes()
    assert "recortada" not in untouched
    with Image.open(folder / cropped["caminho"]) as exported:
        assert exported.size == (48, 48)
        assert exported.format == image_format
        red, _, blue = exported.getpixel((24, 24))
        assert red > 230 and blue < 25
    assert cropped["recortada"] is True


def test_extract_keeps_transparent_margin_for_negative_crop_in_group(tmp_path):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    image = tmp_path / "photo.png"
    Image.new("RGB", (96, 64), "red").save(image)
    group = slide.shapes.add_group_shape()
    picture = group.shapes.add_picture(str(image), Inches(1), Inches(1), Inches(3))
    picture.crop_left = -0.125
    picture.crop_right = 0.25
    source = tmp_path / "original.pptx"
    original.save(source)
    folder = tmp_path / "rascunho"

    result = run_cli("extrair", source, folder)

    assert result.returncode == 0, result.stderr
    draft = json.loads((folder / "roteiro-rascunho.json").read_text(encoding="utf-8"))
    item, = draft["slides"][0]["imagens"]
    with Image.open(folder / item["caminho"]) as exported:
        assert exported.size == (84, 64)
        assert exported.getpixel((11, 32))[3] == 0
        assert exported.getpixel((12, 32)) == (255, 0, 0, 255)
    assert item["recortada"] is True


def test_extract_suggests_layouts_from_simple_slide_content(tmp_path):
    prs = Presentation()
    cases = [
        ("Aula de teste", "Turma A", "capa", False),
        ("CONTEÚDO programático", "Primeiro\n\nSegundo", "sumario", True),
        ("Introdução", "", "modulo", False),
        ("Materiais", "Item A\vItem B", "texto_imagem", True),
        ("“Uma frase curta.”", "", "frase", True),
        ("Prática", "", "modulo", False),
        ("Sumário", "Parte A\nParte B", "sumario", True),
        ("Uma frase comum " * 6, "", "texto_imagem", True),
    ]
    for title, body, _, _ in cases:
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        slide.shapes.title.text = title
        if body:
            slide.shapes.add_textbox(Inches(1), Inches(2), Inches(7), Inches(3)).text = body
    source = tmp_path / "sugestoes.pptx"
    prs.save(source)
    folder = tmp_path / "rascunho"

    result = run_cli("extrair", source, folder)

    assert result.returncode == 0, result.stderr
    slides = json.loads((folder / "roteiro-rascunho.json").read_text(encoding="utf-8"))["slides"]
    assert [(slide["tipo"], slide.get("revisar")) for slide in slides] == [
        (kind, review) for _, _, kind, review in cases
    ]
    assert [slide["textos"] for slide in slides] == [
        [title, body] if body else [title] for title, body, _, _ in cases
    ]
    assert [slides[2]["numero"], slides[5]["numero"]] == [1, 2]
    assert slides[1]["itens"] == ["Primeiro", "Segundo"]
    assert slides[6]["itens"] == ["Parte A", "Parte B"]
    assert slides[3]["topicos"] == ["Item A", "Item B"]
    assert slides[3]["imagem_modo"] == slides[7]["imagem_modo"] == "conter"
    assert "imagem" not in slides[3]
    assert slides[4]["frase"] == "“Uma frase curta.”"


def test_extract_ranks_images_by_slide_area_and_filters_decorations(tmp_path):
    prs = Presentation()
    strip = tmp_path / "faixa.png"
    logo = tmp_path / "marca.png"
    photo = tmp_path / "foto.png"
    Image.new("RGB", (1674, 50), "black").save(strip)
    Image.new("RGB", (20, 20), "white").save(logo)
    Image.new("RGB", (16, 16), "red").save(photo)
    for number in range(1, 11):
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        slide.shapes.title.text = f"Slide {number}"
        if number < 10:
            slide.shapes.add_picture(str(logo), Inches(1), Inches(1), Inches(6), Inches(3))
        if number == 2:
            slide.shapes.add_picture(str(strip), 0, 0, prs.slide_width, Inches(0.3))
            group = slide.shapes.add_group_shape()
            group.shapes.add_picture(str(photo), Inches(2), Inches(4), Inches(2), Inches(1))
            group.width = Inches(4)
            group.height = Inches(2)
    source = tmp_path / "imagens.pptx"
    prs.save(source)
    folder = tmp_path / "rascunho"

    result = run_cli("extrair", source, folder, "--slides", "2")

    assert result.returncode == 0, result.stderr
    slide, = json.loads((folder / "roteiro-rascunho.json").read_text(encoding="utf-8"))["slides"]
    assert slide["tipo"] == "texto_imagem"
    assert [(folder / item["caminho"]).read_bytes() for item in slide["imagens"]] == [
        logo.read_bytes(), photo.read_bytes(), strip.read_bytes(),
    ]
    assert [item["decorativa"] for item in slide["imagens"]] == [True, False, True]
    assert slide["imagem"] == slide["imagens"][1]["caminho"]


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_generate_clinical_case_from_extracted_images(tmp_path, style):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[5])
    slide.shapes.title.text = "Caso de teste"
    decoration = tmp_path / "marca.png"
    photo = tmp_path / "foto.png"
    Image.new("RGB", (16, 16), "white").save(decoration)
    Image.new("RGB", (32, 24), "red").save(photo)
    logo = slide.shapes.add_picture(str(decoration), Inches(9), 0, Inches(0.4))
    logo.name = "Logo"
    slide.shapes.add_picture(str(photo), Inches(1), Inches(2), Inches(4))
    source = tmp_path / "original.pptx"
    original.save(source)
    folder = tmp_path / "rascunho"

    extracted = run_cli("extrair", source, folder)
    assert extracted.returncode == 0, extracted.stderr
    script = folder / "roteiro-rascunho.json"
    draft = json.loads(script.read_text(encoding="utf-8"))
    draft_slide, = draft["slides"]
    assert [item["decorativa"] for item in draft_slide["imagens"]] == [False, True]
    draft_slide["tipo"] = "caso_clinico"
    draft["estilo"] = style
    script.write_text(json.dumps(draft), encoding="utf-8")

    out = tmp_path / "caso.pptx"
    generated = run_cli("gerar", script, out)
    assert generated.returncode == 0, generated.stdout + generated.stderr
    slide, = Presentation(out).slides
    pictures = [shape.image.blob for shape in slide.shapes if shape.shape_type == MSO_SHAPE_TYPE.PICTURE]
    assert pictures.count(photo.read_bytes()) == 1
    assert decoration.read_bytes() not in pictures


def test_extract_maps_single_callout_to_module_badge(tmp_path):
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.shapes.title.text = "Aula de teste"
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.shapes.title.text = "Prática"
    callout = "Conheça o material de apoio"
    slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1), Inches(6), Inches(6), Inches(0.5))
    slide.shapes.add_textbox(Inches(1), Inches(6), Inches(6), Inches(0.5)).text = callout
    source = tmp_path / "divisoria.pptx"
    prs.save(source)
    folder = tmp_path / "rascunho"

    result = run_cli("extrair", source, folder)

    assert result.returncode == 0, result.stderr
    slide = json.loads((folder / "roteiro-rascunho.json").read_text(encoding="utf-8"))["slides"][1]
    assert slide["tipo"] == "modulo"
    assert slide["selo"] == callout
    assert slide["textos"] == ["Prática", callout]


def test_extract_suggests_native_layout_for_textless_content(tmp_path):
    prs = Presentation()
    photo = tmp_path / "foto.png"
    Image.new("RGB", (16, 16), "red").save(photo)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.shapes.add_picture(str(photo), 0, 0, prs.slide_width, prs.slide_height)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1), Inches(2), Inches(2), Inches(2))
    prs.slides.add_slide(prs.slide_layouts[5])
    source = tmp_path / "sem-texto.pptx"
    prs.save(source)
    folder = tmp_path / "rascunho"

    result = run_cli("extrair", source, folder)

    assert result.returncode == 0, result.stderr
    picture, drawing, empty = json.loads(
        (folder / "roteiro-rascunho.json").read_text(encoding="utf-8")
    )["slides"]
    for slide in (picture, drawing):
        assert slide["tipo"] == "texto_imagem"
        assert slide["imagem_modo"] == "conter"
        assert slide["revisar"] is True
        assert slide["motivo"] == "conteúdo só em imagem"
        assert not slide.get("vazio")
    assert empty["vazio"] is True
    assert empty["tipo"] == "texto_imagem"


@pytest.mark.parametrize("style", ["padrao", "ousado"])
@pytest.mark.parametrize("title_source", ["detected", "script", "both"])
def test_preserved_omits_only_first_matching_text_box(tmp_path, style, title_source):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    notes = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(5), Inches(1))
    notes.name = "Title with notes"
    notes.text = "Título original\nTexto complementar"
    title = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(5), Inches(1))
    title.name = "Original title"
    title.text = "Título original" if title_source == "detected" else "  TÍTULO:\v  ORIGINAL!"
    repeated_top = 0.5 if title_source == "both" else 4
    repeated = slide.shapes.add_textbox(Inches(1), Inches(repeated_top), Inches(5), Inches(1))
    repeated.name = "Second match"
    repeated.text = "título original."
    script_title = "Título revisado" if title_source == "detected" else "Título original"

    shapes = restyle_one(tmp_path, original, style, script_title)

    copied_text = {shape.name: shape.text for shape in shapes if shape.has_text_frame}
    assert title.name not in copied_text
    assert copied_text[notes.name] == "Título original\nTexto complementar"
    assert copied_text[repeated.name] == "título original."
    assert sum(value.casefold() == script_title.casefold() for value in copied_text.values()) == 1


@pytest.mark.parametrize("separator", [" -\v", "\t:\n", " <a:br/> "])
def test_extract_flattens_title_from_regular_text_box(tmp_path, separator):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    title = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(5), Inches(1))
    title.text = f"  Título{separator}  de teste!  "
    source = tmp_path / "original.pptx"
    original.save(source)

    folder = tmp_path / "rascunho"
    result = run_cli("extrair", source, folder)
    assert result.returncode == 0, result.stderr
    entry = json.loads((folder / "roteiro-rascunho.json").read_text(encoding="utf-8"))["slides"][0]
    assert entry["titulo"] == "Título de teste!"
    assert entry["textos"] == [title.text]


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_preserved_drops_multiline_title_with_nearby_rules(tmp_path, style):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    title = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(5), Inches(1))
    title.name = "Original title"
    title.text = "Título -\vde teste"
    body = slide.shapes.add_textbox(Inches(2), Inches(3), Inches(3), Inches(1))
    body.name = "Body"
    body.text = "Texto a preservar"
    for name, points, weight in [
        ("Vertical rule", (0.78, 1, 0.78, 2), 2.25),
        ("Horizontal rule", (1, 0.85, 6, 0.85), 2.25),
        ("Rule at limit", (0.7, 1.5, 0.7, 2.5), 2.25),
        ("Misaligned line", (0.78, 1.51, 0.78, 2.51), 2.25),
        ("Distant line", (0.69, 1, 0.69, 2), 2.25),
        ("Thick line", (1, 2.1, 6, 2.1), 8),
        ("Diagonal annotation", (1, 2.1, 2, 3), 2.25),
    ]:
        line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, *map(Inches, points))
        line.name = name
        line.line.width = Pt(weight)

    copied = {shape.name: shape for shape in restyle_one(tmp_path, original, style)}

    assert not {"Original title", "Vertical rule", "Horizontal rule", "Rule at limit"} & copied.keys()
    assert copied["Body"].text == "Texto a preservar"
    assert {"Misaligned line", "Distant line", "Thick line", "Diagonal annotation"} <= copied.keys()


def test_standard_preserved_frame_keeps_divider_below_title(tmp_path, source_deck):
    source, _ = source_deck
    titles = ["Título curto", "INDICAÇÕES ESTÉTICAS\nAVANÇADAS\n\n"]
    script = tmp_path / "roteiro.json"
    script.write_text(json.dumps({
        "estilo": "padrao", "avulso": True,
        "slides": [
            {"tipo": "preservado", "deck": source.name, "slide": 1, "titulo": title, "kicker": "Teste"}
            for title in titles
        ],
    }), encoding="utf-8")
    out = tmp_path / "restyle.pptx"
    result = run_cli("gerar", script, out)
    assert result.returncode == 0, result.stderr

    original = Presentation(source).slides[0]
    copied_names = {shape.name for shape in list(original.shapes)[4:]}
    for slide, title in zip(Presentation(out).slides, titles, strict=True):
        expected = title.rstrip().upper()
        heading = next(
            shape for shape in slide.shapes
            if shape.has_text_frame and shape.text.rstrip() == expected
        )
        divider = next(
            shape for shape in slide.shapes
            if shape.shape_type == MSO_SHAPE_TYPE.LINE and shape.height == 0
        )
        copied = [shape for shape in slide.shapes if shape.name in copied_names]
        if "\n" in expected:
            assert heading.height >= Inches(0.8)
            assert [paragraph.text for paragraph in heading.text_frame.paragraphs] == expected.splitlines()
        assert heading.top + heading.height < divider.top
        assert min(shape.top for shape in copied) > divider.top + divider.height


def test_bold_preserved_reserves_space_for_wrapped_title(tmp_path):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    body = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(2), Inches(1), Inches(1), Inches(3))
    title = "PLANEJAMENTO E ORGANIZAÇÃO DAS ATIVIDADES PRÁTICAS DO MÓDULO AVANÇADO"

    shapes = restyle_one(tmp_path, original, "ousado", title)

    heading = next(shape for shape in shapes if shape.has_text_frame and shape.text == title)
    copied = next(shape for shape in shapes if shape.name == body.name)
    assert heading.top == Inches(0.62)
    assert heading.width > Inches(6)
    assert heading.height > Inches(0.6)
    assert heading.top + heading.height < copied.top


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_preserved_objects_and_exact_standalone_slide_count(tmp_path, source_deck, style):
    source, image = source_deck
    script = tmp_path / "roteiro.json"
    script.write_text(json.dumps({
        "estilo": style, "avulso": True, "precificacao": True, "parcerias": True,
        "slides": [{"tipo": "preservado", "deck": source.name, "slide": 1, "titulo": "Novo título", "kicker": "Teste"}],
    }), encoding="utf-8")
    out = tmp_path / "restyle.pptx"
    result = run_cli("gerar", script, out)
    assert result.returncode == 0, result.stderr
    presentation = Presentation(out)
    assert len(presentation.slides) == 1
    slide = presentation.slides[0]
    shapes = slide.shapes
    original = Presentation(source).slides[0].shapes
    kept = list(original)[4:]
    copied = [shape for shape in shapes if shape.name in {item.name for item in kept}]
    assert [shape.shape_type for shape in copied] == [shape.shape_type for shape in kept]
    assert {shape.name for shape in shapes}.isdisjoint({"Fundo", "Logo", "Número de página"})
    assert all(shape.text != "Título de teste" for shape in shapes if shape.has_text_frame)
    assert copied[0].image.blob == image
    group = next(shape for shape in copied if shape.shape_type == MSO_SHAPE_TYPE.GROUP)
    assert group.shapes[0].text == "Rótulo"
    assert group.shapes[1].image.blob == image
    assert copied[-1].table.cell(0, 1).text == "Célula B"
    shape_ids = [node.get("id") for node in slide._element.iter(qn("p:cNvPr"))]
    assert len(set(shape_ids)) == len(shape_ids)
    rel_prefix = qn("r:id").rsplit("}", 1)[0] + "}"
    used_rels = {value for node in slide._element.iter() for attr, value in node.attrib.items()
                 if attr.startswith(rel_prefix) and value}
    assert used_rels <= set(slide.part.rels)
    table_style_id = copied[-1].table._tbl.tblPr.find(qn("a:tableStyleId")).text
    assert table_style_id == CUSTOM_TABLE_STYLE
    styles = parse_xml(presentation.part.part_related_by(RT.TABLE_STYLES).blob)
    definitions = [node for node in styles.iter(qn("a:tblStyle")) if node.get("styleId") == table_style_id]
    assert len(definitions) == 1
    assert [node.get("val") for node in definitions[0].iter(qn("a:srgbClr"))] == ["B68B85", "9C4C48"]
    cell = copied[-1].table.cell(0, 1)
    assert str(cell.fill.fore_color.rgb) == "9C4C48"
    assert contrast_ratio(cell.text_frame.paragraphs[0].runs[0].font.color.rgb, cell.fill.fore_color.rgb) >= 4.5
    for shape in copied:
        if shape.shape_type == MSO_SHAPE_TYPE.LINE:
            assert int(shape._element.find(".//" + qn("a:endCxn")).get("id")) == group.shapes[0].shape_id
    scale = copied[0].width / kept[0].width
    for old, new in zip(kept, copied, strict=True):
        assert new.width == pytest.approx(old.width * scale, abs=2)
        assert new.height == pytest.approx(old.height * scale, abs=2)
        assert new.left - copied[0].left == pytest.approx((old.left - kept[0].left) * scale, abs=2)
        assert new.top - copied[0].top == pytest.approx((old.top - kept[0].top) * scale, abs=2)


@pytest.mark.parametrize("style, content_top, content_bottom", [
    ("padrao", 1.4, 5.275),
    ("ousado", 1.35, 5.375),
])
@pytest.mark.parametrize("extra_extent", ["table-frame", "background", "empty-shapes"])
def test_preserved_fits_centered_content(tmp_path, style, content_top, content_bottom, extra_extent):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[1 if extra_extent == "empty-shapes" else 5])
    slide.shapes.title.text = "Título original"
    invisible = []
    if extra_extent == "background":
        background = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, original.slide_width, original.slide_height)
        background.fill.solid()
        background.fill.fore_color.rgb = RGBColor.from_string("FFFFFF")
        invisible.append(background.name)
    if extra_extent == "empty-shapes":
        extent = 0, 0, original.slide_width, original.slide_height
        empty = slide.shapes.add_textbox(*extent)
        empty.name = "Empty source textbox"
        empty.text = " \t "
        transparent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *extent)
        transparent.fill.background()
        transparent.line.fill.background()
        placeholder = slide.placeholders[1]
        placeholder._element.spPr.append(parse_xml(f'<a:prstGeom {nsdecls("a")} prst="rect"><a:avLst/></a:prstGeom>'))
        invisible.extend([empty.name, transparent.name, placeholder.name])
    label = slide.shapes.add_textbox(Inches(3), Inches(3), Inches(4), Inches(1))
    label.name = "Rótulo central"
    label.text_frame.margin_left = Inches(0.2)
    run = label.text_frame.paragraphs[0].add_run()
    run.text = "Conteúdo"
    run.font.size = Pt(8)
    label.line.width = Pt(2)
    frame = slide.shapes.add_table(1, 1, Inches(3), Inches(4), Inches(4), Inches(1))
    frame.name = "Tabela central"
    cell = frame.table.cell(0, 0)
    cell.text = "Célula"
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<a:lnL {nsdecls("a")} w="{Pt(1)}"/>'))
    if extra_extent == "table-frame":
        frame.height = Inches(5)
    source = tmp_path / "original.pptx"
    original.save(source)

    script = tmp_path / "roteiro.json"
    script.write_text(json.dumps({
        "estilo": style, "avulso": True,
        "slides": [{"tipo": "preservado", "deck": source.name, "slide": 1, "titulo": "Novo título"}],
    }), encoding="utf-8")
    out = tmp_path / "restyle.pptx"
    result = run_cli("gerar", script, out)
    assert result.returncode == 0, result.stderr
    deck = Presentation(out)
    shapes = deck.slides[0].shapes
    copied_label = next(shape for shape in shapes if shape.name == label.name)
    copied_table = next(shape for shape in shapes if shape.name == frame.name)

    left, right = Inches(0.45), deck.slide_width - Inches(0.45)
    top, bottom = Inches(content_top), Inches(content_bottom)
    copied_bottom = copied_table.top + copied_table.table.rows[0].height
    copied_width = copied_label.width
    copied_height = copied_bottom - copied_label.top
    assert max(copied_width / (right - left), copied_height / (bottom - top)) >= 0.90
    assert copied_width / copied_height == pytest.approx(2, abs=0.00001)
    assert copied_table.top + copied_table.height == copied_bottom
    assert copied_label.left + copied_width / 2 == pytest.approx((left + right) / 2, abs=2)
    assert copied_label.top + copied_height / 2 == pytest.approx((top + bottom) / 2, abs=2)
    for copied in (copied_label, copied_table):
        assert left <= copied.left <= copied.left + copied.width <= right
        assert top - 1 <= copied.top <= copied.top + copied.height <= bottom + 1

    scale = copied_width / label.width
    copied_run = copied_label.text_frame.paragraphs[0].runs[0]
    assert scale > 1
    assert copied_run.font.size.pt == pytest.approx(8 * scale, abs=0.005)
    assert copied_label.line.width == pytest.approx(Pt(2) * scale, abs=1)
    assert copied_label.text_frame.margin_left == pytest.approx(Inches(0.2) * scale, abs=1)
    assert copied_label.text_frame.margin_top == pytest.approx(Inches(0.05) * scale, abs=1)
    copied_cell = copied_table.table.cell(0, 0)
    assert copied_cell.margin_left == pytest.approx(Inches(0.1) * scale, abs=1)
    border_width = int(copied_cell._tc.tcPr.find(qn("a:lnL")).get("w"))
    assert border_width == pytest.approx(Pt(1) * scale, abs=1)
    assert {shape.name for shape in shapes}.isdisjoint(invisible)


@pytest.mark.parametrize("frame_height", [0.48, 5])
def test_preserved_fits_autofit_text_and_keeps_visible_shapes(tmp_path, frame_height, monkeypatch):
    monkeypatch.syspath_prepend(str(CLI.parent))
    from conferir import Theme
    from restyle import text_bounds

    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[1])
    slide.shapes.title.text = "Título original"
    placeholder = slide.placeholders[1]
    placeholder.left, placeholder.top = Inches(4), Inches(3)
    placeholder.width, placeholder.height = Inches(2), Inches(1)
    placeholder.text = "Texto em espaço reservado"
    placeholder.text_frame.auto_size = MSO_AUTO_SIZE.NONE
    oversized = slide.shapes.add_textbox(Inches(4), Inches(2), Inches(6), Inches(frame_height))
    oversized.text_frame.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
    run = oversized.text_frame.paragraphs[0].add_run()
    run.text = "Rótulo"
    run.font.size = Pt(18)
    filled = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4), Inches(3), Inches(1), Inches(1))
    outlined = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(5), Inches(3), Inches(1), Inches(1))
    outlined.fill.background()

    copied = {shape.name: shape for shape in restyle_one(tmp_path, original, "ousado")}
    assert {placeholder.name, oversized.name, filled.name, outlined.name} <= copied.keys()
    label = copied[oversized.name]
    assert label.text == oversized.text
    assert copied[placeholder.name].text == placeholder.text
    assert label.top >= Inches(1.35) - 1
    assert label.top + label.height <= Inches(5.375) + 1
    assert label.height < 0.99 * oversized.height * (copied[filled.name].height / filled.height)
    assert label.text_frame.paragraphs[0].runs[0].font.size > Pt(18)

    target_deck = label.part.package.presentation_part.presentation
    target_theme = Theme(label.part.slide, target_deck)
    for shape in (copied[placeholder.name], label):
        _, _, _, text_bottom = text_bounds(shape, target_theme, target_deck.slide_height)
        assert text_bottom <= Inches(5.375) + 1, shape.name


def test_preserved_excludes_empty_textbox_inside_group(tmp_path):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    group = slide.shapes.add_group_shape()
    group.shapes.add_textbox(0, 0, original.slide_width, original.slide_height)
    visible = group.shapes.add_shape(MSO_SHAPE.OVAL, Inches(4), Inches(3), Inches(1), Inches(1))

    copied = next(shape for shape in restyle_one(tmp_path, original, "ousado") if shape.name == group.name)
    assert [shape.name for shape in copied.shapes] == [visible.name]
    assert copied.height == pytest.approx(Inches(5.375 - 1.35), abs=1)


@pytest.mark.parametrize("mode", ["fixed", "auto", "grouped", "inherited", "tolerated"])
def test_preserved_fits_two_line_label(tmp_path, mode):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    reference = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1), Inches(2), Inches(1), Inches(3))
    fixed = mode in {"fixed", "inherited", "tolerated"}
    label = slide.shapes.add_textbox(Inches(2), Inches(3), Inches(3), Pt(46 if mode == "tolerated" else 42))
    frame = label.text_frame
    frame.margin_top = frame.margin_bottom = 0
    frame.auto_size = MSO_AUTO_SIZE.NONE if fixed else MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
    frame.text = "Rótulo sintético\nSegunda linha"
    for paragraph in frame.paragraphs:
        font = paragraph.font if mode == "inherited" else paragraph.runs[0].font
        font.size = Pt(20)
    if mode == "grouped":
        group = slide.shapes.add_group_shape([label])

    copied = {shape.name: shape for shape in restyle_one(tmp_path, original, "ousado")}
    if mode == "grouped":
        copied_label = copied[group.name].shapes[0]
        scale = 1
    else:
        copied_label = copied[label.name]
        scale = copied[reference.name].height / reference.height
    paragraph = copied_label.text_frame.paragraphs[0]
    size = (paragraph.runs[0].font.size or paragraph.font.size).pt
    assert copied_label.text == label.text
    if mode == "tolerated":
        assert size == pytest.approx(20 * scale, abs=0.005)
        assert copied_label.height < Pt(2 * size * 1.219)
        return
    assert copied_label.height >= Pt(2 * size * 1.219)
    if fixed:
        assert copied_label.height == pytest.approx(label.height * scale, abs=1)
        steps = (round(20 * scale, 2) - size) / 0.5
        assert steps == pytest.approx(round(steps))
        assert steps >= 1
        assert 2 * (size + 0.5) * 1.219 > copied_label.height.pt
    else:
        assert size == pytest.approx(20 * scale, abs=0.005)


@pytest.mark.parametrize("explicit_size", [True, False])
def test_preserved_reserves_height_for_six_autofit_lines(tmp_path, explicit_size):
    original = Presentation()
    slide = original.slides.add_slide(original.slide_layouts[6])
    slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2), Inches(2), Inches(1), Inches(1))
    label = slide.shapes.add_textbox(Inches(2), Inches(4), Inches(5), Inches(3))
    label.text_frame.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
    label.text_frame.word_wrap = False
    for index in range(6):
        paragraph = label.text_frame.add_paragraph() if index else label.text_frame.paragraphs[0]
        run = paragraph.add_run()
        run.text = "Linha de conteúdo"
        if explicit_size:
            paragraph.line_spacing = Pt(24)
            run.font.size = Pt(20)

    copied = next(shape for shape in restyle_one(tmp_path, original, "ousado") if shape.name == label.name)
    paragraphs = copied.text_frame.paragraphs
    font_size = paragraphs[-1].runs[0].font.size or paragraphs[-1].font.size or Pt(18)
    line_height = font_size * (0.968 + 0.251)
    text_height = sum(paragraph.line_spacing or line_height for paragraph in paragraphs[:-1]) + line_height
    estimated_bottom = copied.top + copied.text_frame.margin_top + 1.2 * text_height
    assert estimated_bottom <= Inches(5.375)
