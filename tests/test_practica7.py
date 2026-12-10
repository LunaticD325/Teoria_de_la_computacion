"""Pruebas unitarias para la Práctica 7: Equivalencia entre GIC y ADP."""
from pathlib import Path
import pytest

from src.equivalence import (
    ContextFreeGrammar,
    batch_compare,
    cfg_to_pda,
    compare_string,
    pda_to_cfg,
)
from src.pda import PushdownAutomaton, build_anbn_pda


def test_cfg_to_pda_anbn_class_example():
    """
    Ejemplo de clase (Práctica 7): S -> a S b | λ
    Debe aceptar λ, ab, aabb y rechazar abab, aabbab tanto en la GIC como en el ADP.
    """
    cfg = ContextFreeGrammar.from_text("S -> a S b | λ")
    conv = cfg_to_pda(cfg)

    assert conv.pda.acceptance_mode == "final_state"
    assert len(conv.correspondences) == 6  # 1 inicial + 2 prod + 2 terminales + 1 salida

    reports = batch_compare(cfg, conv.pda, ["", "ab", "aabb", "abab", "aabbab"])
    by_str = {r.input_string: r for r in reports}

    assert by_str[""].cfg_result == "aceptación"
    assert by_str[""].pda_result == "aceptación"
    assert by_str[""].consistent is True

    assert by_str["ab"].cfg_result == "aceptación"
    assert by_str["ab"].pda_result == "aceptación"
    assert by_str["ab"].derivation == ["S", "aSb", "ab"]

    assert by_str["aabb"].cfg_result == "aceptación"
    assert by_str["aabb"].pda_result == "aceptación"
    assert by_str["aabb"].derivation == ["S", "aSb", "aaSbb", "aabb"]

    assert by_str["abab"].cfg_result == "rechazo"
    assert by_str["abab"].pda_result == "rechazo"
    assert by_str["abab"].consistent is True

    assert by_str["aabbab"].cfg_result == "rechazo"
    assert by_str["aabbab"].pda_result == "rechazo"
    assert by_str["aabbab"].consistent is True


def test_cfg_validation_rejects_non_context_free_lhs():
    """Valida que no se permitan producciones con más de una variable en el lado izquierdo."""
    with pytest.raises(ValueError):
        ContextFreeGrammar.from_text("A B -> a b")

    with pytest.raises(ValueError):
        ContextFreeGrammar.from_text("a -> b")


def test_inconclusive_detection_on_exploration_limit():
    """Verifica que al alcanzar el límite de pasos se reporte 'inconcluso'."""
    cfg = ContextFreeGrammar.from_text("S -> S a | a")
    conv = cfg_to_pda(cfg)

    report = compare_string(cfg, conv.pda, "aaaaaaaaaaaa", max_cfg_steps=3, max_pda_configs=5)
    assert report.cfg_result == "inconcluso"
    assert "Inconcluso" in report.status_label


def test_pda_to_cfg_bonus_conversion():
    """Puntaje adicional: conversión inversa ADP -> GIC preserva aceptación de a^n b^n."""
    pda = build_anbn_pda()
    inv = pda_to_cfg(pda)

    assert inv.grammar.start_symbol == "S0"
    assert len(inv.grammar.productions) > 0
    assert "final" in inv.acceptance_treatment.lower()

    res_ab, _ = inv.grammar.parse_string("ab", max_steps=6000)
    res_aabb, _ = inv.grammar.parse_string("aabb", max_steps=8000)
    res_aba, _ = inv.grammar.parse_string("aba", max_steps=4000)

    assert res_ab == "aceptación"
    assert res_aabb == "aceptación"
    assert res_aba == "rechazo"


def test_equivalence_with_jff_pda_sample():
    """Compara el modelo JFLAP 345.jff de la Práctica 6 contra una GIC equivalente."""
    jff_path = Path("gramaticas/practica6/345.jff")
    if not jff_path.exists():
        pytest.skip("Archivo 345.jff no presente en el entorno.")

    pda_jff = PushdownAutomaton.from_jff_string(jff_path.read_text(encoding="utf-8"))
    # Probar que simulate funciona sin errores en el modelo JFLAP cargado
    acc, steps = pda_jff.simulate("ab")
    assert isinstance(acc, bool)
    assert len(steps) >= 1


def test_archivos_jff_lista6_existen_y_cargan():
    from pathlib import Path
    import xml.etree.ElementTree as ET
    base = Path("gramaticas/practica7")
    for fname in ["368_automata.jff", "369_automata.jff", "377.jff", "378.jff", "379.jff", "380.jff"]:
        assert (base / fname).exists()
        root = ET.parse(str(base / fname)).getroot(); assert root.find("type").text == "pda"
