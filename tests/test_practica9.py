"""Pruebas automatizadas para la Práctica 9: MTU, decodificación y 18 casos del Ejercicio 2."""
from pathlib import Path
import pytest

from src.jff_tm_io import load_multitape_tm_from_jff, load_tm_from_jff
from src.universal_tm import (
    EncodingFormatError,
    decode_tm_binary,
    encode_tm_binary,
    simulate_utm_3tapes,
)


def test_importar_mtu_multicinta_jff():
    mtu_path = Path("maquinas/practica9/mtu_universal_3cintas.jff")
    mtu = load_multitape_tm_from_jff(mtu_path)
    assert mtu.num_tapes == 3
    assert mtu.initial_state == "q0_init"
    assert "q5_accept" in mtu.accept_states


def test_rechazo_codificaciones_mal_formadas():
    # Cadena vacía
    with pytest.raises(EncodingFormatError):
        decode_tm_binary("")

    # Símbolo no binario en el cuerpo
    with pytest.raises(EncodingFormatError) as exc_char:
        decode_tm_binary("[B,0,1]101011010001010101010001")
    assert "posición" in str(exc_char.value)

    # Faltan separadores '000'
    with pytest.raises(EncodingFormatError):
        decode_tm_binary("[B,0,1]10101101")

    # Movimiento inválido (1111 no es L=1, R=11, S=111)
    with pytest.raises(EncodingFormatError):
        decode_tm_binary("[B,0,1]10101100001010101011110001")

    # Estado fuera de rango
    with pytest.raises(EncodingFormatError):
        decode_tm_binary("[B,0,1]10101100001110101010110001")


def test_18_casos_ejercicio2_mtu_vs_directa():
    base = Path("maquinas/practica9")
    suite = [
        ("mt1_regular_0star1star.jff", ["", "0011", "111"], ["10", "010", "00110"]),
        ("mt2_palindromos.jff", ["", "101", "0110"], ["01", "100", "0111"]),
        ("mt3_suma_unaria.jff", ["1+1=11", "11+1=111", "1+11=111"], ["1+1=1", "11+", "1+1=111"]),
    ]

    total_ejecutados = 0
    for jff_name, aceptadas, rechazadas in suite:
        tm_orig = load_tm_from_jff(base / jff_name)

        for w in aceptadas:
            enc = encode_tm_binary(tm_orig, w)
            tm_dec, w_dec, _ = decode_tm_binary(enc)
            assert w_dec == w
            assert len(tm_dec.transitions) == len(tm_orig.transitions)
            direct_res, utm_res = simulate_utm_3tapes(enc, max_steps=1000)
            assert direct_res.status == "acepta"
            assert utm_res.status == "acepta"
            total_ejecutados += 1

        for w in rechazadas:
            enc = encode_tm_binary(tm_orig, w)
            tm_dec, w_dec, _ = decode_tm_binary(enc)
            assert w_dec == w
            direct_res, utm_res = simulate_utm_3tapes(enc, max_steps=1000)
            assert direct_res.status == "rechaza"
            assert utm_res.status == "rechaza"
            total_ejecutados += 1

    assert total_ejecutados == 18


def test_mtu_limite_pasos_inconcluso():
    from src.turing import TMTransition, TuringMachine

    loop_tm = TuringMachine(
        states=["q0", "q1"],
        input_alphabet=["1"],
        tape_alphabet=["1", "B"],
        transitions=[TMTransition("q0", "1", "q0", "1", "R"), TMTransition("q0", "B", "q0", "B", "R")],
        initial_state="q0",
        blank_symbol="B",
        accept_states=["q1"],
    )
    enc = encode_tm_binary(loop_tm, "1")
    direct_res, utm_res = simulate_utm_3tapes(enc, max_steps=35)
    assert direct_res.status == "inconcluso"
    assert utm_res.status == "inconcluso"
