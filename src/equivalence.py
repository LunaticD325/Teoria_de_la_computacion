"""
Práctica 7: Equivalencia entre Gramáticas Independientes del Contexto (GIC)
y Autómatas de Pila (ADP).
Lógica pura desacoplada de la interfaz gráfica.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Set, Tuple

from src.pda import PDAStep, PDATransition, PushdownAutomaton, normalize_symbol

LAMBDA_TOKENS = {"λ", "ε", "lambda", "eps", ""}


def _is_lambda(sym: str) -> bool:
    return sym.strip() in LAMBDA_TOKENS


def _tokenize_rhs(rhs_raw: str, variables: Set[str]) -> List[str]:
    """Convierte el lado derecho de una producción en una lista de símbolos."""
    text = rhs_raw.strip()
    if _is_lambda(text):
        return []

    if " " in text:
        tokens = [t.strip() for t in text.split() if t.strip()]
        return [] if (len(tokens) == 1 and _is_lambda(tokens[0])) else tokens

    # Tokenización greedy para nombres largos o símbolos de 1 carácter
    sorted_vars = sorted(variables, key=len, reverse=True)
    tokens: List[str] = []
    i = 0
    while i < len(text):
        matched = False
        for v in sorted_vars:
            if text.startswith(v, i):
                tokens.append(v)
                i += len(v)
                matched = True
                break
        if not matched:
            ch = text[i]
            if not _is_lambda(ch):
                tokens.append(ch)
            i += 1
    return tokens


@dataclass
class Production:
    lhs: str
    rhs: Tuple[str, ...]

    def rhs_str(self) -> str:
        return "".join(self.rhs) if self.rhs else "λ"

    def __str__(self) -> str:
        return f"{self.lhs} -> {self.rhs_str()}"


@dataclass
class ContextFreeGrammar:
    variables: Set[str]
    terminals: Set[str]
    productions: List[Production]
    start_symbol: str

    @classmethod
    def from_text(cls, raw_text: str, start_symbol: Optional[str] = None) -> "ContextFreeGrammar":
        """
        Analiza una GIC desde texto (una regla por línea: A -> a B | λ).
        Valida que el lado izquierdo tenga exactamente una variable.
        """
        lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        if not lines:
            raise ValueError("La gramática está vacía. Ingresa al menos una producción (ej. S -> a S b | λ).")

        raw_rules: List[Tuple[str, List[str]]] = []
        variables: Set[str] = set()

        for idx, line in enumerate(lines, start=1):
            if "->" in line:
                lhs, rhs_all = line.split("->", 1)
            elif "→" in line:
                lhs, rhs_all = line.split("→", 1)
            else:
                raise ValueError(f"Línea {idx} inválida ('{line}'): falta el separador '->'.")

            lhs = lhs.strip()
            if not lhs or " " in lhs:
                raise ValueError(
                    f"Línea {idx} inválida ('{line}'): el lado izquierdo debe contener una sola variable."
                )
            if not lhs[0].isupper():
                raise ValueError(
                    f"Línea {idx} inválida ('{lhs}'): las variables deben iniciar con letra mayúscula."
                )

            variables.add(lhs)
            alternatives = [alt.strip() for alt in rhs_all.split("|")]
            if not alternatives or all(alt == "" for alt in alternatives):
                raise ValueError(f"Línea {idx} inválida: el lado derecho de '{lhs}' está vacío.")
            raw_rules.append((lhs, alternatives))

        chosen_start = start_symbol.strip() if start_symbol else raw_rules[0][0]
        if chosen_start not in variables:
            raise ValueError(f"El símbolo inicial '{chosen_start}' no está definido en las variables {sorted(variables)}.")

        productions: List[Production] = []
        terminals: Set[str] = set()
        seen_prods: Set[Tuple[str, Tuple[str, ...]]] = set()

        for lhs, alternatives in raw_rules:
            for alt in alternatives:
                rhs_tokens = tuple(_tokenize_rhs(alt, variables))
                for tok in rhs_tokens:
                    if tok not in variables and not _is_lambda(tok):
                        terminals.add(tok)
                key = (lhs, rhs_tokens)
                if key not in seen_prods:
                    seen_prods.add(key)
                    productions.append(Production(lhs=lhs, rhs=rhs_tokens))

        return cls(
            variables=variables,
            terminals=terminals,
            productions=productions,
            start_symbol=chosen_start,
        )

    def to_text(self) -> str:
        grouped: Dict[str, List[str]] = {v: [] for v in sorted(self.variables)}
        for p in self.productions:
            grouped.setdefault(p.lhs, []).append(p.rhs_str())
        ordered_vars = [self.start_symbol] + [v for v in sorted(self.variables) if v != self.start_symbol]
        lines = []
        for v in ordered_vars:
            if grouped.get(v):
                lines.append(f"{v} -> {' | '.join(grouped[v])}")
        return "\n".join(lines)

    def parse_string(
        self,
        input_string: str,
        max_steps: int = 4000,
    ) -> Tuple[str, Optional[List[str]]]:
        """
        Evalúa `input_string` mediante derivación más a la izquierda (BFS).
        Retorna (resultado, derivación):
          - resultado: "aceptación", "rechazo" o "inconcluso"
          - derivación: lista de formas sentenciales si acepta, o None.
        """
        target = tuple(ch for ch in input_string if not _is_lambda(ch))
        n = len(target)

        prods_by_var: Dict[str, List[Tuple[str, ...]]] = {v: [] for v in self.variables}
        for p in self.productions:
            prods_by_var[p.lhs].append(p.rhs)

        # Detectar variables anulables para podar formas sentenciales demasiado largas
        nullable: Set[str] = set()
        changed = True
        while changed:
            changed = False
            for p in self.productions:
                if p.lhs not in nullable and all(sym in nullable for sym in p.rhs):
                    nullable.add(p.lhs)
                    changed = True

        def min_terminal_len(form: Tuple[str, ...]) -> int:
            total = 0
            for sym in form:
                if sym in self.terminals:
                    total += 1
                elif sym in self.variables and sym not in nullable:
                    total += 1
            return total

        start_form: Tuple[str, ...] = (self.start_symbol,)
        queue: deque[Tuple[Tuple[str, ...], List[str]]] = deque([(start_form, [self.start_symbol])])
        visited: Set[Tuple[str, ...]] = {start_form}
        explored = 0

        while queue:
            if explored >= max_steps:
                return "inconcluso", None

            form, derivation = queue.popleft()
            explored += 1

            if form == target:
                return "aceptación", derivation

            # Encontrar la variable más a la izquierda
            var_idx = -1
            for i, sym in enumerate(form):
                if sym in self.variables:
                    var_idx = i
                    break

            # Si ya no hay variables y no coincidió con target, esta rama falla
            if var_idx == -1:
                continue

            # Prefijo terminal ya fijado debe coincidir con target
            if form[:var_idx] != target[:var_idx]:
                continue

            var_sym = form[var_idx]
            for rhs in prods_by_var.get(var_sym, []):
                next_form = form[:var_idx] + rhs + form[var_idx + 1 :]
                if min_terminal_len(next_form) > n:
                    continue
                if next_form not in visited:
                    visited.add(next_form)
                    rendered = "".join(next_form) if next_form else "λ"
                    queue.append((next_form, derivation + [rendered]))

        return "rechazo", None


@dataclass
class TransitionCorrespondence:
    step_num: int
    category: str          # "Inicial", "Producción", "Lectura terminal", "Salida"
    source_rule: str       # Descripción de origen (ej. "S -> a S b" o "Terminal 'a'")
    transition: PDATransition
    color_hex: str


@dataclass
class CFGToPDAResult:
    grammar: ContextFreeGrammar
    pda: PushdownAutomaton
    correspondences: List[TransitionCorrespondence]
    acceptance_explanation: str


def cfg_to_pda(grammar: ContextFreeGrammar) -> CFGToPDAResult:
    """
    Construye un ADP equivalente a la GIC dada usando el esquema estándar de 3 estados
    (q0 -> q1 -> q2) con aceptación por estado final y fondo de pila Z.
    """
    stack_bottom = "Z"
    if stack_bottom in grammar.variables or stack_bottom in grammar.terminals:
        stack_bottom = "Z0"

    transitions: List[PDATransition] = []
    correspondences: List[TransitionCorrespondence] = []
    step = 1

    # 1. Transición inicial: q0 --(λ, Z / S Z)--> q1
    t_init = PDATransition(
        source="q0",
        target="q1",
        input_sym="λ",
        pop_sym=stack_bottom,
        push_str=f"{grammar.start_symbol}{stack_bottom}",
    )
    transitions.append(t_init)
    correspondences.append(
        TransitionCorrespondence(
            step_num=step,
            category="Inicial",
            source_rule=f"Inicio: apilar variable inicial '{grammar.start_symbol}' sobre '{stack_bottom}'",
            transition=t_init,
            color_hex="#2563EB",  # Azul
        )
    )
    step += 1

    # 2. Una transición λ en q1 por cada producción A -> α
    for prod in grammar.productions:
        push_val = "".join(prod.rhs) if prod.rhs else "λ"
        t_prod = PDATransition(
            source="q1",
            target="q1",
            input_sym="λ",
            pop_sym=prod.lhs,
            push_str=push_val,
        )
        transitions.append(t_prod)
        correspondences.append(
            TransitionCorrespondence(
                step_num=step,
                category="Producción",
                source_rule=str(prod),
                transition=t_prod,
                color_hex="#16A34A",  # Verde
            )
        )
        step += 1

    # 3. Transiciones que consumen cada terminal a ∈ Σ
    for term in sorted(grammar.terminals):
        t_term = PDATransition(
            source="q1",
            target="q1",
            input_sym=term,
            pop_sym=term,
            push_str="λ",
        )
        transitions.append(t_term)
        correspondences.append(
            TransitionCorrespondence(
                step_num=step,
                category="Lectura terminal",
                source_rule=f"Emparejar terminal '{term}'",
                transition=t_term,
                color_hex="#D97706",  # Ámbar
            )
        )
        step += 1

    # 4. Transición de salida: q1 --(λ, Z / Z)--> q2
    t_exit = PDATransition(
        source="q1",
        target="q2",
        input_sym="λ",
        pop_sym=stack_bottom,
        push_str=stack_bottom,
    )
    transitions.append(t_exit)
    correspondences.append(
        TransitionCorrespondence(
            step_num=step,
            category="Salida",
            source_rule=f"Aceptación al encontrar fondo de pila '{stack_bottom}'",
            transition=t_exit,
            color_hex="#9333EA",  # Púrpura
        )
    )

    stack_alphabet = set(grammar.variables) | set(grammar.terminals) | {stack_bottom}
    pda = PushdownAutomaton(
        states={"q0", "q1", "q2"},
        input_alphabet=set(grammar.terminals),
        stack_alphabet=stack_alphabet,
        transitions=transitions,
        initial_state="q0",
        initial_stack_symbol=stack_bottom,
        final_states={"q2"},
        acceptance_mode="final_state",
    )

    explanation = (
        f"Criterio de aceptación por estado final (F = {{q2}}) con marcador de fondo '{stack_bottom}': "
        f"q0 apila '{grammar.start_symbol}' sobre '{stack_bottom}'; en q1 se expanden las variables mediante "
        f"transiciones λ (tope de pila a la izquierda) y se consumen los terminales; al vaciarse la derivación "
        f"y quedar '{stack_bottom}' en el tope, la transición λ hacia q2 acepta la cadena."
    )

    return CFGToPDAResult(
        grammar=grammar,
        pda=pda,
        correspondences=correspondences,
        acceptance_explanation=explanation,
    )


@dataclass
class PDAComparisonReport:
    input_string: str
    cfg_result: str          # "aceptación" | "rechazo" | "inconcluso"
    pda_result: str          # "aceptación" | "rechazo" | "inconcluso"
    consistent: bool
    status_label: str
    derivation: Optional[List[str]]
    pda_steps: List[PDAStep]


def _simulate_pda_bounded(
    pda: PushdownAutomaton,
    input_string: str,
    max_configs: int = 5000,
) -> Tuple[str, List[PDAStep]]:
    """
    Envuelve PushdownAutomaton.simulate para distinguir explicitamente:
      - 'aceptación'
      - 'rechazo' (exploración agotada sin aceptar)
      - 'inconcluso' (se alcanzó max_configs sin encontrar aceptación)
    """
    accepted, steps = pda.simulate(input_string, max_configs=max_configs)
    if accepted:
        return "aceptación", steps
    if steps and "límite" in steps[-1].operation_desc.lower():
        return "inconcluso", steps
    return "rechazo", steps


def compare_string(
    grammar: ContextFreeGrammar,
    pda: PushdownAutomaton,
    input_string: str,
    max_cfg_steps: int = 4000,
    max_pda_configs: int = 5000,
) -> PDAComparisonReport:
    """Procesa una cadena en la GIC y en el ADP, generando el reporte comparativo."""
    cfg_res, derivation = grammar.parse_string(input_string, max_steps=max_cfg_steps)
    pda_res, pda_steps = _simulate_pda_bounded(pda, input_string, max_configs=max_pda_configs)

    if cfg_res == "inconcluso" or pda_res == "inconcluso":
        consistent = True
        status_label = "Inconcluso (límite de exploración alcanzado)"
    elif cfg_res == pda_res:
        consistent = True
        status_label = f"Coincidencia ({cfg_res})"
    else:
        consistent = False
        status_label = f"DISCREPANCIA: GIC={cfg_res} vs ADP={pda_res}"

    return PDAComparisonReport(
        input_string=input_string,
        cfg_result=cfg_res,
        pda_result=pda_res,
        consistent=consistent,
        status_label=status_label,
        derivation=derivation,
        pda_steps=pda_steps,
    )


def batch_compare(
    grammar: ContextFreeGrammar,
    pda: PushdownAutomaton,
    strings: Sequence[str],
    max_cfg_steps: int = 4000,
    max_pda_configs: int = 5000,
) -> List[PDAComparisonReport]:
    return [
        compare_string(grammar, pda, s, max_cfg_steps=max_cfg_steps, max_pda_configs=max_pda_configs)
        for s in strings
    ]


# ---------------------------------------------------------------------------
# Puntaje adicional: Conversión inversa ADP -> GIC
# ---------------------------------------------------------------------------

@dataclass
class PDAToCFGResult:
    grammar: ContextFreeGrammar
    acceptance_treatment: str
    normalized_transitions_count: int


def pda_to_cfg(pda: PushdownAutomaton) -> PDAToCFGResult:
    """
    Convierte un PushdownAutomaton en una GIC equivalente mediante la construcción
    de variables triples [p, X, q] sobre un ADP normalizado a aceptación por pila vacía.
    """
    # 1. Normalizar criterio de aceptación a un único estado de vaciado `q_drain`
    drain_state = "q_drain"
    while drain_state in pda.states:
        drain_state += "_"

    norm_states = set(pda.states) | {drain_state}
    norm_transitions: List[PDATransition] = list(pda.transitions)

    if pda.acceptance_mode == "final_state":
        # Desde cualquier estado final, permitir vaciar toda la pila en q_drain
        for f_state in pda.final_states:
            for sym in pda.stack_alphabet:
                norm_transitions.append(
                    PDATransition(source=f_state, target=drain_state, input_sym="λ", pop_sym=sym, push_str="λ")
                )
        for sym in pda.stack_alphabet:
            norm_transitions.append(
                PDATransition(source=drain_state, target=drain_state, input_sym="λ", pop_sym=sym, push_str="λ")
            )
        treatment = (
            f"El ADP de entrada aceptaba por estado final (F = {sorted(pda.final_states)}). "
            f"Se agregó un estado auxiliar '{drain_state}' con transiciones λ que vacían cualquier "
            f"remanente de la pila al alcanzar un estado final, reduciendo el problema a aceptación por pila vacía."
        )
    elif pda.acceptance_mode == "both":
        for f_state in pda.final_states:
            for sym in pda.stack_alphabet:
                norm_transitions.append(
                    PDATransition(source=f_state, target=drain_state, input_sym="λ", pop_sym=sym, push_str="λ")
                )
        treatment = (
            "El ADP de entrada exigía estado final y pila vacía simultáneamente ('both'). "
            f"Se conectaron únicamente los estados finales {sorted(pda.final_states)} con '{drain_state}' "
            "para asegurar que solo los recorridos que terminan en F con pila vacía generen derivaciones completas."
        )
    else:
        treatment = (
            "El ADP de entrada ya operaba con aceptación por pila vacía ('empty_stack'), "
            "por lo que su criterio coincide directamente con el vaciado de variables triples [p, X, q]."
        )

    # 2. Normalizar longitud de apilamiento a 0, 1 o 2 símbolos (descomponiendo push > 2)
    step_transitions: List[PDATransition] = []
    aux_idx = 0
    for t in norm_transitions:
        in_sym = normalize_symbol(t.input_sym)
        pop_sym = normalize_symbol(t.pop_sym)
        push_sym = normalize_symbol(t.push_str)

        if pop_sym == "λ":
            # Si una transición no desapila nada, se expande sobre cada símbolo posible de pila
            for x in sorted(pda.stack_alphabet):
                new_push = x if push_sym == "λ" else f"{push_sym}{x}"
                step_transitions.append(
                    PDATransition(t.source, t.target, in_sym, x, new_push)
                )
            continue

        if push_sym == "λ" or len(push_sym) <= 2:
            step_transitions.append(
                PDATransition(t.source, t.target, in_sym, pop_sym, push_sym)
            )
        else:
            # Descomponer push = Y1 Y2 ... Yk en pasos de longitud 2
            chars = list(push_sym)
            curr_from = t.source
            curr_in = in_sym
            curr_pop = pop_sym
            while len(chars) > 2:
                aux_state = f"q_aux_{aux_idx}"
                aux_idx += 1
                norm_states.add(aux_state)
                last = chars.pop()
                step_transitions.append(
                    PDATransition(curr_from, aux_state, curr_in, curr_pop, f"{curr_pop}{last}")
                )
                curr_from = aux_state
                curr_in = "λ"
            step_transitions.append(
                PDATransition(curr_from, t.target, curr_in, curr_pop, "".join(chars))
            )

    # 3. Generar variables triples [p, X, q] y producciones
    states_list = sorted(norm_states)
    stack_syms = sorted(pda.stack_alphabet)

    def var_name(p: str, x: str, q: str) -> str:
        return f"[{p},{x},{q}]"

    start_var = "S0"
    variables: Set[str] = {start_var}
    productions: List[Production] = []

    for q in states_list:
        v = var_name(pda.initial_state, pda.initial_stack_symbol, q)
        variables.add(v)
        productions.append(Production(lhs=start_var, rhs=(v,)))

    for t in step_transitions:
        in_sym = normalize_symbol(t.input_sym)
        pop_sym = normalize_symbol(t.pop_sym)
        push_sym = normalize_symbol(t.push_str)
        a_tok: Tuple[str, ...] = () if in_sym == "λ" else (in_sym,)

        if push_sym == "λ":
            lhs_v = var_name(t.source, pop_sym, t.target)
            variables.add(lhs_v)
            productions.append(Production(lhs=lhs_v, rhs=a_tok))
        elif len(push_sym) == 1:
            y1 = push_sym[0]
            for q_end in states_list:
                lhs_v = var_name(t.source, pop_sym, q_end)
                rhs_v = var_name(t.target, y1, q_end)
                variables.add(lhs_v)
                variables.add(rhs_v)
                productions.append(Production(lhs=lhs_v, rhs=a_tok + (rhs_v,)))
        elif len(push_sym) == 2:
            y1, y2 = push_sym[0], push_sym[1]
            for q_mid in states_list:
                for q_end in states_list:
                    lhs_v = var_name(t.source, pop_sym, q_end)
                    v1 = var_name(t.target, y1, q_mid)
                    v2 = var_name(q_mid, y2, q_end)
                    variables.add(lhs_v)
                    variables.add(v1)
                    variables.add(v2)
                    productions.append(Production(lhs=lhs_v, rhs=a_tok + (v1, v2)))

    # 4. Eliminar símbolos no generadores para limpiar la gramática resultante
    generating: Set[str] = set()
    changed = True
    while changed:
        changed = False
        for prod in productions:
            if prod.lhs not in generating and all(
                (tok not in variables) or (tok in generating) for tok in prod.rhs
            ):
                generating.add(prod.lhs)
                changed = True

    clean_prods = [
        prod
        for prod in productions
        if prod.lhs in generating and all((tok not in variables) or (tok in generating) for tok in prod.rhs)
    ]
    clean_vars = (variables & generating) | {start_var}
    terminals = {
        tok
        for prod in clean_prods
        for tok in prod.rhs
        if tok not in clean_vars
    }

    # Deduplicar producciones preservando orden
    unique_prods: List[Production] = []
    seen: Set[Tuple[str, Tuple[str, ...]]] = set()
    for prod in clean_prods:
        key = (prod.lhs, prod.rhs)
        if key not in seen:
            seen.add(key)
            unique_prods.append(prod)

    cfg = ContextFreeGrammar(
        variables=clean_vars,
        terminals=terminals,
        productions=unique_prods,
        start_symbol=start_var,
    )

    return PDAToCFGResult(
        grammar=cfg,
        acceptance_treatment=treatment,
        normalized_transitions_count=len(step_transitions),
    )
