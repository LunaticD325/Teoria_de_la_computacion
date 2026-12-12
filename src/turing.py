"""Motor lógico puro para Máquinas de Turing (Práctica 8 - Teoría de la Computación)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class TMTransition:
    """Transición determinista: delta(state, read_sym) = (next_state, write_sym, move)."""
    state: str
    read_sym: str
    next_state: str
    write_sym: str
    move: str  # "L", "R" (o "S" al importar JFLAP)

    def format_rule(self) -> str:
        return f"{self.state}, {self.read_sym} > {self.next_state}, {self.write_sym}, {self.move}"


@dataclass
class TMStepSnapshot:
    """Instantánea de un paso de ejecución."""
    step: int
    state: str
    tape: Dict[int, str]
    head: int
    blank: str
    applied_transition: Optional[TMTransition]
    action_desc: str
    id_str: str


@dataclass
class TMRunResult:
    """Resultado de ejecución de una Máquina de Turing sobre una cadena."""
    input_str: str
    status: str  # "acepta", "rechaza", "inconcluso"
    steps: int
    final_tape: str
    final_state: str
    snapshots: List[TMStepSnapshot] = field(default_factory=list)


class TuringMachine:
    """Máquina de Turing determinista de una cinta M = (Q, Sigma, Gamma, delta, q0, B, F)."""

    def __init__(
        self,
        states: List[str],
        input_alphabet: List[str],
        tape_alphabet: List[str],
        transitions: List[TMTransition],
        initial_state: str,
        blank_symbol: str = "B",
        accept_states: Optional[List[str]] = None,
        allow_stay: bool = False,
    ) -> None:
        self.states = list(dict.fromkeys(s.strip() for s in states if s.strip()))
        self.input_alphabet = list(dict.fromkeys(s.strip() for s in input_alphabet if s.strip()))
        self.tape_alphabet = list(dict.fromkeys(s.strip() for s in tape_alphabet if s.strip()))
        self.initial_state = initial_state.strip()
        self.blank_symbol = blank_symbol.strip() or "B"
        self.accept_states = list(dict.fromkeys(s.strip() for s in (accept_states or []) if s.strip()))
        self.allow_stay = allow_stay

        if self.initial_state not in self.states:
            raise ValueError(f"El estado inicial '{self.initial_state}' no pertenece a Q.")
        if self.blank_symbol not in self.tape_alphabet:
            raise ValueError(f"El símbolo blanco '{self.blank_symbol}' debe pertenecer a Gamma.")
        if self.blank_symbol in self.input_alphabet:
            raise ValueError(f"El símbolo blanco '{self.blank_symbol}' no puede pertenecer a Sigma.")
        for sym in self.input_alphabet:
            if sym not in self.tape_alphabet:
                raise ValueError(f"El símbolo de entrada '{sym}' debe pertenecer a Gamma.")
        for acc in self.accept_states:
            if acc not in self.states:
                raise ValueError(f"El estado de aceptación '{acc}' no pertenece a Q.")

        self.transitions: List[TMTransition] = []
        self.delta: Dict[Tuple[str, str], TMTransition] = {}
        for t in transitions:
            self.add_transition(t)

    def add_transition(self, t: TMTransition) -> None:
        valid_moves = {"L", "R", "S"} if self.allow_stay else {"L", "R"}
        if t.state not in self.states or t.next_state not in self.states:
            raise ValueError(f"Estados inválidos en transición: {t.format_rule()}")
        if t.read_sym not in self.tape_alphabet or t.write_sym not in self.tape_alphabet:
            raise ValueError(f"Símbolos fuera de Gamma en transición: {t.format_rule()}")
        if t.move not in valid_moves:
            raise ValueError(f"Movimiento '{t.move}' inválido (permitidos: {sorted(valid_moves)}).")
        key = (t.state, t.read_sym)
        if key in self.delta:
            raise ValueError(
                f"Transición duplicada para ({t.state}, {t.read_sym}): la máquina debe ser determinista."
            )
        self.delta[key] = t
        self.transitions.append(t)

    @classmethod
    def parse_transition_line(cls, line: str, blank_symbol: str = "B") -> TMTransition:
        """Analiza el formato: q0, a > q1, X, R"""
        clean = line.strip()
        if ">" not in clean:
            raise ValueError(f"Formato inválido '{line}'. Use: estado_actual, leído > estado_siguiente, escrito, L|R")
        lhs, rhs = clean.split(">", 1)
        lhs_parts = [p.strip() for p in lhs.split(",")]
        rhs_parts = [p.strip() for p in rhs.split(",")]
        if len(lhs_parts) != 2 or len(rhs_parts) != 3:
            raise ValueError(f"Formato inválido '{line}'. Use: q0, a > q1, X, R")
        st, rd = lhs_parts
        nxt, wr, mv = rhs_parts
        if rd in {"_", "□", "lambda", "λ", ""}:
            rd = blank_symbol
        if wr in {"_", "□", "lambda", "λ", ""}:
            wr = blank_symbol
        return TMTransition(state=st, read_sym=rd, next_state=nxt, write_sym=wr, move=mv.upper())

    def format_id(self, state: str, tape: Dict[int, str], head: int) -> str:
        """Genera la descripción instantánea X_1 ... X_{i-1} q X_i ... X_n."""
        non_blank = [idx for idx, val in tape.items() if val != self.blank_symbol]
        min_idx = min(non_blank + [head])
        max_idx = max(non_blank + [head])
        left_part = "".join(tape.get(i, self.blank_symbol) for i in range(min_idx, head))
        right_part = "".join(tape.get(i, self.blank_symbol) for i in range(head, max_idx + 1))
        return f"{left_part}{state}{right_part}"

    def render_tape_content(self, tape: Dict[int, str]) -> str:
        """Devuelve el contenido no blanco de la cinta (o blanco si está vacía)."""
        non_blank = [idx for idx, val in tape.items() if val != self.blank_symbol]
        if not non_blank:
            return self.blank_symbol
        min_idx, max_idx = min(non_blank), max(non_blank)
        return "".join(tape.get(i, self.blank_symbol) for i in range(min_idx, max_idx + 1))

    def run(self, input_str: str, max_steps: int = 1000) -> TMRunResult:
        """Simula la ejecución paso a paso hasta detenerse o alcanzar max_steps."""
        tape: Dict[int, str] = {}
        for idx, ch in enumerate(input_str):
            if ch not in self.input_alphabet and ch != self.blank_symbol:
                # Cadena con símbolo ajeno a Sigma: rechazo inmediato en q0
                snap0 = TMStepSnapshot(
                    step=0,
                    state=self.initial_state,
                    tape={0: ch},
                    head=0,
                    blank=self.blank_symbol,
                    applied_transition=None,
                    action_desc=f"Símbolo '{ch}' fuera de Sigma",
                    id_str=f"{self.initial_state}{input_str}",
                )
                return TMRunResult(
                    input_str=input_str,
                    status="rechaza",
                    steps=0,
                    final_tape=input_str or self.blank_symbol,
                    final_state=self.initial_state,
                    snapshots=[snap0],
                )
            tape[idx] = ch

        state = self.initial_state
        head = 0
        snapshots: List[TMStepSnapshot] = [
            TMStepSnapshot(
                step=0,
                state=state,
                tape=dict(tape),
                head=head,
                blank=self.blank_symbol,
                applied_transition=None,
                action_desc="Configuración inicial",
                id_str=self.format_id(state, tape, head),
            )
        ]

        steps = 0
        while steps < max_steps:
            current_sym = tape.get(head, self.blank_symbol)
            trans = self.delta.get((state, current_sym))
            if trans is None:
                status = "acepta" if state in self.accept_states else "rechaza"
                return TMRunResult(
                    input_str=input_str,
                    status=status,
                    steps=steps,
                    final_tape=self.render_tape_content(tape),
                    final_state=state,
                    snapshots=snapshots,
                )

            tape[head] = trans.write_sym
            if trans.move == "R":
                head += 1
            elif trans.move == "L":
                head -= 1
            state = trans.next_state
            steps += 1

            # Garantizar que la celda bajo la cabeza exista en la representación dinámica
            tape.setdefault(head, self.blank_symbol)

            snapshots.append(
                TMStepSnapshot(
                    step=steps,
                    state=state,
                    tape=dict(tape),
                    head=head,
                    blank=self.blank_symbol,
                    applied_transition=trans,
                    action_desc=f"Escribió '{trans.write_sym}', movió {trans.move}",
                    id_str=self.format_id(state, tape, head),
                )
            )

        return TMRunResult(
            input_str=input_str,
            status="inconcluso",
            steps=steps,
            final_tape=self.render_tape_content(tape),
            final_state=state,
            snapshots=snapshots,
        )

    def batch_run(self, strings: List[str], max_steps: int = 1000) -> List[TMRunResult]:
        return [self.run(s, max_steps=max_steps) for s in strings]


# --- Puntaje adicional: Máquina de Turing Universal (MTU) ---

def encode_tm_for_universal(tm: TuringMachine, input_str: str) -> str:
    """Codifica <M, w> en formato simbólico estructurado para la MTU.

    Formato:
    <M> = q0=<init>;F=<f1,f2>;B=<blank>;T=<s,r,ns,w,m|...>
    Entrada completa: <M>#<w>
    """
    f_part = ",".join(tm.accept_states)
    t_part = "|".join(
        f"{t.state},{t.read_sym},{t.next_state},{t.write_sym},{t.move}"
        for t in tm.transitions
    )
    return f"q0={tm.initial_state};F={f_part};B={tm.blank_symbol};T={t_part}#{input_str}"


def run_universal_tm(encoded_mw: str, max_steps: int = 1000) -> TMRunResult:
    """Simula una Máquina de Turing Universal U sobre la codificación <M>#<w>."""
    if "#" not in encoded_mw:
        raise ValueError("Codificación <M>#<w> inválida: falta el separador '#'.")
    desc, w = encoded_mw.split("#", 1)
    fields: Dict[str, str] = {}
    for chunk in desc.split(";"):
        if "=" not in chunk:
            raise ValueError(f"Segmento malformado en <M>: '{chunk}'")
        k, v = chunk.split("=", 1)
        fields[k.strip()] = v.strip()

    q0 = fields.get("q0", "")
    f_states = [s for s in fields.get("F", "").split(",") if s]
    blank = fields.get("B", "B")
    raw_rules = [r for r in fields.get("T", "").split("|") if r]

    states_set = {q0} | set(f_states)
    tape_syms = {blank} | set(w)
    transitions: List[TMTransition] = []

    for rule in raw_rules:
        parts = [p.strip() for p in rule.split(",")]
        if len(parts) != 5:
            raise ValueError(f"Regla codificada inválida: '{rule}'")
        st, rd, nxt, wr, mv = parts
        states_set.update([st, nxt])
        tape_syms.update([rd, wr])
        transitions.append(TMTransition(state=st, read_sym=rd, next_state=nxt, write_sym=wr, move=mv))

    input_syms = [c for c in dict.fromkeys(w) if c != blank]
    reconstructed = TuringMachine(
        states=sorted(states_set),
        input_alphabet=input_syms,
        tape_alphabet=sorted(tape_syms),
        transitions=transitions,
        initial_state=q0,
        blank_symbol=blank,
        accept_states=f_states,
        allow_stay=True,
    )
    return reconstructed.run(w, max_steps=max_steps)
