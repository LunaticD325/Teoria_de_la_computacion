from collections import deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple
import xml.etree.ElementTree as ET


LAMBDA_SYMBOLS = {"", "lambda", "λ", "ε", "eps"}


def normalize_symbol(sym: Optional[str]) -> str:
    if sym is None:
        return "λ"
    s = sym.strip()
    return "λ" if s in LAMBDA_SYMBOLS else s


@dataclass(frozen=True)
class PDATransition:
    source: str
    target: str
    input_sym: str   # "λ" si no consume entrada
    pop_sym: str     # "λ" si no desapila
    push_str: str    # "λ" si no apila; cadena donde el primer carácter queda en el tope

    @property
    def label(self) -> str:
        return f"{self.input_sym}, {self.pop_sym} / {self.push_str}"


@dataclass
class PDAStep:
    step: int
    state: str
    read_prefix: str
    remaining_input: str
    stack: Tuple[str, ...]          # Fondo en índice 0, tope en índice -1
    transition_used: Optional[PDATransition]
    operation_desc: str
    accepted: bool = False
    is_final_step: bool = False

    @property
    def stack_top(self) -> str:
        return self.stack[-1] if self.stack else "λ (vacía)"

    @property
    def stack_str(self) -> str:
        return "".join(self.stack) if self.stack else "λ (vacía)"


