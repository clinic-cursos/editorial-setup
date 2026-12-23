import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest
from pptx import Presentation

SKILL = Path(__file__).resolve().parent.parent / "skills" / "aulas"
EXAMPLE = SKILL / "references" / "exemplo_roteiro.json"


def generate(tmp_path, spec):
    roteiro = tmp_path / "roteiro.json"
    roteiro.write_text(json.dumps(spec), encoding="utf-8")
    out = tmp_path / "aula.pptx"
    result = subprocess.run(
        [sys.executable, str(SKILL / "scripts" / "aulas.py"), "gerar", str(roteiro), str(out), "--sem-conferir"],
        capture_output=True, text=True,
    )
    return result, out


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_generate_formats_numeric_expressions_with_supported_glyphs(tmp_path, style):
    topics = [
        "Dose (0,1-0,2 mL) ou (~ 3000 UI / indivíduo)",
        "≈ 2 ml; < 3 U; > 4 SU; ± 5 G",
        "6 mm; 7 cm; 8 mg; 9 %; 10 h; 11 PT",
        "12 **mL**, 13 um e 14 minutos; 15 - 16 mg",
        "Faixa de 17\u201118 mg",
    ]
    result, out = generate(tmp_path, {"estilo": style, "avulso": True, "slides": [
        {"tipo": "texto_imagem", "titulo": "Medidas", "topicos": topics},
    ]})
    assert result.returncode == 0, result.stderr
    with ZipFile(out) as deck:
        for name in deck.namelist():
            if name.endswith(".xml"):
                assert "\u2011".encode() not in deck.read(name), name
    slide = Presentation(out).slides[0]
    texts = {shape.text for shape in slide.shapes if shape.has_text_frame}
    assert {
        "Dose (0,1-0,2\u00a0mL) ou (~\u00a03000\u00a0UI / indivíduo)",
        "≈\u00a02\u00a0ml; <\u00a03\u00a0U; >\u00a04\u00a0SU; ±\u00a05\u00a0G",
        "6\u00a0mm; 7\u00a0cm; 8\u00a0mg; 9\u00a0%; 10\u00a0h; 11\u00a0PT",
        "12\u00a0mL, 13 um e 14 minutos; 15\u00a0-\u00a016\u00a0mg",
        "Faixa de 17-18\u00a0mg",
    } <= texts


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_generate_keeps_literal_bold_markers(tmp_path, style):
    result, out = generate(tmp_path, {"estilo": style, "avulso": True, "slides": [
        {"tipo": "texto_imagem", "titulo": "Anotações", "topicos": [
            r"**Destaque** e (correção)** com \*\* literal",
            "**Abertura sem par",
            r"**Com \*\* dentro**",
            r"\*\***Junto**",
        ]},
        {"tipo": "sumario", "info": r"**Horário** e (correção)** com \*\* literal"},
    ]})
    assert result.returncode == 0, result.stderr
    body, summary = Presentation(out).slides
    for slide, prefix in ((body, "Destaque"), (summary, "Horário")):
        shape = next(shape for shape in slide.shapes if shape.has_text_frame and shape.text.startswith(prefix))
        assert shape.text == f"{prefix} e (correção)** com ** literal"
        runs = shape.text_frame.paragraphs[0].runs
        assert runs[0].text == prefix and runs[0].font.bold
        if slide is body or style == "ousado":
            assert not runs[1].font.bold
    body_texts = {shape.text for shape in body.shapes if shape.has_text_frame}
    assert {"**Abertura sem par", "Com ** dentro"} <= body_texts
    adjacent = next(shape for shape in body.shapes if shape.has_text_frame and shape.text.endswith("Junto"))
    assert adjacent.text == "**Junto"
    assert [run.text for run in adjacent.text_frame.paragraphs[0].runs if run.font.bold] == ["Junto"]


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_direct_script_warns_only_when_ignoring_style(tmp_path, style):
    script = tmp_path / "roteiro.json"
    script.write_text(json.dumps({"estilo": style, "slides": [{"tipo": "encerramento"}]}), encoding="utf-8")
    out = tmp_path / "aula.pptx"
    result = subprocess.run(
        [sys.executable, str(SKILL / "scripts" / "clinic_deck.py"), str(script), str(out)],
        capture_output=True, text=True, check=True,
    )
    assert out.exists()
    assert ("aulas.py gerar" in result.stderr) == (style == "ousado")


