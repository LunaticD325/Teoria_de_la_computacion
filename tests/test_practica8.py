"""Pruebas automatizadas para la Práctica 8: Máquinas de Turing y MTU."""
from pathlib import Path
import pytest

from src.jff_tm_io import load_tm_from_jff
from src.turing import (
    TMTransition,
    TuringMachine,
    encode_tm_for_universal,
    run_universal_tm,
)


def _make_0n1n_tm() -> TuringMachine:
    rules = [
        "q0, 0 > q1, X, R",
        "q0, Y > q3, Y, R",
        "q1, 0 > q1, 0, R",
        "q1, Y > q1, Y, R",
        "q1, 1 > q2, Y, L",
        "q2, 0 > q2, 0, L",
        "q2, Y > q2, Y, L",
        "q2, X > q0, X, R",
        "q3, Y > q3, Y, R",
        "q3, B > q4, B, R",
    ]
    return TuringMachine(
        states=["q0", "q1", "q2", "q3", "q4"],
        input_alphabet=["0", "1"],
        tape_alphabet=["0", "1", "X", "Y", "B"],
        transitions=[TuringMachine.parse_transition_line(r, "B") for r in rules],
        initial_state="q0",
        blank_symbol="B",
        accept_states=["q4"],
    )


def test_validacion_transiciones_y_alfabetos():
    # Blanco en Sigma debe fallar
    with pytest.raises(ValueError):
        TuringMachine(["q0"], ["0", "B"], ["0", "B"], [], "q0", "B", [])

    # Transición duplicada (no determinismo) debe fallar
    t1 = TMTransition("q0", "0", "q0", "0", "R")
    t2 = TMTransition("q0", "0", "q1", "1", "L")
    with pytest.raises(ValueError):
        TuringMachine(["q0", "q1"], ["0"], ["0", "1", "B"], [t1, t2], "q0", "B", ["q1"])

    # Símbolo fuera de Gamma debe fallar
    bad = TMTransition("q0", "Z", "q1", "0", "R")
    with pytest.raises(ValueError):
        TuringMachine(["q0", "q1"], ["0"], ["0", "B"], [bad], "q0", "B", ["q1"])


def test_reconocimiento_0n1n_y_descripciones_instantaneas():
    tm = _make_0n1n_tm()
    assert tm.run("01").status == "acepta"
    res = tm.run("0011")
    assert res.status == "acepta"
    assert res.snapshots[0].id_str == "q00011"
    assert tm.run("").status == "rechaza"
    assert tm.run("001").status == "rechaza"
    assert tm.run("0101").status == "rechaza"


def test_crecimiento_cinta_ambos_lados():
    # Mueve a la izquierda dos veces (índices -1, -2) y luego 4 veces a la derecha
    rules = [
        "q0, a > q1, A, L",
        "q1, B > q2, L, L",
        "q2, B > q3, M, R",
        "q3, L > q3, L, R",
        "q3, A > q3, A, R",
        "q3, B > q4, Z, R",
    ]
    tm = TuringMachine(
        states=["q0", "q1", "q2", "q3", "q4"],
        input_alphabet=["a"],
        tape_alphabet=["a", "A", "L", "M", "Z", "B"],
        transitions=[TuringMachine.parse_transition_line(r, "B") for r in rules],
        initial_state="q0",
        blank_symbol="B",
        accept_states=["q4"],
    )
    res = tm.run("a")
    assert res.status == "acepta"
    assert res.final_tape == "MLAZ"
    assert min(res.snapshots[-1].tape.keys()) <= -2


def test_bucle_infinito_devuelve_inconcluso():
    # Máquina que se desplaza indefinidamente a la derecha sobre blancos
    rules = ["q0, B > q0, B, R", "q0, 1 > q0, 1, R"]
    tm = TuringMachine(
        states=["q0", "qf"],
        input_alphabet=["1"],
        tape_alphabet=["1", "B"],
        transitions=[TuringMachine.parse_transition_line(r, "B") for r in rules],
        initial_state="q0",
        blank_symbol="B",
        accept_states=["qf"],
    )
    res = tm.run("1", max_steps=40)
    assert res.status == "inconcluso"
    assert res.steps == 40


def test_importacion_jff_turing(tmp_path: Path):
    jff_xml = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<structure>
  <type>turing</type>
  <automaton>
    <state id="0" name="q0"><initial/></state>
    <state id="1" name="q1"><final/></state>
    <transition>
      <from>0</from><to>1</to>
      <read>a</read><write>b</write><move>R</move>
    </transition>
  </automaton>