@dataclass
class PushdownAutomaton:
    states: Set[str]
    input_alphabet: Set[str]
    stack_alphabet: Set[str]
    transitions: List[PDATransition]
    initial_state: str
    initial_stack_symbol: str = "Z"
    final_states: Set[str] = field(default_factory=set)
    acceptance_mode: str = "final_state"  # "final_state", "empty_stack", "both"

    def _is_accepting_config(self, state: str, idx: int, n: int, stack: Tuple[str, ...]) -> bool:
        if idx != n:
            return False
        if self.acceptance_mode == "final_state":
            return state in self.final_states
        if self.acceptance_mode == "empty_stack":
            return len(stack) == 0
        if self.acceptance_mode == "both":
            return (state in self.final_states) and (len(stack) == 0)
        raise ValueError(f"Criterio de aceptación no válido: {self.acceptance_mode}")

    def _apply_stack_op(self, stack: Tuple[str, ...], pop_sym: str, push_str: str) -> Optional[Tuple[str, ...]]:
        lst = list(stack)
        if pop_sym != "λ":
            if not lst or lst[-1] != pop_sym:
                return None
            lst.pop()
        if push_str != "λ":
            for ch in reversed(push_str):
                lst.append(ch)
        return tuple(lst)

    def _describe_operation(self, t: PDATransition) -> str:
        if t.pop_sym == "λ" and t.push_str == "λ":
            return "nop (sin cambio en pila)"
        if t.pop_sym == "λ" and t.push_str != "λ":
            return f"push({t.push_str})"
        if t.pop_sym != "λ" and t.push_str == "λ":
            return f"pop({t.pop_sym})"
        if t.pop_sym == t.push_str:
            return f"mantener tope ({t.pop_sym})"
        return f"pop({t.pop_sym}) -> push({t.push_str})"

    def simulate(self, input_string: str, max_configs: int = 5000) -> Tuple[bool, List[PDAStep]]:
        n = len(input_string)
        init_stack = (self.initial_stack_symbol,) if self.initial_stack_symbol != "λ" else ()
        init_cfg = (self.initial_state, 0, init_stack)

        parent: Dict[Tuple[str, int, Tuple[str, ...]], Tuple[Optional[Tuple[str, int, Tuple[str, ...]]], Optional[PDATransition]]] = {
            init_cfg: (None, None)
        }
        queue = deque([init_cfg])
        best_cfg = init_cfg
        visited_count = 0

        while queue and visited_count < max_configs:
            curr_cfg = queue.popleft()
            visited_count += 1
            curr_state, idx, stack = curr_cfg

            if idx > best_cfg[1] or (idx == best_cfg[1] and len(stack) < len(best_cfg[2])):
                best_cfg = curr_cfg

            if self._is_accepting_config(curr_state, idx, n, stack):
                return True, self._reconstruct_steps(input_string, curr_cfg, parent, accepted=True)

            for t in self.transitions:
                if t.source != curr_state:
                    continue

                if t.input_sym == "λ":
                    next_idx = idx
                else:
                    if idx >= n or input_string[idx] != t.input_sym:
                        continue
                    next_idx = idx + 1

                next_stack = self._apply_stack_op(stack, t.pop_sym, t.push_str)
                if next_stack is None:
                    continue

                next_cfg = (t.target, next_idx, next_stack)
                if next_cfg not in parent:
                    parent[next_cfg] = (curr_cfg, t)
                    queue.append(next_cfg)

        return False, self._reconstruct_steps(input_string, best_cfg, parent, accepted=False)

    def _reconstruct_steps(
        self,
        input_string: str,
        end_cfg: Tuple[str, int, Tuple[str, ...]],
        parent: Dict[Tuple[str, int, Tuple[str, ...]], Tuple[Optional[Tuple[str, int, Tuple[str, ...]]], Optional[PDATransition]]],
        accepted: bool,
    ) -> List[PDAStep]:
        chain: List[Tuple[Tuple[str, int, Tuple[str, ...]], Optional[PDATransition]]] = []
        cursor: Optional[Tuple[str, int, Tuple[str, ...]]] = end_cfg
        while cursor is not None:
            prev_cfg, trans = parent[cursor]
            chain.append((cursor, trans))
            cursor = prev_cfg
        chain.reverse()

        steps: List[PDAStep] = []
        total = len(chain)
        for i, (cfg, trans) in enumerate(chain):
            st, idx, stk = cfg
            is_last = i == total - 1
            op_desc = "Configuración inicial" if trans is None else self._describe_operation(trans)
            steps.append(
                PDAStep(
                    step=i,
                    state=st,
                    read_prefix=input_string[:idx],
                    remaining_input=input_string[idx:],
                    stack=stk,
                    transition_used=trans,
                    operation_desc=op_desc,
                    accepted=accepted if is_last else False,
                    is_final_step=is_last,
                )
            )
        return steps

    @classmethod
    def from_jff_string(cls, xml_content: str, acceptance_mode: str = "final_state") -> "PushdownAutomaton":
        root = ET.fromstring(xml_content)
        type_elem = root.find("type")
        if type_elem is not None and type_elem.text and type_elem.text.strip() != "pda":
            raise ValueError(f"El archivo JFLAP es de tipo '{type_elem.text}', se esperaba 'pda'.")

        automaton_node = root.find("automaton")
        if automaton_node is None:
            raise ValueError("El archivo XML no contiene una etiqueta <automaton>.")

        states: Set[str] = set()
        initial_state: Optional[str] = None
        final_states: Set[str] = set()
        id_to_name: Dict[str, str] = {}

        for state_elem in automaton_node.findall("state"):
            sid = state_elem.attrib.get("id", "")
            sname = state_elem.attrib.get("name", f"q{sid}")
            id_to_name[sid] = sname
            states.add(sname)
            if state_elem.find("initial") is not None:
                initial_state = sname
            if state_elem.find("final") is not None:
                final_states.add(sname)

        transitions: List[PDATransition] = []
        input_alphabet: Set[str] = set()
        stack_alphabet: Set[str] = {"Z"}

        for trans_elem in automaton_node.findall("transition"):
            from_id = trans_elem.findtext("from", default="")
            to_id = trans_elem.findtext("to", default="")
            read_sym = normalize_symbol(trans_elem.findtext("read"))
            pop_sym = normalize_symbol(trans_elem.findtext("pop"))
            push_str = normalize_symbol(trans_elem.findtext("push"))

            if read_sym != "λ":
                input_alphabet.add(read_sym)
            if pop_sym != "λ":
                stack_alphabet.add(pop_sym)
            if push_str != "λ":
                for ch in push_str:
                    stack_alphabet.add(ch)

            transitions.append(
                PDATransition(
                    source=id_to_name[from_id],
                    target=id_to_name[to_id],
                    input_sym=read_sym,
                    pop_sym=pop_sym,
                    push_str=push_str,
                )
            )

        return cls(
            states=states,
            input_alphabet=input_alphabet,
            stack_alphabet=stack_alphabet,
            transitions=transitions,
            initial_state=initial_state or "q0",
            initial_stack_symbol="Z",
            final_states=final_states,
            acceptance_mode=acceptance_mode,
        )


def build_anbn_pda() -> PushdownAutomaton:
    transitions = [
        PDATransition("q0", "q0", "a", "X", "YX"),
        PDATransition("q0", "q0", "a", "Y", "YY"),
        PDATransition("q0", "q1", "b", "Y", "λ"),
        PDATransition("q1", "q1", "b", "Y", "λ"),
        PDATransition("q1", "q2", "λ", "X", "X"),
    ]
    return PushdownAutomaton(
        states={"q0", "q1", "q2"},
        input_alphabet={"a", "b"},
        stack_alphabet={"X", "Y"},
        transitions=transitions,
        initial_state="q0",
        initial_stack_symbol="X",
        final_states={"q2"},
        acceptance_mode="final_state",
    )