@pytest.mark.parametrize("style", ["padrao", "ousado"])
@pytest.mark.parametrize("kinds,violations", [
    ("capa sumario encerramento", [(3, "modulo")]),
    ("sumario modulo texto_imagem encerramento", [(1, "capa"), (2, "sumario")]),
    ("capa sumario texto_imagem modulo encerramento", [(3, "modulo")]),
    ("capa sumario modulo custos precificacao texto_imagem encerramento", [(4, "custos"), (5, "precificacao")]),
    ("capa sumario modulo frase frase frase encerramento", [(6, "frase")]),
    ("capa sumario modulo referencias texto_imagem encerramento", [(4, "referencias")]),
    ("capa sumario modulo custos precificacao referencias encerramento", [(6, "referencias")]),
    ("capa sumario modulo precificacao custos encerramento", [(5, "custos")]),
    ("capa sumario modulo continue_evolucao parceria encerramento", [(5, "parceria")]),
    ("capa sumario modulo precificacao parceria encerramento", [(6, "custos"), (6, "continue_evolucao")]),
    ("capa sumario modulo encerramento texto_imagem", [(5, "encerramento")]),
    ("capa sumario modulo", [(4, "encerramento")]),
])
def test_generate_rejects_invalid_lesson_structure(tmp_path, style, kinds, violations):
    result, out = generate(tmp_path, {"estilo": style, "slides": [{"tipo": kind} for kind in kinds.split()]})
    assert result.returncode == 2, result.stdout + result.stderr
    errors = result.stderr.splitlines()
    for index, rule in violations:
        assert any(f"slide {index}:" in line and rule in line for line in errors), result.stderr
    assert not out.exists()
    assert not out.with_name("aula - prompts de imagem.md").exists()


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_generate_accepts_declared_final_block(tmp_path, style):
    kinds = "capa sumario modulo texto_imagem referencias custos precificacao parceria continue_evolucao encerramento"
    slides = [{"tipo": kind} for kind in kinds.split()]
    result, out = generate(tmp_path, {"estilo": style, "slides": slides})
    assert result.returncode == 0, result.stderr
    assert len(Presentation(out).slides) == len(slides)


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_generate_numbers_modules_by_position(tmp_path, style):
    result, out = generate(tmp_path, {"estilo": style, "parcerias": False, "precificacao": False, "slides": [
        {"tipo": "capa"}, {"tipo": "sumario"}, {"tipo": "modulo", "numero": "07"},
        {"tipo": "texto_imagem"}, {"tipo": "modulo"}, {"tipo": "texto_imagem"},
        {"tipo": "modulo", "numero": 3}, {"tipo": "texto_imagem"}, {"tipo": "encerramento"},
    ]})
    assert result.returncode == 0, result.stderr
    warnings = result.stderr.splitlines()
    assert len(warnings) == 1
    assert all(value in warnings[0] for value in ("Aviso", "slide 3:", "07", "01"))
    slides = Presentation(out).slides
    for index, expected in [(2, "01"), (4, "02"), (6, "03")]:
        assert expected in [shape.text for shape in slides[index].shapes if shape.has_text_frame]


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_generate_keeps_declared_module_number_in_selection(tmp_path, style):
    result, out = generate(tmp_path, {"estilo": style, "avulso": True, "slides": [
        {"tipo": "modulo", "numero": 5, "titulo": "Técnica"},
    ]})
    assert result.returncode == 0, result.stderr
    slide, = Presentation(out).slides
    assert "05" in [shape.text for shape in slide.shapes if shape.has_text_frame]
    assert "substituído" not in result.stderr


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_generate_warns_when_module_number_is_missing_in_selection(tmp_path, style):
    result, out = generate(tmp_path, {"estilo": style, "avulso": True, "slides": [
        {"tipo": "modulo", "numero": "07"}, {"tipo": "texto_imagem"}, {"tipo": "modulo"},
    ]})
    assert result.returncode == 0, result.stderr
    slides = Presentation(out).slides
    for index, expected in [(0, "07"), (2, "02")]:
        assert expected in [shape.text for shape in slides[index].shapes if shape.has_text_frame]
    warning, = result.stderr.splitlines()
    assert all(value in warning for value in ("Aviso", "slide 3:", "ausente", "02"))


