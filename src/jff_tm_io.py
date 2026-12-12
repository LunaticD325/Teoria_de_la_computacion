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


def load_multitape_tm_from_jff(file_path: str | Path, blank_symbol: str = "B"):
    """Carga una Máquina de Turing Multicinta (<tapes>k</tapes>) desde JFLAP (.jff)."""
    from src.universal_tm import MultiTapeTuringMachine, MultiTapeTransition

    tree = ET.parse(str(file_path))
    root = tree.getroot()
    machine_type = (root.findtext("type") or "").strip().lower()
    if machine_type != "turing":
        raise ValueError(f"El archivo '{file_path}' es de tipo '{machine_type}', se esperaba 'turing'.")

    tapes_count = int((root.findtext("tapes") or "1").strip())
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

    transitions: List[MultiTapeTransition] = []
    for tr_el in automaton.findall("transition"):
        from_id = (tr_el.findtext("from") or "").strip()
        to_id = (tr_el.findtext("to") or "").strip()
        reads = [""] * tapes_count
        writes = [""] * tapes_count
        moves = ["S"] * tapes_count

        if tapes_count == 1:
            r_raw = tr_el.findtext("read")
            w_raw = tr_el.findtext("write")
            m_raw = tr_el.findtext("move") or "S"
            reads[0] = blank_symbol if (r_raw is None or r_raw.strip() == "") else r_raw.strip()
            writes[0] = blank_symbol if (w_raw is None or w_raw.strip() == "") else w_raw.strip()
            moves[0] = m_raw.strip().upper()
        else:
            for r_el in tr_el.findall("read"):
                t_idx = int(r_el.attrib.get("tape", "1")) - 1
                val = (r_el.text or "").strip()
                reads[t_idx] = blank_symbol if val == "" else val
            for w_el in tr_el.findall("write"):
                t_idx = int(w_el.attrib.get("tape", "1")) - 1
                val = (w_el.text or "").strip()
                writes[t_idx] = blank_symbol if val == "" else val
            for m_el in tr_el.findall("move"):
                t_idx = int(m_el.attrib.get("tape", "1")) - 1
                moves[t_idx] = ((m_el.text or "S").strip().upper()) or "S"

        transitions.append(
            MultiTapeTransition(
                state=id_to_name[from_id],
                read_syms=tuple(reads),
                next_state=id_to_name[to_id],
                write_syms=tuple(writes),
                moves=tuple(moves),
            )
        )

    return MultiTapeTuringMachine(
        num_tapes=tapes_count,
        states=states,
        transitions=transitions,
        initial_state=initial_state or "q0",
        blank_symbol=blank_symbol,
        accept_states=accept_states,
    )
