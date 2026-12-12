"""Interfaz gráfica Flet para la Práctica 8: Máquinas de Turing y MTU."""
from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

import flet as ft
import flet.canvas as cv

from src.jff_tm_io import load_tm_from_jff
from src.turing import (
    TMRunResult,
    TMStepSnapshot,
    TMTransition,
    TuringMachine,
    encode_tm_for_universal,
    run_universal_tm,
)

Colors = getattr(ft, "Colors", getattr(ft, "colors", None))


def _default_tm() -> TuringMachine:
    """Ejemplo precargado: reconocedor de L = {0^n 1^n | n >= 1}."""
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
    transitions = [TuringMachine.parse_transition_line(r, "B") for r in rules]
    return TuringMachine(
        states=["q0", "q1", "q2", "q3", "q4"],
        input_alphabet=["0", "1"],
        tape_alphabet=["0", "1", "X", "Y", "B"],
        transitions=transitions,
        initial_state="q0",
        blank_symbol="B",
        accept_states=["q4"],
    )


def build_turing_tab(page: ft.Page) -> ft.Control:
    """Construye la pestaña 7: Máquinas de Turing (Práctica 8)."""
    initial_tm = _default_tm()
    initial_run = initial_tm.run("0011", max_steps=500)

    state = {
        "tm": initial_tm,
        "run": initial_run,
        "step_idx": 0,
    }

    # --- Campos de definición (2.1) ---
    states_input = ft.TextField(label="Estados Q (coma)", value="q0, q1, q2, q3, q4", width=230)
    sigma_input = ft.TextField(label="Alfabeto entrada Σ", value="0, 1", width=160)
    gamma_input = ft.TextField(label="Alfabeto cinta Γ", value="0, 1, X, Y, B", width=200)
    blank_input = ft.TextField(label="Blanco B", value="B", width=90)
    q0_input = ft.TextField(label="Inicial q0", value="q0", width=100)
    accept_input = ft.TextField(label="Aceptación F", value="q4", width=140)

    transitions_input = ft.TextField(
        label="Transiciones (estado, leído > siguiente, escrito, L|R)",
        value="\n".join(t.format_rule() for t in initial_tm.transitions),
        multiline=True,
        min_lines=6,
        max_lines=10,
        width=420,
    )
    def_status = ft.Text("Máquina de Turing cargada (L = {0^n 1^n | n >= 1}).", color=Colors.GREEN_400)

    # --- FilePicker para importar .jff ---
    def on_jff_picked(e: ft.FilePickerResultEvent):
        if not e.files:
            return
        path = e.files[0].path
        try:
            tm = load_tm_from_jff(path)
            state["tm"] = tm
            states_input.value = ", ".join(tm.states)
            sigma_input.value = ", ".join(tm.input_alphabet)
            gamma_input.value = ", ".join(tm.tape_alphabet)
            blank_input.value = tm.blank_symbol
            q0_input.value = tm.initial_state
            accept_input.value = ", ".join(tm.accept_states)
            transitions_input.value = "\n".join(t.format_rule() for t in tm.transitions)
            def_status.value = f"Importada desde '{e.files[0].name}' ({len(tm.states)} estados, {len(tm.transitions)} transiciones)."
            def_status.color = Colors.GREEN_400
            run_simulation()
        except Exception as err:
            def_status.value = f"Error al importar .jff: {err}"
            def_status.color = Colors.RED_400
            page.update()

    jff_picker = ft.FilePicker(on_result=on_jff_picked)
    page.overlay.append(jff_picker)

    # --- Simulación gráfica (2.2) ---
    sim_input = ft.TextField(label="Cadena de entrada", value="0011", width=220)
    max_steps_input = ft.TextField(label="Límite pasos", value="500", width=110)
    sim_banner = ft.Text("", weight=ft.FontWeight.BOLD)
    step_info_text = ft.Text("", size=13, color=Colors.BLUE_200)
    tape_row = ft.Row([], scroll=ft.ScrollMode.AUTO)
    id_history_field = ft.TextField(
        label="Sucesión de Descripciones Instantáneas (DI)",
        multiline=True,
        read_only=True,
        min_lines=4,
        max_lines=7,
        width=520,
    )

    canvas_width = 760
    canvas_height = 290
    tm_canvas = cv.Canvas(shapes=[], width=canvas_width, height=canvas_height)

    def draw_tm_diagram(tm: TuringMachine, snap: TMStepSnapshot):
        shapes: List[cv.Shape] = []
        n = len(tm.states)
        if n == 0:
            tm_canvas.shapes = shapes
            return

        cx, cy = canvas_width / 2, canvas_height / 2 + 10
        rx, ry = min(290, 95 * n / 2), 95
        positions: Dict[str, Tuple[float, float]] = {}
        for idx, st_name in enumerate(tm.states):
            angle = math.pi + (2 * math.pi * idx / n)
            positions[st_name] = (cx + rx * math.cos(angle), cy + ry * math.sin(angle))

        # Agrupar transiciones por par (origen, destino)
        grouped: Dict[Tuple[str, str], List[TMTransition]] = {}
        for t in tm.transitions:
            grouped.setdefault((t.state, t.next_state), []).append(t)

        active_tr = snap.applied_transition
        node_r = 24

        for (src, dst), tr_list in grouped.items():
            x1, y1 = positions[src]
            x2, y2 = positions[dst]
            is_active = any(t == active_tr for t in tr_list)
            stroke_color = Colors.AMBER_400 if is_active else Colors.BLUE_GREY_300
            stroke_w = 3.0 if is_active else 1.5
            label_txt = " | ".join(f"{t.read_sym}/{t.write_sym},{t.move}" for t in tr_list)

            if src == dst:
                # Lazo sobre el propio estado
                shapes.append(
                    cv.Arc(
                        x=x1 - 16,
                        y=y1 - node_r - 28,
                        width=32,
                        height=32,
                        start_angle=0.4,
                        sweep_angle=5.5,
                        use_center=False,
                        paint=ft.Paint(color=stroke_color, stroke_width=stroke_w, style=ft.PaintingStyle.STROKE),
                    )
                )
                shapes.append(
                    cv.Text(
                        x=x1 - 32,
                        y=y1 - node_r - 44,
                        text=label_txt,
                        style=ft.TextStyle(size=11, color=stroke_color, weight=ft.FontWeight.BOLD if is_active else None),
                    )
                )
            else:
                dx, dy = x2 - x1, y2 - y1
                dist = math.hypot(dx, dy) or 1.0
                ux, uy = dx / dist, dy / dist
                # Desplazamiento perpendicular para distinguir aristas opuestas
                px, py = -uy * 10, ux * 10
                sx, sy = x1 + ux * node_r + px, y1 + uy * node_r + py
                ex, ey = x2 - ux * node_r + px, y2 - uy * node_r + py
                shapes.append(
                    cv.Line(
                        sx, sy, ex, ey,
                        paint=ft.Paint(color=stroke_color, stroke_width=stroke_w),
                    )
                )
                # Punta de flecha
                ang = math.atan2(ey - sy, ex - sx)
                a1, a2 = ang + 2.65, ang - 2.65
                shapes.append(
                    cv.Line(ex, ey, ex + 9 * math.cos(a1), ey + 9 * math.sin(a1), paint=ft.Paint(color=stroke_color, stroke_width=stroke_w))
                )
                shapes.append(
                    cv.Line(ex, ey, ex + 9 * math.cos(a2), ey + 9 * math.sin(a2), paint=ft.Paint(color=stroke_color, stroke_width=stroke_w))
                )
                mx, my = (sx + ex) / 2 + px * 0.9, (sy + ey) / 2 + py * 0.9 - 8
                shapes.append(
                    cv.Text(
                        x=mx - 20,
                        y=my,
                        text=label_txt,
                        style=ft.TextStyle(size=11, color=stroke_color, weight=ft.FontWeight.BOLD if is_active else None),
                    )
                )

        # Dibujar nodos
        for st_name, (nx, ny) in positions.items():
            is_curr = st_name == snap.state
            fill = Colors.AMBER_700 if is_curr else Colors.BLUE_900
            border = Colors.AMBER_300 if is_curr else Colors.BLUE_300
            shapes.append(cv.Circle(nx, ny, node_r, paint=ft.Paint(color=fill, style=ft.PaintingStyle.FILL)))
            shapes.append(cv.Circle(nx, ny, node_r, paint=ft.Paint(color=border, stroke_width=2.5, style=ft.PaintingStyle.STROKE)))
            if st_name in tm.accept_states:
                shapes.append(cv.Circle(nx, ny, node_r - 4, paint=ft.Paint(color=border, stroke_width=1.5, style=ft.PaintingStyle.STROKE)))
            if st_name == tm.initial_state:
                shapes.append(cv.Line(nx - node_r - 18, ny, nx - node_r, ny, paint=ft.Paint(color=Colors.CYAN_300, stroke_width=2.5)))
            shapes.append(
                cv.Text(
                    x=nx - 10,
                    y=ny - 8,
                    text=st_name,
                    style=ft.TextStyle(size=12, color=Colors.WHITE, weight=ft.FontWeight.BOLD),
                )
            )

        tm_canvas.shapes = shapes

    def render_snapshot():
        run_res: TMRunResult = state["run"]
        idx = max(0, min(state["step_idx"], len(run_res.snapshots) - 1))
        state["step_idx"] = idx
        snap = run_res.snapshots[idx]
        tm: TuringMachine = state["tm"]

        status_color = (
            Colors.GREEN_400 if run_res.status == "acepta"
            else (Colors.AMBER_400 if run_res.status == "inconcluso" else Colors.RED_400)
        )
        sim_banner.value = (
            f"Resultado final: {run_res.status.upper()} | Pasos totales: {run_res.steps} | "
            f"Cinta final: {run_res.final_tape}"
        )
        sim_banner.color = status_color
        step_info_text.value = (
            f"Paso {snap.step}/{len(run_res.snapshots) - 1} | Estado actual: {snap.state} | "
            f"Operación: {snap.action_desc}"
        )

        # Renderizar cinta con crecimiento bilateral
        keys = list(snap.tape.keys()) + [snap.head]
        left_bound = min(keys) - 2
        right_bound = max(keys) + 2
        cells = []
        for pos in range(left_bound, right_bound + 1):
            sym = snap.tape.get(pos, snap.blank)
            is_head = pos == snap.head
            cells.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text("▼" if is_head else " ", size=10, color=Colors.AMBER_300),
                            ft.Text(sym, size=15, weight=ft.FontWeight.BOLD, color=Colors.WHITE),
                            ft.Text(str(pos), size=9, color=Colors.GREY_400),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=1,
                    ),
                    width=38,
                    height=56,
                    bgcolor=Colors.AMBER_800 if is_head else Colors.BLUE_GREY_900,
                    border=ft.Border.all(2 if is_head else 1, Colors.AMBER_300 if is_head else Colors.BLUE_GREY_600),
                    border_radius=6,
                    alignment=ft.Alignment(0, 0),
                )
            )
        tape_row.controls = cells
        id_history_field.value = "\n".join(
            f"[{s.step}] {s.id_str}" for s in run_res.snapshots[: idx + 1]
        )
        draw_tm_diagram(tm, snap)

    def run_simulation(_=None):
        try:
            limit = max(1, int((max_steps_input.value or "500").strip()))
        except ValueError:
            limit = 500
        raw_w = sim_input.value or ""
        w = "" if raw_w.strip() in {"λ", "ε"} else raw_w
        state["run"] = state["tm"].run(w, max_steps=limit)
        state["step_idx"] = 0
        render_snapshot()
        page.update()

    def on_apply_definition(_):
        try:
            q_list = [s.strip() for s in (states_input.value or "").split(",") if s.strip()]
            sig_list = [s.strip() for s in (sigma_input.value or "").split(",") if s.strip()]
            gam_list = [s.strip() for s in (gamma_input.value or "").split(",") if s.strip()]
            f_list = [s.strip() for s in (accept_input.value or "").split(",") if s.strip()]
            blk = (blank_input.value or "B").strip()
            q0 = (q0_input.value or "").strip()
            rules = [
                TuringMachine.parse_transition_line(line, blk)
                for line in (transitions_input.value or "").splitlines()
                if line.strip()
            ]
            tm = TuringMachine(
                states=q_list,
                input_alphabet=sig_list,
                tape_alphabet=gam_list,
                transitions=rules,
                initial_state=q0,
                blank_symbol=blk,
                accept_states=f_list,
            )
            state["tm"] = tm
            def_status.value = f"MT válida: {len(tm.states)} estados, {len(tm.transitions)} transiciones."
            def_status.color = Colors.GREEN_400
            run_simulation()
        except Exception as err:
            def_status.value = f"Error de validación: {err}"
            def_status.color = Colors.RED_400
            page.update()

    def on_step_prev(_):
        state["step_idx"] = max(0, state["step_idx"] - 1)
        render_snapshot()
        page.update()

    def on_step_next(_):
        state["step_idx"] = min(len(state["run"].snapshots) - 1, state["step_idx"] + 1)
        render_snapshot()
        page.update()

    def on_run_all(_):
        state["step_idx"] = len(state["run"].snapshots) - 1
        render_snapshot()
        page.update()

    # --- Reporte por lotes (2.3) ---
    batch_input = ft.TextField(
        label="Cadenas de prueba (separadas por coma)",
        value="λ, 01, 0011, 000111, 001, 0101, 10",
        width=440,
    )
    batch_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Cadena")),
            ft.DataColumn(ft.Text("Resultado")),
            ft.DataColumn(ft.Text("Pasos")),
            ft.DataColumn(ft.Text("Cinta final")),
        ],
        rows=[],
    )

    def on_batch_eval(_):
        try:
            limit = max(1, int((max_steps_input.value or "500").strip()))
        except ValueError:
            limit = 500
        items = [x.strip() for x in (batch_input.value or "").split(",")]
        strings = ["" if x in {"λ", "ε", ""} else x for x in items]
        results = state["tm"].batch_run(strings, max_steps=limit)
        rows = []
        for res in results:
            disp = "λ" if res.input_str == "" else res.input_str
            col = (
                Colors.GREEN_400 if res.status == "acepta"
                else (Colors.AMBER_400 if res.status == "inconcluso" else Colors.RED_400)
            )
            rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(disp)),
                        ft.DataCell(ft.Text(res.status.upper(), color=col, weight=ft.FontWeight.BOLD)),
                        ft.DataCell(ft.Text(str(res.steps))),
                        ft.DataCell(ft.Text(res.final_tape)),
                    ]
                )
            )
        batch_table.rows = rows
        page.update()

    # --- Puntaje adicional: Máquina de Turing Universal (MTU) ---
    mtu_encoded_input = ft.TextField(
        label="Codificación <M>#<w> para la Máquina de Turing Universal",
        value=encode_tm_for_universal(initial_tm, "0011"),
        multiline=True,
        min_lines=2,
        max_lines=4,
        width=680,
    )
    mtu_result_text = ft.Text("", weight=ft.FontWeight.BOLD)

    def on_encode_current(_):
        w = "" if (sim_input.value or "").strip() in {"λ", "ε"} else (sim_input.value or "")
        mtu_encoded_input.value = encode_tm_for_universal(state["tm"], w)
        page.update()

    def on_run_mtu(_):
        try:
            res = run_universal_tm(mtu_encoded_input.value or "", max_steps=1000)
            mtu_result_text.value = (
                f"MTU -> Estado: {res.status.upper()} | Pasos: {res.steps} | Cinta final: {res.final_tape}"
            )
            mtu_result_text.color = Colors.GREEN_400 if res.status == "acepta" else Colors.RED_400
        except Exception as err:
            mtu_result_text.value = f"Error en MTU: {err}"
            mtu_result_text.color = Colors.RED_400
        page.update()

    render_snapshot()

    return ft.Column(
        [
            ft.Text("Práctica 8: Máquinas de Turing y Máquina Universal", size=20, weight=ft.FontWeight.BOLD),
            ft.Row([states_input, sigma_input, gamma_input, blank_input, q0_input, accept_input], wrap=True),
            ft.Row(
                [
                    transitions_input,
                    ft.Column(
                        [
                            ft.FilledButton("Aplicar Definición MT", on_click=on_apply_definition),
                            ft.OutlinedButton(
                                "Importar .jff (JFLAP)",
                                on_click=lambda _: jff_picker.pick_files(allowed_extensions=["jff"]),
                            ),
                        ]
                    ),
                ],
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            def_status,
            ft.Divider(),
            ft.Text("Simulación Gráfica Paso a Paso y Cinta Dinámica", size=16, weight=ft.FontWeight.BOLD),
            ft.Row(
                [
                    sim_input,
                    max_steps_input,
                    ft.FilledButton("Cargar / Reiniciar", on_click=run_simulation),
                    ft.OutlinedButton("◀ Anterior", on_click=on_step_prev),
                    ft.OutlinedButton("Siguiente ▶", on_click=on_step_next),
                    ft.OutlinedButton("⏩ Ejecutar todo", on_click=on_run_all),
                ],
                wrap=True,
            ),
            sim_banner,
            step_info_text,
            tape_row,
            ft.Row(
                [
                    ft.Container(
                        content=tm_canvas,
                        bgcolor=Colors.GREY_900,
                        border=ft.Border.all(1, Colors.BLUE_GREY_700),
                        border_radius=8,
                        padding=6,
                    ),
                    id_history_field,
                ],
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            ft.Divider(),
            ft.Text("Verificación y Reporte por Lotes", size=16, weight=ft.FontWeight.BOLD),
            ft.Row([batch_input, ft.FilledButton("Evaluar Lote", on_click=on_batch_eval)], wrap=True),
            ft.Row([batch_table], scroll=ft.ScrollMode.AUTO),
            ft.Divider(),
            ft.Text("Máquina de Turing Universal (Puntaje Adicional)", size=16, weight=ft.FontWeight.BOLD),
            ft.Row(
                [
                    ft.OutlinedButton("Codificar MT y cadena actuales (<M>#<w>)", on_click=on_encode_current),
                    ft.FilledButton("Simular en MTU", on_click=on_run_mtu),
                ],
                wrap=True,
            ),
            mtu_encoded_input,
            mtu_result_text,
        ],
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )
