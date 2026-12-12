"""Interfaz gráfica Flet para la Práctica 9: Máquina de Turing Universal."""
from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Tuple

import flet as ft
import flet.canvas as cv

from src.jff_tm_io import load_multitape_tm_from_jff, load_tm_from_jff
from src.turing import TMTransition, TuringMachine
from src.universal_tm import (
    EncodingFormatError,
    MultiTapeRunResult,
    decode_tm_binary,
    encode_tm_binary,
    simulate_utm_3tapes,
)

Colors = getattr(ft, "Colors", getattr(ft, "colors", None))


def _default_encoded_mw() -> str:
    jff_path = Path("maquinas/practica9/mt1_regular_0star1star.jff")
    if jff_path.exists():
        tm = load_tm_from_jff(jff_path)
        return encode_tm_binary(tm, "0011")
    tm = TuringMachine(
        states=["q0", "q1", "q2"],
        input_alphabet=["0", "1"],
        tape_alphabet=["0", "1", "B"],
        transitions=[
            TMTransition("q0", "0", "q0", "0", "R"),
            TMTransition("q0", "1", "q1", "1", "R"),
            TMTransition("q0", "B", "q2", "B", "S"),
            TMTransition("q1", "1", "q1", "1", "R"),
            TMTransition("q1", "B", "q2", "B", "S"),
        ],
        initial_state="q0",
        blank_symbol="B",
        accept_states=["q2"],
        allow_stay=True,
    )
    return encode_tm_binary(tm, "0011")


def build_universal_tab(page: ft.Page) -> ft.Control:
    """Construye la pestaña 8: Máquina de Turing Universal (Práctica 9)."""
    default_code = _default_encoded_mw()
    tm0, w0, _ = decode_tm_binary(default_code)
    dir0, utm0 = simulate_utm_3tapes(default_code, max_steps=500)

    state = {
        "tm": tm0,
        "w": w0,
        "direct_res": dir0,
        "utm_res": utm0,
        "step_idx": 0,
        "imported_mtu_info": "MTU de 3 cintas estándar lista (o importe mtu_universal_3cintas.jff).",
    }

    encoded_input = ft.TextField(
        label="Codificación <M, w> (cadena única)",
        value=default_code,
        multiline=True,
        min_lines=3,
        max_lines=5,
        width=760,
    )
    decode_status = ft.Text(
        f"Codificación válida: |Q|={len(tm0.states)}, Σ={tm0.input_alphabet}, Γ={tm0.tape_alphabet}, w='{w0}'.",
        color=Colors.GREEN_400,
    )
    max_steps_field = ft.TextField(label="Límite pasos", value="500", width=110)

    # Selector para importar MTU multicinta .jff
    def on_mtu_jff_picked(e: ft.FilePickerResultEvent):
        if not e.files:
            return
        try:
            mt_tm = load_multitape_tm_from_jff(e.files[0].path)
            state["imported_mtu_info"] = (
                f"MTU importada: '{e.files[0].name}' ({mt_tm.num_tapes} cintas, {len(mt_tm.states)} estados, {len(mt_tm.transitions)} transiciones)."
            )
            mtu_import_label.value = state["imported_mtu_info"]
            mtu_import_label.color = Colors.GREEN_400
        except Exception as err:
            mtu_import_label.value = f"Error al importar MTU .jff: {err}"
            mtu_import_label.color = Colors.RED_400
        page.update()

    mtu_picker = ft.FilePicker(on_result=on_mtu_jff_picked)
    page.overlay.append(mtu_picker)
    mtu_import_label = ft.Text(state["imported_mtu_info"], size=12, color=Colors.CYAN_300)

    # Tabla de transiciones reconstruidas de M (3.1)
    delta_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Estado")),
            ft.DataColumn(ft.Text("Lee")),
            ft.DataColumn(ft.Text("Siguiente")),
            ft.DataColumn(ft.Text("Escribe")),
            ft.DataColumn(ft.Text("Mov.")),
        ],
        rows=[],
    )

    # Lienzo de diagrama de M reconstruida
    cw, ch = 560, 260
    decoded_canvas = cv.Canvas(shapes=[], width=cw, height=ch)

    def draw_decoded_tm(tm: TuringMachine):
        shapes: List[cv.Shape] = []
        n = len(tm.states)
        if n == 0:
            decoded_canvas.shapes = shapes
            return
        cx, cy = cw / 2, ch / 2 + 8
        rx, ry = min(210, 75 * n / 2), 82
        pos: Dict[str, Tuple[float, float]] = {}
        for i, st in enumerate(tm.states):
            ang = math.pi + (2 * math.pi * i / n)
            pos[st] = (cx + rx * math.cos(ang), cy + ry * math.sin(ang))

        grouped: Dict[Tuple[str, str], List[TMTransition]] = {}
        for t in tm.transitions:
            grouped.setdefault((t.state, t.next_state), []).append(t)

        r = 21
        for (src, dst), trs in grouped.items():
            x1, y1 = pos[src]
            x2, y2 = pos[dst]
            lbl = " | ".join(f"{t.read_sym}/{t.write_sym},{t.move}" for t in trs)
            if src == dst:
                shapes.append(
                    cv.Arc(
                        x=x1 - 14, y=y1 - r - 24, width=28, height=28,
                        start_angle=0.4, sweep_angle=5.5, use_center=False,
                        paint=ft.Paint(color=Colors.CYAN_300, stroke_width=1.5, style=ft.PaintingStyle.STROKE),
                    )
                )
                shapes.append(cv.Text(x=x1 - 26, y=y1 - r - 38, text=lbl, style=ft.TextStyle(size=10, color=Colors.CYAN_200)))
            else:
                dx, dy = x2 - x1, y2 - y1
                dist = math.hypot(dx, dy) or 1.0
                ux, uy = dx / dist, dy / dist
                px, py = -uy * 8, ux * 8
                sx, sy = x1 + ux * r + px, y1 + uy * r + py
                ex, ey = x2 - ux * r + px, y2 - uy * r + py
                shapes.append(cv.Line(sx, sy, ex, ey, paint=ft.Paint(color=Colors.BLUE_GREY_300, stroke_width=1.5)))
                ang = math.atan2(ey - sy, ex - sx)
                shapes.append(cv.Line(ex, ey, ex + 8 * math.cos(ang + 2.65), ey + 8 * math.sin(ang + 2.65), paint=ft.Paint(color=Colors.BLUE_GREY_300, stroke_width=1.5)))
                shapes.append(cv.Line(ex, ey, ex + 8 * math.cos(ang - 2.65), ey + 8 * math.sin(ang - 2.65), paint=ft.Paint(color=Colors.BLUE_GREY_300, stroke_width=1.5)))
                shapes.append(cv.Text(x=(sx + ex) / 2 + px - 16, y=(sy + ey) / 2 + py - 6, text=lbl, style=ft.TextStyle(size=10, color=Colors.WHITE)))

        for st, (nx, ny) in pos.items():
            shapes.append(cv.Circle(nx, ny, r, paint=ft.Paint(color=Colors.INDIGO_900, style=ft.PaintingStyle.FILL)))
            shapes.append(cv.Circle(nx, ny, r, paint=ft.Paint(color=Colors.CYAN_300, stroke_width=2, style=ft.PaintingStyle.STROKE)))
            if st in tm.accept_states:
                shapes.append(cv.Circle(nx, ny, r - 4, paint=ft.Paint(color=Colors.GREEN_300, stroke_width=1.5, style=ft.PaintingStyle.STROKE)))
            if st == tm.initial_state:
                shapes.append(cv.Line(nx - r - 15, ny, nx - r, ny, paint=ft.Paint(color=Colors.AMBER_300, stroke_width=2)))
            shapes.append(cv.Text(x=nx - 9, y=ny - 7, text=st, style=ft.TextStyle(size=11, color=Colors.WHITE, weight=ft.FontWeight.BOLD)))

        decoded_canvas.shapes = shapes

    def refresh_decoded_view():
        tm: TuringMachine = state["tm"]
        delta_table.rows = [
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(t.state)),
                    ft.DataCell(ft.Text(t.read_sym)),
                    ft.DataCell(ft.Text(t.next_state)),
                    ft.DataCell(ft.Text(t.write_sym)),
                    ft.DataCell(ft.Text(t.move)),
                ]
            )
            for t in tm.transitions
        ]
        draw_decoded_tm(tm)

    # Controles de simulación multicinta de la MTU (3.2)
    comparison_banner = ft.Text("", weight=ft.FontWeight.BOLD)
    step_label = ft.Text("", size=13, color=Colors.BLUE_200)
    tape1_row = ft.Row([], scroll=ft.ScrollMode.AUTO)
    tape2_row = ft.Row([], scroll=ft.ScrollMode.AUTO)
    tape3_row = ft.Row([], scroll=ft.ScrollMode.AUTO)

    def _build_tape_cells(tape: Dict[int, str], head: int, blank: str, max_span: int = 34) -> List[ft.Control]:
        keys = sorted(set(tape.keys()) | {head})
        left = min(keys) - 1
        right = max(keys) + 1
        if right - left > max_span:
            left = max(left, head - max_span // 2)
            right = left + max_span
        cells = []
        for idx in range(left, right + 1):
            sym = tape.get(idx, blank)
            is_h = idx == head
            cells.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text("▼" if is_h else " ", size=9, color=Colors.AMBER_300),
                            ft.Text(sym, size=13, weight=ft.FontWeight.BOLD, color=Colors.WHITE),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=0,
                    ),
                    width=30,
                    height=42,
                    bgcolor=Colors.AMBER_800 if is_h else Colors.BLUE_GREY_900,
                    border=ft.Border.all(2 if is_h else 1, Colors.AMBER_300 if is_h else Colors.BLUE_GREY_600),
                    border_radius=5,
                    alignment=ft.Alignment(0, 0),
                )
            )
        return cells

    def render_utm_step():
        utm_res: MultiTapeRunResult = state["utm_res"]
        dir_res = state["direct_res"]
        idx = max(0, min(state["step_idx"], len(utm_res.snapshots) - 1))
        state["step_idx"] = idx
        snap = utm_res.snapshots[idx]

        match_ok = utm_res.status == dir_res.status
        comparison_banner.value = (
            f"Resultado MTU: {utm_res.status.upper()} ({utm_res.steps} pasos)  ||  "
            f"Simulación directa M(w): {dir_res.status.upper()} ({dir_res.steps} pasos)  ->  "
            f"{'COINCIDEN ✔' if match_ok else 'DIFIEREN ✘'}"
        )
        comparison_banner.color = Colors.GREEN_400 if match_ok else Colors.RED_400
        step_label.value = (
            f"Paso MTU {snap.step}/{len(utm_res.snapshots) - 1} | Estado MTU: {snap.state} | {snap.action_desc}"
        )
        tape1_row.controls = _build_tape_cells(snap.tapes[0], snap.heads[0], "B", max_span=36)
        tape2_row.controls = _build_tape_cells(snap.tapes[1], snap.heads[1], snap.blank, max_span=28)
        tape3_row.controls = _build_tape_cells(snap.tapes[2], snap.heads[2], "B", max_span=20)

    def on_decode_and_simulate(_=None):
        try:
            limit = max(1, int((max_steps_field.value or "500").strip()))
        except ValueError:
            limit = 500
        try:
            raw_code = encoded_input.value or ""
            tm, w, _ = decode_tm_binary(raw_code)
            dir_res, utm_res = simulate_utm_3tapes(raw_code, max_steps=limit)
            state["tm"] = tm
            state["w"] = w
            state["direct_res"] = dir_res
            state["utm_res"] = utm_res
            state["step_idx"] = 0
            decode_status.value = (
                f"Decodificación exitosa: Q={tm.states}, Σ={tm.input_alphabet}, Γ={tm.tape_alphabet}, "
                f"F={tm.accept_states}, entrada w='{w or 'λ'}'."
            )
            decode_status.color = Colors.GREEN_400
            refresh_decoded_view()
            render_utm_step()
        except EncodingFormatError as err:
            decode_status.value = f"Codificación mal formada: {err}"
            decode_status.color = Colors.RED_400
        except Exception as err:
            decode_status.value = f"Error: {err}"
            decode_status.color = Colors.RED_400
        page.update()

    def load_preset_jff(jff_file: str, w: str):
        p = Path("maquinas/practica9") / jff_file
        if p.exists():
            tm = load_tm_from_jff(p)
            encoded_input.value = encode_tm_binary(tm, w)
            on_decode_and_simulate()

    refresh_decoded_view()
    render_utm_step()

    return ft.Column(
        [
            ft.Text("Práctica 9: Máquina de Turing Universal (MTU)", size=20, weight=ft.FontWeight.BOLD),
            ft.Row(
                [
                    ft.OutlinedButton("Ejemplo MT1 (0*1*): '0011'", on_click=lambda _: load_preset_jff("mt1_regular_0star1star.jff", "0011")),
                    ft.OutlinedButton("Ejemplo MT2 (Palíndromo): '0110'", on_click=lambda _: load_preset_jff("mt2_palindromos.jff", "0110")),
                    ft.OutlinedButton("Ejemplo MT3 (Suma): '11+1=111'", on_click=lambda _: load_preset_jff("mt3_suma_unaria.jff", "11+1=111")),
                    ft.OutlinedButton(
                        "Importar MTU .jff (JFLAP)",
                        on_click=lambda _: mtu_picker.pick_files(allowed_extensions=["jff"]),
                    ),
                ],
                wrap=True,
            ),
            mtu_import_label,
            ft.Row(
                [
                    encoded_input,
                    ft.Column(
                        [
                            max_steps_field,
                            ft.FilledButton("Decodificar y Simular MTU", on_click=on_decode_and_simulate),
                        ]
                    ),
                ],
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            decode_status,
            ft.Divider(),
            ft.Text("Máquina M Reconstruida (Tabla δ y Diagrama)", size=16, weight=ft.FontWeight.BOLD),
            ft.Row(
                [
                    ft.Container(
                        content=decoded_canvas,
                        bgcolor=Colors.GREY_900,
                        border=ft.Border.all(1, Colors.BLUE_GREY_700),
                        border_radius=8,
                        padding=6,
                    ),
                    ft.Container(
                        content=ft.Column([delta_table], scroll=ft.ScrollMode.AUTO, height=260),
                        border=ft.Border.all(1, Colors.BLUE_GREY_700),
                        border_radius=8,
                        padding=6,
                    ),
                ],
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            ft.Divider(),
            ft.Text("Simulación Multicinta Paso a Paso (MTU vs. Directa)", size=16, weight=ft.FontWeight.BOLD),
            ft.Row(
                [
                    ft.OutlinedButton("◀ Anterior", on_click=lambda _: (state.update(step_idx=max(0, state["step_idx"] - 1)), render_utm_step(), page.update())),
                    ft.OutlinedButton("Siguiente ▶", on_click=lambda _: (state.update(step_idx=min(len(state["utm_res"].snapshots) - 1, state["step_idx"] + 1)), render_utm_step(), page.update())),
                    ft.OutlinedButton("⏩ Final", on_click=lambda _: (state.update(step_idx=len(state["utm_res"].snapshots) - 1), render_utm_step(), page.update())),
                ],
                wrap=True,
            ),
            comparison_banner,
            step_label,
            ft.Text("Cinta 1 — Descripción codificada <M>:", size=12, weight=ft.FontWeight.BOLD),
            tape1_row,
            ft.Text("Cinta 2 — Cinta de trabajo (entrada w / resultado):", size=12, weight=ft.FontWeight.BOLD),
            tape2_row,
            ft.Text("Cinta 3 — Estado actual de M (en unario):", size=12, weight=ft.FontWeight.BOLD),
            tape3_row,
        ],
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )
