import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

"""Pruebas automatizadas de verificación de modelos de la Práctica 10."""
from src.turing import TMTransition, TuringMachine


def _build_m1_0n1n_decider() -> TuringMachine:
    return TuringMachine(
        states=["q0", "q1", "q2", "q3", "qf"],
        input_alphabet=["0", "1"],
        tape_alphabet=["0", "1", "X", "Y", "B"],
        transitions=[
            TMTransition("q0", "0", "q1", "X", "R"),
            TMTransition("q0", "Y", "q3", "Y", "R"),
            TMTransition("q0", "B", "qf", "B", "S"),
            TMTransition("q1", "0", "q1", "0", "R"),
            TMTransition("q1", "Y", "q1", "Y", "R"),
            TMTransition("q1", "1", "q2", "Y", "L"),
            TMTransition("q2", "0", "q2", "0", "L"),
            TMTransition("q2", "Y", "q2", "Y", "L"),
            TMTransition("q2", "X", "q0", "X", "R"),
            TMTransition("q3", "Y", "q3", "Y", "R"),
            TMTransition("q3", "B", "qf", "B", "S"),
        ],
        initial_state="q0",
        blank_symbol="B",
        accept_states=["qf"],
        allow_stay=True,
    )


def _build_m1_0n1n_recognizer_loop() -> TuringMachine:
    dec = _build_m1_0n1n_decider()
    transitions = list(dec.transitions) + [
        TMTransition("q0", "1", "qloop", "1", "R"),
        TMTransition("q1", "B", "qloop", "B", "R"),
        TMTransition("q3", "1", "qloop", "1", "R"),
        TMTransition("qloop", "B", "qloop", "B", "R"),
    ]
    return TuringMachine(
        states=dec.states + ["qloop"],
        input_alphabet=dec.input_alphabet,
        tape_alphabet=dec.tape_alphabet,
        transitions=transitions,
        initial_state="q0",
        blank_symbol="B",
        accept_states=["qf"],
        allow_stay=True,
    )


def _build_m2_anbncn_decider() -> TuringMachine:
    return TuringMachine(
        states=["q0", "q1", "q2", "q3", "q4", "qf"],
        input_alphabet=["a", "b", "c"],
        tape_alphabet=["a", "b", "c", "X", "Y", "Z", "B"],
        transitions=[
            TMTransition("q0", "a", "q1", "X", "R"),
            TMTransition("q0", "Y", "q4", "Y", "R"),
            TMTransition("q0", "B", "qf", "B", "S"),
            TMTransition("q1", "a", "q1", "a", "R"),
            TMTransition("q1", "Y", "q1", "Y", "R"),
            TMTransition("q1", "b", "q2", "Y", "R"),
            TMTransition("q2", "b", "q2", "b", "R"),
            TMTransition("q2", "Z", "q2", "Z", "R"),
            TMTransition("q2", "c", "q3", "Z", "L"),
            TMTransition("q3", "a", "q3", "a", "L"),
            TMTransition("q3", "b", "q3", "b", "L"),
            TMTransition("q3", "Y", "q3", "Y", "L"),
            TMTransition("q3", "Z", "q3", "Z", "L"),
            TMTransition("q3", "X", "q0", "X", "R"),
            TMTransition("q4", "Y", "q4", "Y", "R"),
            TMTransition("q4", "Z", "q4", "Z", "R"),
            TMTransition("q4", "B", "qf", "B", "S"),
        ],
        initial_state="q0",
        blank_symbol="B",
        accept_states=["qf"],
        allow_stay=True,
    )


def _build_m2_anbncn_recognizer_loop() -> TuringMachine:
    dec = _build_m2_anbncn_decider()
    transitions = list(dec.transitions) + [
        TMTransition("q0", "b", "qloop", "b", "R"),
        TMTransition("q1", "c", "qloop", "c", "R"),
    ] + [TMTransition("qloop", sym, "qloop", sym, "R") for sym in dec.tape_alphabet]
    return TuringMachine(
        states=dec.states + ["qloop"],
        input_alphabet=dec.input_alphabet,
        tape_alphabet=dec.tape_alphabet,
        transitions=transitions,
        initial_state="q0",
        blank_symbol="B",
        accept_states=["qf"],
        allow_stay=True,
    )


def test_ejercicio1_decisores_y_variantes_loop():
    m1 = _build_m1_0n1n_decider()
    for w in ["", "01", "0011", "000111", "00001111"]:
        assert m1.run(w).status == "acepta"
    for w in ["0", "1", "10", "001", "011"]:
        assert m1.run(w).status == "rechaza"

    m1_loop = _build_m1_0n1n_recognizer_loop()
    assert m1_loop.run("0011").status == "acepta"
    assert m1_loop.run("001", max_steps=60).status == "inconcluso"

    m2 = _build_m2_anbncn_decider()
    for w in ["", "abc", "aabbcc", "aaabbbccc", "aaaabbbbcccc"]:
        assert m2.run(w).status == "acepta"
    for w in ["a", "ab", "aabc", "abbcc", "acb"]:
        assert m2.run(w).status == "rechaza"

    m2_loop = _build_m2_anbncn_recognizer_loop()
    assert m2_loop.run("abc").status == "acepta"
    assert m2_loop.run("acb", max_steps=60).status == "inconcluso"


def test_ejercicio2_afd_jarrones_3_5_a_4():
    def simular_jarrones(acciones: list[str]) -> tuple[int, int]:
        x, y = 0, 0
        for op in acciones:
            if op == "L1":
                x = 3
            elif op == "L2":
                y = 5
            elif op == "V1":
                x = 0
            elif op == "V2":
                y = 0
            elif op == "T12":
                d = min(x, 5 - y)
                x -= d
                y += d
            elif op == "T21":
                d = min(y, 3 - x)
                y -= d
                x += d
        return x, y

    solucion = ["L2", "T21", "V1", "T21", "L2", "T21"]
    estado_final = simular_jarrones(solucion)
    assert estado_final == (3, 4) and 4 in estado_final
