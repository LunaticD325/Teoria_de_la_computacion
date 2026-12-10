"""Interfaz gráfica Flet para la Práctica 7: Equivalencia GIC <-> ADP."""
from __future__ import annotations

import flet as ft

from src.equivalence import (
    ContextFreeGrammar,
    batch_compare,
    cfg_to_pda,
    compare_string,
    pda_to_cfg,
)
from src.pda_visualizer import PDAVisualizerWidget

Colors = getattr(ft, "Colors", getattr(ft, "colors", None))


def build_equivalence_tab(page: ft.Page) -> ft.Control:
    """Construye la pestaña 6: Equivalencia entre GIC y ADP (Práctica 7)."""
    default_grammar_text = "S -> a S b | λ"
    initial_cfg = ContextFreeGrammar.from_text(default_grammar_text)
    initial_conv = cfg_to_pda(initial_cfg)

    state = {
        "cfg": initial_cfg,
        "conv": initial_conv,
    }

    pda_widget = PDAVisualizerWidget(pda=initial_conv.pda)

    grammar_input = ft.TextField(
        label="Gramática Independiente del Contexto (una variable en el lado izquierdo)",
        value=default_grammar_text,
        multiline=True,
        min_lines=4,
        max_lines=7,
        width=420,
    )
    start_symbol_input = ft.TextField(
        label="Símbolo inicial (opcional)",
        value="S",
        width=160,
    )
    status_banner = ft.Text(
        "GIC convertida a ADP correctamente.",
        color=Colors.GREEN_400,
    )
    acceptance_info = ft.Text(
        initial_conv.acceptance_explanation,
        size=13,
        color=Colors.BLUE_200,
    )

    correspondence_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("#")),
            ft.DataColumn(ft.Text("Tipo")),
            ft.DataColumn(ft.Text("Origen (GIC / Terminal)")),
            ft.DataColumn(ft.Text("Transición ADP")),
        ],
        rows=[],
    )

    def refresh_correspondences():
        rows = []
        for item in state["conv"].correspondences:
            t = item.transition
            trans_str = f"δ({t.source}, {t.input_sym}, {t.pop_sym}) -> ({t.target}, {t.push_str})"
            rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Container(
                                content=ft.Text(str(item.step_num), color=Colors.WHITE, weight=ft.FontWeight.BOLD),
                                bgcolor=item.color_hex,
                                padding=ft.Padding.symmetric(horizontal=8, vertical=2),
                                border_radius=6,
                            )
                        ),
                        ft.DataCell(ft.Text(item.category)),
                        ft.DataCell(ft.Text(item.source_rule)),
                        ft.DataCell(ft.Text(trans_str)),
                    ]
                )
            )
        correspondence_table.rows = rows

    refresh_correspondences()

    def on_convert_cfg(_):
        try:
            start_sym = start_symbol_input.value.strip() or None
            cfg = ContextFreeGrammar.from_text(grammar_input.value or "", start_symbol=start_sym)
            conv = cfg_to_pda(cfg)
            state["cfg"] = cfg
            state["conv"] = conv
            pda_widget.set_pda(conv.pda)
            acceptance_info.value = conv.acceptance_explanation
            refresh_correspondences()
            status_banner.value = (
                f"Conversión exitosa: {len(cfg.productions)} producciones -> "
                f"{len(conv.pda.transitions)} transiciones."
            )
            status_banner.color = Colors.GREEN_400
        except Exception as err:
            status_banner.value = f"Error en la GIC: {err}"
            status_banner.color = Colors.RED_400
        page.update()

    def on_load_class_example(_):
        grammar_input.value = "S -> a S b | λ"
        start_symbol_input.value = "S"
        on_convert_cfg(None)

    # --- Simulación individual y derivación ---
    single_input = ft.TextField(
        label="Cadena a evaluar (vacío = λ)",
        value="aabb",
        width=240,
    )
    single_summary = ft.Text("", weight=ft.FontWeight.BOLD)
    derivation_output = ft.Text("", selectable=True)

    def on_evaluate_single(_):
        raw = single_input.value or ""
        cadena = "" if raw.strip() in {"λ", "ε"} else raw
        report = compare_string(state["cfg"], state["conv"].pda, cadena)
        disp = "λ" if cadena == "" else cadena
        single_summary.value = (
            f"Cadena '{disp}': GIC = {report.cfg_result.upper()} | "
            f"ADP = {report.pda_result.upper()} -> {report.status_label}"
        )
        single_summary.color = Colors.GREEN_400 if report.consistent else Colors.RED_400
        if report.derivation:
            derivation_output.value = "Derivación GIC: " + " => ".join(report.derivation)
        else:
            derivation_output.value = "Derivación GIC: Sin derivación válida."

        # Sincronizar el widget visual de pila con la cadena evaluada
        if hasattr(pda_widget, "input_field"):
            pda_widget.input_field.value = cadena
            pda_widget._on_simulate(None)
        page.update()

    # --- Reporte comparativo por lote ---
    batch_input = ft.TextField(
        label="Cadenas de prueba (separadas por coma)",
        value="λ, ab, aabb, abab, aabbab",
        width=420,
    )
    batch_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Cadena")),
            ft.DataColumn(ft.Text("Resultado GIC")),
            ft.DataColumn(ft.Text("Resultado ADP")),
            ft.DataColumn(ft.Text("Dictamen")),
        ],
        rows=[],
    )

    def on_run_batch(_):
        raw_items = [item.strip() for item in (batch_input.value or "").split(",")]
        strings = ["" if it in {"λ", "ε", ""} else it for it in raw_items]
        reports = batch_compare(state["cfg"], state["conv"].pda, strings)
        rows = []
        for rep in reports:
            disp = "λ" if rep.input_string == "" else rep.input_string
            rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(disp)),
                        ft.DataCell(ft.Text(rep.cfg_result)),
                        ft.DataCell(ft.Text(rep.pda_result)),
                        ft.DataCell(
                            ft.Text(
                                rep.status_label,
                                color=Colors.GREEN_400 if rep.consistent else Colors.RED_400,
                            )
                        ),
                    ]
                )
            )
        batch_table.rows = rows
        page.update()

    # --- Puntaje adicional: Conversión inversa ADP -> GIC ---
    inverse_treatment_text = ft.Text("", size=13, color=Colors.AMBER_200)
    inverse_grammar_output = ft.TextField(
        label="GIC equivalente obtenida desde el ADP (Puntaje adicional)",
        multiline=True,
        read_only=True,
        min_lines=5,
        max_lines=10,
        width=620,
    )

    def on_convert_pda_to_cfg(_):
        inv = pda_to_cfg(state["conv"].pda)
        inverse_treatment_text.value = inv.acceptance_treatment
        inverse_grammar_output.value = inv.grammar.to_text()
        page.update()

    return ft.Column(
        [
            ft.Text("Práctica 7: Equivalencia entre GIC y Autómatas de Pila", size=20, weight=ft.FontWeight.BOLD),
            ft.Row(
                [
                    grammar_input,
                    ft.Column(
                        [
                            start_symbol_input,
                            ft.FilledButton("Convertir GIC -> ADP", on_click=on_convert_cfg),
                            ft.OutlinedButton("Cargar Ejemplo Clase (a^n b^n)", on_click=on_load_class_example),
                        ]
                    ),
                ],
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            status_banner,
            acceptance_info,
            ft.Divider(),
            ft.Text("Correspondencia Producciones <-> Transiciones del ADP", size=16, weight=ft.FontWeight.BOLD),
            ft.Row([correspondence_table], scroll=ft.ScrollMode.AUTO),
            ft.Divider(),
            ft.Text("Simulación Paso a Paso y Derivación", size=16, weight=ft.FontWeight.BOLD),
            ft.Row(
                [
                    single_input,
                    ft.FilledButton("Evaluar en GIC y ADP", on_click=on_evaluate_single),
                ],
                wrap=True,
            ),
            single_summary,
            derivation_output,
            pda_widget,
            ft.Divider(),
            ft.Text("Reporte Comparativo por Lote de Cadenas", size=16, weight=ft.FontWeight.BOLD),
            ft.Row(
                [
                    batch_input,
                    ft.FilledButton("Generar Reporte Comparativo", on_click=on_run_batch),
                ],
                wrap=True,
            ),
            ft.Row([batch_table], scroll=ft.ScrollMode.AUTO),
            ft.Divider(),
            ft.Text("Conversión Inversa: ADP -> GIC (Puntaje Adicional)", size=16, weight=ft.FontWeight.BOLD),
            ft.OutlinedButton("Convertir ADP actual -> GIC", on_click=on_convert_pda_to_cfg),
            inverse_treatment_text,
            inverse_grammar_output,
        ],
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )
