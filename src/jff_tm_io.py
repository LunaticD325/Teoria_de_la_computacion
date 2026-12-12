"""Importación y exportación de Máquinas de Turing en formato JFLAP (.jff)."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import List, Set

from src.turing import TMTransition, TuringMachine


def load_tm_from_jff(file_path: str | Path, blank_symbol: str = "B", allow_stay: bool = True) -> TuringMachine:
    """Carga una Máquina de Turing de una cinta desde un archivo .jff de JFLAP."""
    tree = ET.parse(str(file_path))
    root = tree.getroot()

    machine_type = (root.findtext("type") or "").strip().lower()
    if machine_type != "turing":
        raise ValueError(f"El archivo '{file_path}' es de tipo '{machine_type}', se esperaba 'turing'.")

    automaton = root.find("automaton")
    if automaton is None:
        raise ValueError(f"El archivo '{file_path}' no contiene nodo <automaton>.")

    id_to_name = {}
    states: List[str] = []
    initial_state: str | None = None
    accept_states: List[str] = []

    for st_el in automaton.findall("state"):
        st_id = st_el.attrib.get("id", "")
        st_name = (st_el.attrib.get("name") or f"q{st_id}").strip()
        id_to_name[st_id] = st_name
        states.append(st_name)
        if st_el.find("initial") is not None:
            initial_state = st_name
        if st_el.find("final") is not None:
            accept_states.append(st_name)

    if initial_state is None and states:
        initial_state = states[0]

    tape_syms: Set[str] = {blank_symbol}
    input_syms: Set[str] = set()
    transitions: List[TMTransition] = []

    for tr_el in automaton.findall("transition"):
        from_id = (tr_el.findtext("from") or "").strip()
        to_id = (tr_el.findtext("to") or "").strip()
        read_raw = tr_el.findtext("read")
        write_raw = tr_el.findtext("write")
        move_raw = (tr_el.findtext("move") or "R").strip().upper()

        rd = blank_symbol if (read_raw is None or read_raw.strip() == "") else read_raw.strip()
        wr = blank_symbol if (write_raw is None or write_raw.strip() == "") else write_raw.strip()

        tape_syms.update([rd, wr])
        if rd != blank_symbol:
            input_syms.add(rd)
        if wr != blank_symbol:
            input_syms.add(wr)

        transitions.append(
            TMTransition(
                state=id_to_name[from_id],
                read_sym=rd,
                next_state=id_to_name[to_id],
                write_sym=wr,
                move=move_raw,
            )
        )

    return TuringMachine(
        states=states,
        input_alphabet=sorted(input_syms),
        tape_alphabet=sorted(tape_syms),
        transitions=transitions,
        initial_state=initial_state or "q0",
        blank_symbol=blank_symbol,
        accept_states=accept_states,
        allow_stay=allow_stay,
    )