def build(tmp_path, spec, name="aula"):
    roteiro = tmp_path / "roteiro.json"
    roteiro.write_text(json.dumps(spec), encoding="utf-8")
    out = tmp_path / f"{name}.pptx"
    subprocess.run([sys.executable, str(SKILL / "scripts" / "clinic_deck.py"), str(roteiro), str(out)],
                   check=True, capture_output=True)
    return out, [s["tipo"] for s in spec["slides"]]


def test_example_script_builds_pptx(tmp_path):
    spec = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    out, tipos = build(tmp_path, spec)
    slides = Presentation(str(out)).slides
    assert len(tipos) == 15 and len(slides) == 20  # 15 from the roteiro + 2 pricing + 3 partnership
    first_text = [next(sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.text_frame.text) for s in slides]
    # automatic slides sit right before the closing one, in this order
    assert [x.split("\n")[0] for x in first_text[14:]] == [
        "PRECIFICAÇÃO", "PRECIFICAÇÃO", "CLINIC CURSOS   ×   GALDERMA",
        "CLINIC CURSOS   ×   ILIKIA", "CONTINUE SUA", "Obrigado!"]
    # the two pricing slides share a header, so tell them apart by title
    titles = [[sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.text_frame.text][1] for s in slides]
    assert titles[14:16] == ["Como compor seu preço", "Aumente seu lucro com técnicas de venda"]
    assert all("Claude" not in note.text for slide in slides for note in slide.notes_slide.notes_text_frame.paragraphs)


def test_prompts_markdown_written(tmp_path):
    spec = {"titulo": "T", "slides": [{"tipo": "texto_imagem", "titulo": "X", "topicos": ["a"],
                                       "prompt_imagem": "cena de teste"}]}
    out, _ = build(tmp_path, spec)
    md = out.with_name(out.stem + " - prompts de imagem.md")
    assert "cena de teste" in md.read_text(encoding="utf-8")


def test_partnership_slides_inserted_by_default(tmp_path):
    spec = {"titulo": "T", "slides": [{"tipo": "capa", "titulo": "T", "curso": "C"}, {"tipo": "encerramento"}]}
    with_default, _ = build(tmp_path, spec, "padrao")
    spec["parcerias"] = False
    without, _ = build(tmp_path, spec, "sem")
    assert len(Presentation(str(with_default)).slides) - len(Presentation(str(without)).slides) == 3


def test_partnerships_can_be_disabled(tmp_path):
    spec = {"titulo": "T", "parcerias": False, "precificacao": False,
            "slides": [{"tipo": "capa", "titulo": "T", "curso": "C"}, {"tipo": "encerramento"}]}
    out, tipos = build(tmp_path, spec)
    assert len(Presentation(str(out)).slides) == len(tipos)