</structure>"""
    jff_file = tmp_path / "sample_tm.jff"
    jff_file.write_text(jff_xml, encoding="utf-8")
    tm = load_tm_from_jff(jff_file)
    res = tm.run("a")
    assert res.status == "acepta"
    assert res.final_tape == "b"


def test_maquina_turing_universal_puntaje_adicional():
    tm = _make_0n1n_tm()
    encoded_ok = encode_tm_for_universal(tm, "0011")
    encoded_no = encode_tm_for_universal(tm, "001")
    assert run_universal_tm(encoded_ok).status == "acepta"
    assert run_universal_tm(encoded_no).status == "rechaza"


def test_ejercicios_lista7_jff():
    base = Path("maquinas/practica8")

    # 393: misma cantidad de 0s y 1s
    tm393 = load_tm_from_jff(base / "ej393.jff")
    for ok in ["", "01", "10", "0110", "001110"]:
        assert tm393.run(ok).status == "acepta"
    for bad in ["0", "1", "001", "1101", "00011"]:
        assert tm393.run(bad).status == "rechaza"

    # 394: n 0s y n+1 1s
    tm394 = load_tm_from_jff(base / "ej394.jff")
    for ok in ["1", "011", "101", "110", "00111"]:
        assert tm394.run(ok).status == "acepta"
    for bad in ["", "0", "0110", "0011", "111"]:
        assert tm394.run(bad).status == "rechaza"

    # 395: a^n b^n c^n
    tm395 = load_tm_from_jff(base / "ej395.jff")
    for ok in ["", "abc", "aabbcc", "aaabbbccc"]:
        assert tm395.run(ok).status == "acepta"
    for bad in ["a", "ab", "aabc", "abbcc", "acb"]:
        assert tm395.run(bad).status == "rechaza"

    # 396: n + 100_2
    tm396 = load_tm_from_jff(base / "ej396.jff")
    r396 = tm396.run("11")
    assert r396.status == "acepta" and r396.final_tape == "111"

    # 397: n + 11_2
    tm397 = load_tm_from_jff(base / "ej397.jff")
    r397 = tm397.run("101")
    assert r397.status == "acepta" and r397.final_tape == "1000"

    # 398: w -> w w^R
    tm398 = load_tm_from_jff(base / "ej398.jff")
    r398 = tm398.run("01")
    assert r398.status == "acepta" and r398.final_tape == "0110"

    # 399: unario a binario
    tm399 = load_tm_from_jff(base / "ej399.jff")
    r399 = tm399.run("111")
    assert r399.status == "acepta" and r399.final_tape == "11"

    # 400: invertir w -> w^R
    tm400 = load_tm_from_jff(base / "ej400.jff")
    r400 = tm400.run("ab")
    assert r400.status == "acepta" and r400.final_tape == "ba"

    # 401: n mod 3
    tm401 = load_tm_from_jff(base / "ej401.jff")
    assert tm401.run("11111").final_tape == "2"
    assert tm401.run("111").final_tape == "0"

    # 402 y 403: generadoras (no se detienen -> inconcluso)
    tm402 = load_tm_from_jff(base / "ej402.jff")
    r402 = tm402.run("", max_steps=105)
    assert r402.status == "inconcluso" and "aa#aaaa#aaaaaa#" in r402.final_tape

    tm403 = load_tm_from_jff(base / "ej403.jff")
    r403 = tm403.run("", max_steps=170)
    assert r403.status == "inconcluso" and "#0#1#00#01#10#11#000#" in r403.final_tape

    # 404: 1s en posición impar a 0
    tm404 = load_tm_from_jff(base / "ej404.jff")
    assert tm404.run("1101").final_tape == "0100"
    assert tm404.run("111111").final_tape == "010101"

    # 405: suma unaria
    tm405 = load_tm_from_jff(base / "ej405.jff")
    assert tm405.run("11+1").final_tape == "111"
    assert tm405.run("111").status == "rechaza"

    # 406: paréntesis balanceados
    tm406 = load_tm_from_jff(base / "ej406.jff")
    for ok in ["", "()", "(())", "()((()))"]:
        assert tm406.run(ok).status == "acepta"
    for bad in ["(", ")", "(()", "())(", "())()"]:
        assert tm406.run(bad).status == "rechaza"
