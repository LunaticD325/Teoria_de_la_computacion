import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple
import flet as ft
import flet.canvas as cv
from src.pda import PDAStep, PDATransition, PushdownAutomaton, build_anbn_pda, normalize_symbol
from src.visualizer_core import AutomatonLayout

Icons = getattr(ft, "Icons", getattr(ft, "icons", None))
Colors = getattr(ft, "Colors", getattr(ft, "colors", None))
Alignment = getattr(ft, "Alignment", getattr(ft, "alignment", None))
CENTER_ALIGN = getattr(Alignment, "CENTER", getattr(Alignment, "center", None))
PrimaryButton = getattr(ft, "ElevatedButton", getattr(ft, "Button", None))


@dataclass
class _LayoutAdapter:
    states: Set[str]
    initial_state: str
    transitions: Dict[str, Dict[str, Set[str]]]

    @classmethod
    def from_pda(cls, pda: PushdownAutomaton) -> "_LayoutAdapter":
        trans_map: Dict[str, Dict[str, Set[str]]] = {}
        for t in pda.transitions:
            trans_map.setdefault(t.source, {}).setdefault(t.label, set()).add(t.target)
        return cls(states=pda.states, initial_state=pda.initial_state, transitions=trans_map)


class PDAVisualizerWidget(ft.Column):
    NODE_RADIUS = 25.0

    def __init__(self, pda: Optional[PushdownAutomaton] = None):
        super().__init__(spacing=10)
        self.pda: PushdownAutomaton = pda or build_anbn_pda()
        self.layout = AutomatonLayout(width=760.0, height=390.0)
        self.steps: List[PDAStep] = []
        self.step_idx: int = 0
        self.dragging_state: Optional[str] = None

        self.active_state: Optional[str] = self.pda.initial_state
        self.active_transition: Optional[PDATransition] = None

        self.mode_dropdown = ft.Dropdown(
            label="Criterio de aceptación",
            width=210,
            options=[
                ft.dropdown.Option("final_state", "Por Estado Final"),
                ft.dropdown.Option("empty_stack", "Por Pila Vacía"),
                ft.dropdown.Option("both", "Estado Final y Pila Vacía"),
            ],
            value=self.pda.acceptance_mode,
        )
        self.init_stack_input = ft.TextField(
            label="Símbolo inicial pila",
            value=self.pda.initial_stack_symbol,
            width=150,
            dense=True,
        )
        self.btn_apply_cfg = ft.OutlinedButton("Aplicar config", on_click=self._on_apply_config)

        self.t_src = ft.TextField(label="Origen", width=85, dense=True)
        self.t_in = ft.TextField(label="Lee (λ)", width=85, dense=True)
        self.t_pop = ft.TextField(label="Desapila (λ)", width=105, dense=True)
        self.t_push = ft.TextField(label="Apila (λ)", width=105, dense=True)
        self.t_dst = ft.TextField(label="Destino", width=85, dense=True)
        self.t_is_final = ft.Checkbox(label="Destino final", value=False)
        self.btn_add_trans = ft.OutlinedButton("Agregar transición", icon=Icons.ADD, on_click=self._on_add_transition)

        self.chain_input = ft.TextField(label="Cadena a evaluar (Ej. aabb)", width=240, dense=True)
        self.btn_sim = PrimaryButton("Simular PDA", icon=Icons.PLAY_ARROW, on_click=self._on_simulate)
        self.btn_prev = ft.IconButton(icon=Icons.SKIP_PREVIOUS, tooltip="Paso anterior", on_click=self._on_prev, disabled=True)
        self.btn_next = ft.IconButton(icon=Icons.SKIP_NEXT, tooltip="Siguiente paso", on_click=self._on_next, disabled=True)
        self.btn_reset = ft.IconButton(icon=Icons.REPLAY, tooltip="Reiniciar", on_click=self._on_reset, disabled=True)
        self.btn_relayout = ft.OutlinedButton("Reordenar nodos", icon=Icons.REFRESH, on_click=self._on_relayout)

        self.step_info = ft.Text("", size=13, weight=ft.FontWeight.W_500)
        self.verdict_badge = ft.Text("", size=14, weight=ft.FontWeight.BOLD)

        self.stack_view_row = ft.Row(spacing=6, wrap=True)
        border_obj = ft.Border.all(1, Colors.OUTLINE) if hasattr(ft, "Border") else ft.border.all(1, Colors.OUTLINE)
        canvas_bg = Colors.SURFACE_CONTAINER_HIGHEST if hasattr(Colors, "SURFACE_CONTAINER_HIGHEST") else Colors.BLUE_GREY_900

        self.stack_panel = ft.Container(
            content=ft.Column(
                [
                    ft.Text("Estado de la Pila (Fondo -> Tope):", size=13, weight=ft.FontWeight.BOLD, color=Colors.CYAN_300),
                    self.stack_view_row,
                ],
                spacing=6,
            ),
            padding=10,
            border=border_obj,
            border_radius=8,
            bgcolor=canvas_bg,
            width=760.0,
        )

        self.canvas = cv.Canvas(shapes=[], width=self.layout.width, height=self.layout.height)
        self.gesture_detector = ft.GestureDetector(
            content=ft.Container(
                content=self.canvas,
                width=self.layout.width,
                height=self.layout.height,
                bgcolor=canvas_bg,
                border=border_obj,
                border_radius=8,
            ),
            on_pan_start=self._on_pan_start,
            on_pan_update=self._on_pan_update,
            on_pan_end=self._on_pan_end,
        )

        self.controls = [
            ft.Row(
                [
                    ft.Text("Definición y Simulación de Autómata con Pila (PDA)", size=17, weight=ft.FontWeight.BOLD),
                    self.btn_relayout,
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Row([self.mode_dropdown, self.init_stack_input, self.btn_apply_cfg], wrap=True),
            ft.Row(
                [self.t_src, self.t_in, self.t_pop, self.t_push, self.t_dst, self.t_is_final, self.btn_add_trans],
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            ft.Divider(),
            ft.Row(
                [self.chain_input, self.btn_sim, self.btn_prev, self.btn_next, self.btn_reset, self.verdict_badge],
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            self.step_info,
            self.stack_panel,
            self.gesture_detector,
        ]

        self.set_pda(self.pda, auto_update=False)

    def set_pda(self, pda: PushdownAutomaton, auto_update: bool = True):
        self.pda = pda
        self.mode_dropdown.value = pda.acceptance_mode
        self.init_stack_input.value = pda.initial_stack_symbol

        adapter = _LayoutAdapter.from_pda(pda)
        self.layout.compute_initial_positions(adapter)

        self.steps = []
        self.step_idx = 0
        self.active_state = pda.initial_state
        self.active_transition = None
        self.verdict_badge.value = ""
        self.btn_prev.disabled = True
        self.btn_next.disabled = True
        self.btn_reset.disabled = True

        self.step_info.value = (
            f"Estados: {len(pda.states)} | Inicial: {pda.initial_state} | "
            f"Finales: {', '.join(sorted(pda.final_states)) or 'Ninguno'} | "
            f"Pila inicial: {pda.initial_stack_symbol} | Criterio: {pda.acceptance_mode}"
        )
        init_stack = (pda.initial_stack_symbol,) if pda.initial_stack_symbol != "λ" else ()
        self._render_stack_blocks(init_stack)
        self._redraw(auto_update=auto_update)

    def _on_apply_config(self, e):
        self.pda.acceptance_mode = self.mode_dropdown.value or "final_state"
        sym = normalize_symbol(self.init_stack_input.value)
        self.pda.initial_stack_symbol = sym
        if sym != "λ":
            self.pda.stack_alphabet.add(sym)
        self.set_pda(self.pda, auto_update=True)

    def _on_add_transition(self, e):
        src = (self.t_src.value or "").strip()
        dst = (self.t_dst.value or "").strip()
        if not src or not dst:
            return
        inp = normalize_symbol(self.t_in.value)
        pop_s = normalize_symbol(self.t_pop.value)
        push_s = normalize_symbol(self.t_push.value)

        self.pda.states.update({src, dst})
        if inp != "λ":
            self.pda.input_alphabet.add(inp)
        if pop_s != "λ":
            self.pda.stack_alphabet.add(pop_s)
        if push_s != "λ":
            for ch in push_s:
                self.pda.stack_alphabet.add(ch)
        if self.t_is_final.value:
            self.pda.final_states.add(dst)

        self.pda.transitions.append(PDATransition(src, dst, inp, pop_s, push_s))
        self.set_pda(self.pda, auto_update=True)

    def _extract_xy(self, e) -> tuple[float, float]:
        if hasattr(e, "local_position") and e.local_position is not None:
            return float(e.local_position.x), float(e.local_position.y)
        return float(getattr(e, "local_x", 0.0)), float(getattr(e, "local_y", 0.0))

    def _on_pan_start(self, e: ft.DragStartEvent):
        px, py = self._extract_xy(e)
        for state, (sx, sy) in self.layout.positions.items():
            if math.hypot(px - sx, py - sy) <= self.NODE_RADIUS + 6:
                self.dragging_state = state
                break

    def _on_pan_update(self, e: ft.DragUpdateEvent):
        if self.dragging_state:
            px, py = self._extract_xy(e)
            self.layout.move_state(self.dragging_state, px, py, margin=self.NODE_RADIUS + 10)
            self._redraw(auto_update=True)

    def _on_pan_end(self, e: ft.DragEndEvent):
        self.dragging_state = None

    def _on_relayout(self, e):
        adapter = _LayoutAdapter.from_pda(self.pda)
        self.layout.compute_initial_positions(adapter)
        self._redraw(auto_update=True)

    def _on_simulate(self, e):
        chain = self.chain_input.value or ""
        _, self.steps = self.pda.simulate(chain)
        self.step_idx = 0
        self._sync_step(auto_update=True)

    def _on_next(self, e):
        if self.steps and self.step_idx < len(self.steps) - 1:
            self.step_idx += 1
            self._sync_step(auto_update=True)

    def _on_prev(self, e):
        if self.steps and self.step_idx > 0:
            self.step_idx -= 1
            self._sync_step(auto_update=True)

    def _on_reset(self, e):
        if self.steps:
            self.step_idx = 0
            self._sync_step(auto_update=True)

    def _render_stack_blocks(self, stack: Tuple[str, ...]):
        self.stack_view_row.controls.clear()
        if not stack:
            self.stack_view_row.controls.append(
                ft.Container(
                    content=ft.Text("λ (Pila vacía)", size=12, color=Colors.GREY_400),
                    padding=6,
                    border_radius=6,
                    bgcolor=Colors.BLUE_GREY_800,
                )
            )
            return

        for idx, sym in enumerate(stack):
            is_top = idx == len(stack) - 1
            label = f"{sym} (TOPE)" if is_top else sym
            self.stack_view_row.controls.append(
                ft.Container(
                    content=ft.Text(label, size=12, weight=ft.FontWeight.BOLD, color=Colors.WHITE),
                    padding=ft.Padding.symmetric(horizontal=10, vertical=5) if hasattr(ft, "Padding") else 6,
                    border_radius=6,
                    bgcolor=Colors.AMBER_700 if is_top else Colors.BLUE_GREY_700,
                )
            )

    def _sync_step(self, auto_update: bool = True):
        if not self.steps:
            return
        st = self.steps[self.step_idx]
        total = len(self.steps) - 1

        self.active_state = st.state
        self.active_transition = st.transition_used

        self.btn_prev.disabled = self.step_idx <= 0
        self.btn_next.disabled = self.step_idx >= total
        self.btn_reset.disabled = total == 0 and self.step_idx == 0

        rem_txt = st.remaining_input if st.remaining_input else "λ (fin)"
        self.step_info.value = (
            f"Paso {st.step}/{total} | Estado: {st.state} | Entrada pendiente: [{rem_txt}] | "
            f"Tope: {st.stack_top} | Acción: {st.operation_desc}"
        )

        if st.is_final_step:
            if st.accepted:
                self.verdict_badge.value = "✔ CADENA ACEPTADA"
                self.verdict_badge.color = Colors.GREEN_400
            else:
                self.verdict_badge.value = "✘ CADENA RECHAZADA"
                self.verdict_badge.color = Colors.RED_400
        else:
            self.verdict_badge.value = ""

        self._render_stack_blocks(st.stack)
        self._redraw(auto_update=auto_update)

    def _group_transitions(self) -> Dict[Tuple[str, str], List[PDATransition]]:
        grouped: Dict[Tuple[str, str], List[PDATransition]] = {}
        for t in self.pda.transitions:
            grouped.setdefault((t.source, t.target), []).append(t)
        return grouped

    def _draw_arrowhead(self, shapes: list, tip_x: float, tip_y: float, angle: float, color: str):
        arrow_len = 10.0
        spread = math.pi / 7.0
        x1 = tip_x - arrow_len * math.cos(angle - spread)
        y1 = tip_y - arrow_len * math.sin(angle - spread)
        x2 = tip_x - arrow_len * math.cos(angle + spread)
        y2 = tip_y - arrow_len * math.sin(angle + spread)
        shapes.append(
            cv.Path(
                elements=[
                    cv.Path.MoveTo(tip_x, tip_y),
                    cv.Path.LineTo(x1, y1),
                    cv.Path.LineTo(x2, y2),
                    cv.Path.Close(),
                ],
                paint=ft.Paint(color=color, style=ft.PaintingStyle.FILL),
            )
        )

    def _redraw(self, auto_update: bool = True):
        shapes = []
        positions = self.layout.positions
        grouped = self._group_transitions()
        r = self.NODE_RADIUS

        init_st = self.pda.initial_state
        if init_st in positions:
            ix, iy = positions[init_st]
            start_x = ix - r - 28.0
            end_x = ix - r - 2.0
            shapes.append(cv.Line(start_x, iy, end_x, iy, paint=ft.Paint(color=Colors.CYAN_400, stroke_width=2.5)))
            self._draw_arrowhead(shapes, end_x, iy, 0.0, Colors.CYAN_400)

        for (u, v), tlist in grouped.items():
            if u not in positions or v not in positions:
                continue
            is_active = self.active_transition is not None and (
                self.active_transition.source == u and self.active_transition.target == v
            )
            edge_color = Colors.AMBER_400 if is_active else Colors.LIGHT_BLUE_200
            line_color = Colors.AMBER_400 if is_active else Colors.GREY_300
            stroke_w = 3.0 if is_active else 1.6
            paint = ft.Paint(color=line_color, stroke_width=stroke_w, style=ft.PaintingStyle.STROKE)

            x1, y1 = positions[u]
            x2, y2 = positions[v]

            if u == v:
                loop_top = y1 - r - 38.0
                c1x, c1y = x1 - 26.0, loop_top
                c2x, c2y = x1 + 26.0, loop_top
                sx, sy = x1 - 10.0, y1 - r + 2.0
                ex, ey = x1 + 10.0, y1 - r + 2.0

                shapes.append(
                    cv.Path(
                        elements=[cv.Path.MoveTo(sx, sy), cv.Path.CubicTo(c1x, c1y, c2x, c2y, ex, ey)],
                        paint=paint,
                    )
                )
                self._draw_arrowhead(shapes, ex, ey, math.pi / 2.5, line_color)
                for idx_lbl, t_item in enumerate(tlist):
                    lbl_c = Colors.AMBER_300 if t_item == self.active_transition else edge_color
                    shapes.append(
                        cv.Text(
                            x1,
                            loop_top - 10.0 - (idx_lbl * 15.0),
                            t_item.label,
                            alignment=CENTER_ALIGN,
                            style=ft.TextStyle(size=11, weight=ft.FontWeight.BOLD, color=lbl_c),
                        )
                    )
            else:
                dx = x2 - x1
                dy = y2 - y1
                dist = math.hypot(dx, dy)
                if dist < 1e-3:
                    continue
                ux, uy = dx / dist, dy / dist
                px, py = -uy, ux
                has_reverse = (v, u) in grouped
                curve_offset = 30.0 if has_reverse else 0.0

                mid_x = (x1 + x2) / 2.0 + px * curve_offset
                mid_y = (y1 + y2) / 2.0 + py * curve_offset

                ang_start = math.atan2(mid_y - y1, mid_x - x1)
                ang_end = math.atan2(y2 - mid_y, x2 - mid_x)

                sx = x1 + r * math.cos(ang_start)
                sy = y1 + r * math.sin(ang_start)
                ex = x2 - r * math.cos(ang_end)
                ey = y2 - r * math.sin(ang_end)

                if has_reverse:
                    shapes.append(
                        cv.Path(
                            elements=[cv.Path.MoveTo(sx, sy), cv.Path.QuadraticTo(mid_x, mid_y, ex, ey)],
                            paint=paint,
                        )
                    )
                else:
                    shapes.append(cv.Line(sx, sy, ex, ey, paint=paint))

                self._draw_arrowhead(shapes, ex, ey, ang_end, line_color)

                base_lx = (x1 + x2) / 2.0 + px * (curve_offset * 0.65 + 14.0)
                base_ly = (y1 + y2) / 2.0 + py * (curve_offset * 0.65 + 14.0)
                for idx_lbl, t_item in enumerate(tlist):
                    lbl_c = Colors.AMBER_300 if t_item == self.active_transition else edge_color
                    shapes.append(
                        cv.Text(
                            base_lx,
                            base_ly + (idx_lbl * 14.0),
                            t_item.label,
                            alignment=CENTER_ALIGN,
                            style=ft.TextStyle(size=11, weight=ft.FontWeight.BOLD, color=lbl_c),
                        )
                    )

        for state, (sx, sy) in positions.items():
            is_active = state == self.active_state
            is_final = state in self.pda.final_states

            fill_color = Colors.AMBER_700 if is_active else Colors.BLUE_GREY_900
            border_color = Colors.AMBER_300 if is_active else Colors.LIGHT_BLUE_300

            shapes.append(cv.Circle(x=sx, y=sy, radius=r, paint=ft.Paint(color=fill_color, style=ft.PaintingStyle.FILL)))
            shapes.append(
                cv.Circle(
                    x=sx, y=sy, radius=r, paint=ft.Paint(color=border_color, stroke_width=2.5, style=ft.PaintingStyle.STROKE)
                )
            )
            if is_final:
                shapes.append(
                    cv.Circle(
                        x=sx,
                        y=sy,
                        radius=r - 5.0,
                        paint=ft.Paint(color=border_color, stroke_width=1.8, style=ft.PaintingStyle.STROKE),
                    )
                )
            shapes.append(
                cv.Text(
                    sx,
                    sy,
                    state,
                    alignment=CENTER_ALIGN,
                    style=ft.TextStyle(size=12, weight=ft.FontWeight.BOLD, color=Colors.WHITE),
                )
            )

        self.canvas.shapes = shapes
        if auto_update:
            self.update()
