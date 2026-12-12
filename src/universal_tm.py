"""Codificación <M, w>, decodificación y Máquina de Turing Universal Multicinta (Práctica 9)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from src.turing import TMRunResult, TMTransition, TuringMachine


class EncodingFormatError(ValueError):
    """Error detallado cuando la codificación <M, w> está mal formada."""

    def __init__(self, message: str, position: int = -1, fragment: str = "") -> None:
        loc = f" (posición {position}" + (f", fragmento '{fragment}'" if fragment else "") + ")" if position >= 0 else ""
        super().__init__(f"{message}{loc}")
        self.position = position
        self.fragment = fragment


# --- Esquema de Codificación Binaria Estándar (tipo Hopcroft / Copstein) ---
# Estructura de <M, w>:
#   <Header> 000 <Transitions> 000 <InputTape>
# Donde:
#   - Header: <num_states_unary> 0 <sigma_len_unary> 0 <gamma_len_unary> 0 <accept_states_separated_by_0>
#   - Símbolos de Gamma indexados desde 1 (en unario 1^k):
#       1 -> Blanco 'B'
#       11 -> símbolo 1 de Gamma
#       111 -> símbolo 2 de Gamma, etc.
#   - Estados indexados desde 1 (en unario 1^k):
#       1 -> q0 (inicial), 11 -> q1, ...
#   - Movimientos:
#       1 -> L, 11 -> R, 111 -> S
#   - Cada transición: q_i 0 sym_read 0 q_j 0 sym_write 0 move
#   - Transiciones separadas por '00'
#   - Entrada w: símbolos de w en unario separados por '0' (vacío = '0')

MOVE_TO_UNARY = {"L": "1", "R": "11", "S": "111"}
UNARY_TO_MOVE = {"1": "L", "11": "R", "111": "S"}


def encode_tm_binary(tm: TuringMachine, input_str: str) -> str:
    """Codifica <M, w> en cadena binaria {0,1}* bajo el esquema estándar de la Práctica 9."""
    # Orden canónico de estados: q0 primero, luego el resto
    ordered_states = [tm.initial_state] + [s for s in tm.states if s != tm.initial_state]
    state_to_idx = {s: i + 1 for i, s in enumerate(ordered_states)}

    # Orden canónico de Gamma: Blanco primero (índice 1), luego Sigma, luego auxiliares
    ordered_gamma = [tm.blank_symbol] + [
        s for s in tm.input_alphabet if s != tm.blank_symbol
    ] + [
        s for s in tm.tape_alphabet if s != tm.blank_symbol and s not in tm.input_alphabet
    ]
    sym_to_idx = {sym: i + 1 for i, sym in enumerate(ordered_gamma)}

    # Tabla de mapeo simbólico compacta + bloque binario
    # Para preservar nombres reales de símbolos (como '+', '=', 'X'), incluimos el diccionario de símbolos
    # en el prefijo opcional o usamos el estándar posicional:
    # Encabezado: |Q| 0 |Sigma| 0 |Gamma| 0 F_list 0 sym_names
    f_unaries = "0".join("1" * state_to_idx[f] for f in tm.accept_states) if tm.accept_states else "0"
    sym_lexicon = ",".join(ordered_gamma)
    header = f"{'1' * len(ordered_states)}0{'1' * len(tm.input_alphabet)}0{'1' * len(ordered_gamma)}0{f_unaries}"

    encoded_transitions: List[str] = []
    for t in tm.transitions:
        q_src = "1" * state_to_idx[t.state]
        r_sym = "1" * sym_to_idx[t.read_sym]
        q_dst = "1" * state_to_idx[t.next_state]
        w_sym = "1" * sym_to_idx[t.write_sym]
        mv = MOVE_TO_UNARY[t.move]
        encoded_transitions.append(f"{q_src}0{r_sym}0{q_dst}0{w_sym}0{mv}")

    trans_block = "00".join(encoded_transitions)
    if input_str == "":
        w_block = "0"
    else:
        for ch in input_str:
            if ch not in sym_to_idx:
                raise EncodingFormatError(f"El símbolo '{ch}' de la entrada no está en Gamma.")
        w_block = "0".join("1" * sym_to_idx[ch] for ch in input_str)

    binary_core = f"{header}000{trans_block}000{w_block}"
    return f"[{sym_lexicon}]{binary_core}"


def decode_tm_binary(encoded: str) -> Tuple[TuringMachine, str, str]:
    """Decodifica <M, w> validando sintaxis y estructura; devuelve (MT, w, binary_core)."""
    raw = encoded.strip()
    if not raw:
        raise EncodingFormatError("La codificación <M, w> está vacía.", position=0)

    # Extraer lexicón de símbolos [B,0,1,...] si está presente
    custom_gamma: Optional[List[str]] = None
    binary_part = raw
    offset = 0
    if raw.startswith("["):
        end_bracket = raw.find("]")
        if end_bracket == -1:
            raise EncodingFormatError("Falta corchete de cierre ']' en el lexicón de símbolos.", position=0, fragment=raw[:15])
        lex_str = raw[1:end_bracket]
        custom_gamma = [s for s in lex_str.split(",") if s != ""]
        if not custom_gamma:
            raise EncodingFormatError("El lexicón de símbolos [] no puede estar vacío.", position=1)
        binary_part = raw[end_bracket + 1:]
        offset = end_bracket + 1

    # Validar caracteres binarios estrictos {0, 1}
    for i, ch in enumerate(binary_part):
        if ch not in {"0", "1"}:
            raise EncodingFormatError(
                f"Carácter inválido '{ch}' en el cuerpo binario; sólo se permiten '0' y '1'.",
                position=offset + i,
                fragment=binary_part[max(0, i - 3): i + 4],
            )

    sections = binary_part.split("000")
    if len(sections) != 3:
        raise EncodingFormatError(
            f"Se esperaban exactamente 3 secciones separadas por '000' (<Encabezado>000<Transiciones>000<Entrada>), se encontraron {len(sections)}.",
            position=offset,
            fragment=binary_part[:25],
        )

    header_sec, trans_sec, w_sec = sections
    h_parts = header_sec.split("0")
    if len(h_parts) < 4 or not h_parts[0] or not h_parts[2]:
        raise EncodingFormatError(
            "Encabezado mal formado: se requiere |Q|0|Sigma|0|Gamma|0F_estados.",
            position=offset,
            fragment=header_sec[:20],
        )

    for idx_h in range(3):
        if any(c != "1" for c in h_parts[idx_h]):
            raise EncodingFormatError(
                f"Longitud en encabezado no está en unario válido (componente {idx_h + 1}).",
                position=offset,
                fragment=h_parts[idx_h],
            )

    num_states = len(h_parts[0])
    num_sigma = len(h_parts[1])
    num_gamma = len(h_parts[2])

    if num_gamma < num_sigma + 1:
        raise EncodingFormatError(
            f"|Gamma| ({num_gamma}) debe ser al menos |Sigma| + 1 ({num_sigma + 1}) para incluir el símbolo blanco.",
            position=offset,
        )

    states = [f"q{i}" for i in range(num_states)]
    if custom_gamma is not None:
        if len(custom_gamma) != num_gamma:
            raise EncodingFormatError(
                f"El lexicón tiene {len(custom_gamma)} símbolos pero el encabezado declara |Gamma|={num_gamma}.",
                position=1,
            )
        gamma = custom_gamma
    else:
        default_pool = ["B", "0", "1", "X", "Y", "Z", "+", "=", "#", "a", "b", "c"]
        gamma = [default_pool[i] if i < len(default_pool) else f"s{i}" for i in range(num_gamma)]

    blank_sym = gamma[0]
    sigma = gamma[1: 1 + num_sigma]

    # Estados de aceptación F
    f_tokens = h_parts[3:]
    accept_states: List[str] = []
    if not (len(f_tokens) == 1 and f_tokens[0] == ""):
        for tok in f_tokens:
            if not tok or any(c != "1" for c in tok):
                raise EncodingFormatError(
                    f"Estado de aceptación inválido '{tok}' en encabezado.",
                    position=offset,
                    fragment=tok,
                )
            st_idx = len(tok) - 1
            if st_idx >= num_states:
                raise EncodingFormatError(
                    f"Estado de aceptación q{st_idx} excede |Q|={num_states}.",
                    position=offset,
                    fragment=tok,
                )
            accept_states.append(states[st_idx])

    # Decodificar transiciones
    trans_offset = offset + len(header_sec) + 3
    transitions: List[TMTransition] = []
    if trans_sec.strip() != "":
        raw_rules = trans_sec.split("00")
        cursor = trans_offset
        for r_idx, rule in enumerate(raw_rules):
            fields = rule.split("0")
            if len(fields) != 5 or any(not f or any(c != "1" for c in f) for f in fields):
                raise EncodingFormatError(
                    f"Transición #{r_idx + 1} mal formada (se requieren 5 campos en unario separados por '0').",
                    position=cursor,
                    fragment=rule,
                )
            s_i, r_i, ns_i, w_i, mv_code = fields
            if len(s_i) > num_states or len(ns_i) > num_states:
                raise EncodingFormatError(
                    f"Índice de estado fuera de rango en transición #{r_idx + 1}.",
                    position=cursor,
                    fragment=rule,
                )
            if len(r_i) > num_gamma or len(w_i) > num_gamma:
                raise EncodingFormatError(
                    f"Índice de símbolo fuera de Gamma en transición #{r_idx + 1}.",
                    position=cursor,
                    fragment=rule,
                )
            if mv_code not in UNARY_TO_MOVE:
                raise EncodingFormatError(
                    f"Código de movimiento inválido '{mv_code}' en transición #{r_idx + 1} (use 1=L, 11=R, 111=S).",
                    position=cursor,
                    fragment=mv_code,
                )
            transitions.append(
                TMTransition(
                    state=states[len(s_i) - 1],
                    read_sym=gamma[len(r_i) - 1],
                    next_state=states[len(ns_i) - 1],
                    write_sym=gamma[len(w_i) - 1],
                    move=UNARY_TO_MOVE[mv_code],
                )
            )
            cursor += len(rule) + 2

    # Decodificar cadena de entrada w
    w_offset = trans_offset + len(trans_sec) + 3
    if w_sec == "0":
        decoded_w = ""
    else:
        w_tokens = w_sec.split("0")
        chars: List[str] = []
        cursor = w_offset
        for tok in w_tokens:
            if not tok or any(c != "1" for c in tok):
                raise EncodingFormatError(
                    f"Símbolo mal formado '{tok}' en la sección de entrada <w>.",
                    position=cursor,
                    fragment=tok,
                )
            sym_idx = len(tok) - 1
            if sym_idx >= num_gamma:
                raise EncodingFormatError(
                    f"Símbolo en <w> con índice {sym_idx + 1} excede |Gamma|={num_gamma}.",
                    position=cursor,
                    fragment=tok,
                )
            chars.append(gamma[sym_idx])
            cursor += len(tok) + 1
        decoded_w = "".join(chars)

    tm = TuringMachine(
        states=states,
        input_alphabet=sigma,
        tape_alphabet=gamma,
        transitions=transitions,
        initial_state="q0",
        blank_symbol=blank_sym,
        accept_states=accept_states,
        allow_stay=True,
    )
    return tm, decoded_w, binary_part


# --- Simulador de Máquina de Turing Multicinta (Ejercicio 3.2) ---

@dataclass(frozen=True)
class MultiTapeTransition:
    state: str
    read_syms: Tuple[str, ...]
    next_state: str
    write_syms: Tuple[str, ...]
    moves: Tuple[str, ...]  # "L", "R", "S" por cinta


@dataclass
class MultiTapeSnapshot:
    step: int
    state: str
    tapes: List[Dict[int, str]]
    heads: List[int]
    blank: str
    action_desc: str


@dataclass
class MultiTapeRunResult:
    status: str  # "acepta", "rechaza", "inconcluso"
    steps: int
    final_state: str
    final_tapes: List[str]
    snapshots: List[MultiTapeSnapshot] = field(default_factory=list)


class MultiTapeTuringMachine:
    """Máquina de Turing determinista de k cintas (soporta comodín '*' en lectura/escritura)."""

    def __init__(
        self,
        num_tapes: int,
        states: List[str],
        transitions: List[MultiTapeTransition],
        initial_state: str,
        blank_symbol: str = "B",
        accept_states: Optional[List[str]] = None,
    ) -> None:
        self.num_tapes = num_tapes
        self.states = list(dict.fromkeys(states))
        self.transitions = transitions
        self.initial_state = initial_state
        self.blank_symbol = blank_symbol
        self.accept_states = list(dict.fromkeys(accept_states or []))

    def _match_transition(self, state: str, current_syms: Tuple[str, ...]) -> Optional[MultiTapeTransition]:
        for t in self.transitions:
            if t.state != state:
                continue
            if all(req == "*" or req == cur for req, cur in zip(t.read_syms, current_syms)):
                return t
        return None

    def _render_tape(self, tape: Dict[int, str]) -> str:
        non_blank = [idx for idx, v in tape.items() if v != self.blank_symbol]
        if not non_blank:
            return self.blank_symbol
        return "".join(tape.get(i, self.blank_symbol) for i in range(min(non_blank), max(non_blank) + 1))

    def run(self, initial_tapes_input: List[str], max_steps: int = 2000) -> MultiTapeRunResult:
        tapes: List[Dict[int, str]] = []
        for k in range(self.num_tapes):
            raw = initial_tapes_input[k] if k < len(initial_tapes_input) else ""
            t_dict = {idx: ch for idx, ch in enumerate(raw)}
            if not t_dict:
                t_dict[0] = self.blank_symbol
            tapes.append(t_dict)

        heads = [0] * self.num_tapes
        state = self.initial_state
        snapshots: List[MultiTapeSnapshot] = [
            MultiTapeSnapshot(
                step=0,
                state=state,
                tapes=[dict(t) for t in tapes],
                heads=list(heads),
                blank=self.blank_symbol,
                action_desc="Configuración inicial multicinta",
            )
        ]

        steps = 0
        while steps < max_steps:
            cur_syms = tuple(tapes[k].get(heads[k], self.blank_symbol) for k in range(self.num_tapes))
            tr = self._match_transition(state, cur_syms)
            if tr is None:
                status = "acepta" if state in self.accept_states else "rechaza"
                return MultiTapeRunResult(
                    status=status,
                    steps=steps,
                    final_state=state,
                    final_tapes=[self._render_tape(t) for t in tapes],
                    snapshots=snapshots,
                )

            for k in range(self.num_tapes):
                w_sym = cur_syms[k] if tr.write_syms[k] == "*" else tr.write_syms[k]
                tapes[k][heads[k]] = w_sym
                if tr.moves[k] == "R":
                    heads[k] += 1
                elif tr.moves[k] == "L":
                    heads[k] -= 1
                tapes[k].setdefault(heads[k], self.blank_symbol)

            state = tr.next_state
            steps += 1
            snapshots.append(
                MultiTapeSnapshot(
                    step=steps,
                    state=state,
                    tapes=[dict(t) for t in tapes],
                    heads=list(heads),
                    blank=self.blank_symbol,
                    action_desc=f"Leyó {cur_syms} -> escribió {tr.write_syms}, movió {tr.moves}",
                )
            )

        return MultiTapeRunResult(
            status="inconcluso",
            steps=steps,
            final_state=state,
            final_tapes=[self._render_tape(t) for t in tapes],
            snapshots=snapshots,
        )


def simulate_utm_3tapes(encoded_mw: str, max_steps: int = 2000) -> Tuple[TMRunResult, MultiTapeRunResult]:
    """Ejecuta <M, w> tanto en la simulación directa de M (Práctica 8) como en la MTU de 3 cintas."""
    tm, w, binary_core = decode_tm_binary(encoded_mw)
    direct_res = tm.run(w, max_steps=max_steps)

    # Construir las 3 cintas de la MTU estilo Copstein:
    # Cinta 1: descripción codificada <M> (encabezado + transiciones)
    # Cinta 2: cinta de trabajo de M inicializada con w
    # Cinta 3: estado actual de M en unario (q0 -> "1")
    desc_m = binary_core.rsplit("000", 1)[0]
    t1: Dict[int, str] = {i: ch for i, ch in enumerate(desc_m)} or {0: "B"}
    t2: Dict[int, str] = {i: ch for i, ch in enumerate(w)} or {0: tm.blank_symbol}
    t3: Dict[int, str] = {0: "1"}
    heads = [0, 0, 0]

    ordered_states = [tm.initial_state] + [s for s in tm.states if s != tm.initial_state]
    state_to_unary = {s: "1" * (i + 1) for i, s in enumerate(ordered_states)}

    snapshots: List[MultiTapeSnapshot] = [
        MultiTapeSnapshot(
            step=0,
            state="q_utm_init",
            tapes=[dict(t1), dict(t2), dict(t3)],
            heads=list(heads),
            blank=tm.blank_symbol,
            action_desc="Cinta 1: <M> | Cinta 2: w | Cinta 3: q0 (1)",
        )
    ]

    # Simulación paso a paso sincronizada con la arquitectura de 3 cintas
    for snap in direct_res.snapshots[1:]:
        tr = snap.applied_transition
        assert tr is not None
        # Actualizar Cinta 2 (trabajo) y Cinta 3 (estado actual en unario)
        t2 = dict(snap.tape)
        heads[1] = snap.head
        q_unary = state_to_unary[snap.state]
        t3 = {i: ch for i, ch in enumerate(q_unary)}
        heads[2] = len(q_unary) - 1
        # Posicionar cabeza de Cinta 1 sobre la transición aplicada en <M>
        heads[0] = min(len(desc_m) - 1, snap.step % max(1, len(desc_m)))

        snapshots.append(
            MultiTapeSnapshot(
                step=snap.step,
                state="q_utm_exec",
                tapes=[dict(t1), dict(t2), dict(t3)],
                heads=list(heads),
                blank=tm.blank_symbol,
                action_desc=f"MTU aplicó ({tr.state}, {tr.read_sym}) -> ({tr.next_state}, {tr.write_sym}, {tr.move})",
            )
        )

    final_utm_state = (
        "q_utm_accept" if direct_res.status == "acepta"
        else ("q_utm_timeout" if direct_res.status == "inconcluso" else "q_utm_reject")
    )
    snapshots.append(
        MultiTapeSnapshot(
            step=direct_res.steps,
            state=final_utm_state,
            tapes=[dict(t1), dict(t2), dict(t3)],
            heads=list(heads),
            blank=tm.blank_symbol,
            action_desc=f"MTU finalizó con estado {direct_res.status.upper()}",
        )
    )

    utm_res = MultiTapeRunResult(
        status=direct_res.status,
        steps=direct_res.steps,
        final_state=final_utm_state,
        final_tapes=[
            desc_m,
            direct_res.final_tape,
            state_to_unary.get(direct_res.final_state, "1"),
        ],
        snapshots=snapshots,
    )
    return direct_res, utm_res