def test_custom_pricing_keeps_the_cost_slide_when_declared(tmp_path):
    spec = {"titulo": "T", "slides": [
        {"tipo": "custos"},
        {"tipo": "precificacao", "procedimentos": [{"nome": "Fios", "estrategia": "Upsell", "produto": 40,
                                                   "preco": 150, "custo_fixo": 10, "insumos": 5},
                                                  {"nome": "Malha", "estrategia": "Cross-sell", "produto": 40,
                                                   "preco": 200, "custo_fixo": 10, "insumos": 5}]},
        {"tipo": "encerramento"}]}
    out, _ = build(tmp_path, spec)
    slides = list(Presentation(str(out)).slides)

    def texts(s):
        found = [sh.text_frame.text for sh in s.shapes if sh.has_text_frame]
        for sh in s.shapes:
            if sh.has_table:
                found += [c.text for r in sh.table.rows for c in r.cells]
        return found

    assert "Como compor seu preço" in texts(slides[0])
    assert "Aumente seu lucro com técnicas de venda" in texts(slides[1])
    assert any("R$ 150" in x for x in texts(slides[1]))

    # Rule (SKILL.md): lucro = preco - produto - custo fixo - insumos - 3% - 8% do preco, whole reais.
    table = next(sh.table for sh in slides[1].shapes if sh.has_table)
    col = lambda j: [table.cell(i, j).text for i in range(1, 8)]
    # R$ 200: taxa 6, imposto 16, lucro 200 - 40 - 10 - 5 - 6 - 16 = 123
    assert col(2) == ["R$ 40", "R$ 10", "R$ 5", "R$ 6", "R$ 16", "R$ 200", "R$ 123"]
    # R$ 150: imposto 12 (8%); the 3% fee is R$ 4,50, a half-real, so taxa and lucro are left out of the exact check
    assert [col(1)[i] for i in (0, 1, 2, 4, 5)] == ["R$ 40", "R$ 10", "R$ 5", "R$ 12", "R$ 150"]


@pytest.mark.parametrize("style", ["padrao", "ousado"])
def test_pricing_row_labels_preserve_parentheses_and_calculations(tmp_path, style):
    result, out = generate(tmp_path, {"estilo": style, "avulso": True, "slides": [{
        "tipo": "precificacao",
        "rotulos": {"produto": "Material (por unidade)", "lucro": "Lucro (líquido)"},
        "taxa_pct": 4, "imposto_pct": 9,
        "procedimentos": [{"nome": "Exemplo", "produto": 40, "preco": 200, "custo_fixo": 10, "insumos": 5}],
    }]})
    assert result.returncode == 0, result.stderr
    table = next(sh.table for sh in Presentation(out).slides[0].shapes if sh.has_table)
    assert [row.cells[0].text for row in table.rows] == [
        "Procedimento", "Material (por unidade)", "Custo fixo por hora", "Insumos",
        "Custo financeiro (4% maquininha)", "Imposto (9% Simples Nacional)",
        "Preço médio em clínicas", "Lucro (líquido)",
    ]
    assert [table.cell(i, 1).text for i in range(1, 8)] == [
        "R$ 40", "R$ 10", "R$ 5", "R$ 8", "R$ 18", "R$ 200", "R$ 119",
    ]


def test_pricing_row_labels_cover_all_keys_in_table_order(tmp_path):
    keys = ["produto", "custo_fixo", "insumos", "taxa", "imposto", "preco", "lucro"]
    labels = {key: f"Linha ({key})" for key in reversed(keys)}
    result, out = generate(tmp_path, {"avulso": True, "slides": [{"tipo": "precificacao", "rotulos": labels}]})
    assert result.returncode == 0, result.stderr
    table = next(sh.table for sh in Presentation(out).slides[0].shapes if sh.has_table)
    assert [table.cell(i, 0).text for i in range(1, 8)] == [labels[key] for key in keys]


@pytest.mark.parametrize("labels", [None, [], {"invalido": "Outro"}, {"preco": 42}, {"taxa": "  "}])
def test_pricing_rejects_invalid_row_labels(tmp_path, labels):
    result, out = generate(tmp_path, {"avulso": True, "slides": [{"tipo": "precificacao", "rotulos": labels}]})
    assert result.returncode == 2
    assert "rotulos" in result.stderr and "Traceback" not in result.stderr
    assert not out.exists()


def test_profit_is_pending_when_a_cost_is_missing(tmp_path):
    spec = {"titulo": "T", "slides": [
        {"tipo": "custos"}, {"tipo": "precificacao", "procedimentos": [{"nome": "Fios", "preco": 200}]},
        {"tipo": "encerramento"}]}
    out, _ = build(tmp_path, spec)
    table = next(sh.table for sh in list(Presentation(str(out)).slides)[1].shapes if sh.has_table)
    col = [table.cell(i, 1).text for i in range(1, 8)]
    assert col[:3] == ["R$ —"] * 3  # produto, custo fixo, insumos pending
    assert col[6] == "R$ —"  # profit must not count missing costs as zero
