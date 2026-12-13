# Teoría de la Computación

**Nombre completo:** Garduño Ibarra Uriel  
**Boleta:** 2024630286  
**Grupo:** 4CM2  
**Carrera:** Ingeniería en Computación  
**Institución:** Escuela Superior de Cómputo - Instituto Politécnico Nacional  

---

## Índice General de Prácticas

1. **Práctica 3 - Algoritmos de Autómatas y Software Interactivo**
   - [Documentación Teórica y Análisis de Algoritmos](docs/practica3/03-algoritmos.md)
2. **Práctica 4 - Uso de Expresiones Regulares y Extensión de Software**
   - [Ejercicio 1: Investigación sobre Expresiones Regulares](docs/practica4/01-investigacion.md)
   - [Ejercicios 2, 3 y 4: Software Interactivo, Algoritmos y Validadores](docs/practica4/02-software-er.md)
3. **Práctica 5 - Formas Normales (Chomsky/Greibach) y Visualizador Gráfico**
   - [Ejercicio 1: Forma Normal de Chomsky con JFLAP](docs/practica5/01-forma-normal-chomsky.md)
   - [Ejercicio 2: Forma Normal de Greibach y Forma de Backus-Naur](docs/practica5/02-greibach-bnf.md)
   - [Ejercicio 3: Visualización de Autómatas y Simulación Gráfica en Flet](docs/practica5/03-visualizador-flet.md)
4. **Práctica 6 - Autómatas de Pila (PDA) y Simulación Gráfica**
   - [Documentación Técnica y Validación de PDA](docs/practica6/01-automatas-pila-software.md)
   - [5a Lista de Problemas y Ejercicios (309–361)](docs/practica6/Lista5_TC.pdf)
5. **Práctica 7 - Equivalencia entre GIC y Autómatas de Pila (ADP)**
   - [Documentación Técnica, JFLAP y Referencias APA](docs/practica7/reporte_practica7.md)
   - [6a Lista de Problemas y Ejercicios (362–389)](docs/practica7/Lista6_TC.pdf)
6. **Práctica 8 - Máquinas de Turing y Lenguajes Recursivamente Enumerables**
   - [Documentación Técnica, JFLAP, MTU y Referencias APA](docs/practica8/reporte_practica8.md)
   - [7a Lista de Problemas y Ejercicios (393–408)](docs/practica8/Lista7_TC.pdf)
7. **Práctica 9 - Emulación de Máquinas de Turing y Máquina de Turing Universal**
   - [Documentación Técnica, Repositorios, Ejercicio 461, 18 Simulaciones y Referencias APA](docs/practica9/reporte_practica9.md)
   - [Archivo de las 18 Codificaciones <M, w>](maquinas/practica9/codificaciones_18.txt)
8. **Práctica 10 - Detención de Máquinas de Turing (AUTECH), Modelado Computacional y Compiladores**
   - [Documentación Técnica, Tuplas, Tablas δ, Modelado, Compiladores y Referencias APA](docs/practica10/reporte_practica10.md)
   - [Evidencias de AUTECH (Simulación y Grafo)](evidencias/practica10/)

---

## Práctica 10: Detención de Máquinas de Turing (AUTECH), Modelado Computacional y Compiladores

### Contenido Desarrollado
- **Ejercicio 1 (Detención en Problemas Decidibles):** Diseño y verificación en **AUTECH** de máquinas decisoras para $L_1 = \{0^n 1^n \mid n \ge 0\}$ y $L_2 = \{a^n b^n c^n \mid n \ge 0\}$ (5 cadenas aceptadas y 5 rechazadas cada una, cotas cuadráticas de detención $O(m^2)$) junto con sus variantes reconocedoras que divergen ante cadenas fuera del lenguaje.
- **Ejercicio 2 (Modelado Computacional):** Formulación como lenguajes de decisión y modelado formal del **Problema de los Jarrones (3L y 5L $\to$ 4L)** mediante un AFD de 24 estados y del **Problema de la Mochila 0-1** mediante Máquina de Turing, distinguiendo decidibilidad de eficiencia polinomial.
- **Ejercicio 3 (Teoría de la Computación y Compiladores):** Relación de las 6 fases de un compilador con expresiones regulares/AFD (identificadores en AUTECH), GIC/ADP (derivación aritmética) y límites de indecidibilidad por el **Teorema de Rice**.
- **`tests/test_practica10.py`:** Suite de pruebas automatizadas con `pytest` que verifica los decisores, las variantes que no se detienen y el modelo de estados de los jarrones.

---

## Práctica 9: Emulación de Máquinas de Turing y Máquina de Turing Universal

### Arquitectura Implementada
- **`src/universal_tm.py`:** Codificador y decodificador binario `<M, w>` (`encode_tm_binary`, `decode_tm_binary`) con detección exacta de errores sintácticos (`EncodingFormatError`), motor multicinta (`MultiTapeTuringMachine`) y simulación sincronizada de 3 cintas (`simulate_utm_3tapes`).
- **`src/universal_tab.py`:** Pestaña interactiva (`8. MTU Universal`) integrada en `src/app.py` con decodificación visual de `M` (tabla $\delta$ y diagrama en `ft.canvas.Canvas`), importación de MTU multicinta `.jff`, simulación paso a paso de 3 cintas y verificación automática contra la ejecución directa `M(w)`.
- **`maquinas/practica9/`:** Archivo JFLAP multicinta (`mtu_universal_3cintas.jff`), tres Máquinas de Turing (`mt1_regular_0star1star.jff`, `mt2_palindromos.jff`, `mt3_suma_unaria.jff`) y las 18 codificaciones en `codificaciones_18.txt`.
- **`tests/test_practica9.py`:** Suite de pruebas automatizadas con `pytest` para los 18 casos del Ejercicio 2, importación multicinta `.jff`, rechazo de codificaciones mal formadas y límite de pasos (`inconcluso`).

---

## Práctica 8: Máquinas de Turing y Lenguajes Recursivamente Enumerables

### Arquitectura Implementada
- **`src/turing.py`:** Motor lógico puro para Máquinas de Turing deterministas (`TuringMachine`, `TMTransition`), crecimiento dinámico bilateral de cinta, sucesión de descripciones instantáneas, detección de no detención (`inconcluso`) y Máquina de Turing Universal (`encode_tm_for_universal`, `run_universal_tm`).
- **`src/jff_tm_io.py`:** Importador de archivos `.jff` de JFLAP (`<type>turing</type>`) compatibilizado con el simulador.
- **`src/turing_tab.py`:** Pestaña interactiva (`7. Máquinas de Turing`) integrada en `src/app.py` con cinta dinámica visual, diagrama en `ft.canvas.Canvas`, ejecución paso a paso, evaluación por lotes y simulador de Máquina de Turing Universal.
- **`maquinas/practica8/`:** Archivos JFLAP (`.jff`) correspondientes a los reactivos 393–406 (una cinta) y 407–408 (multicinta) de la 7a Lista.
- **`tests/test_practica8.py`:** Suite de pruebas automatizadas con `pytest` para validaciones, expansión bilateral de cinta, ciclos infinitos (`inconcluso`), importación `.jff` de la Lista 7 y MTU.

---

## Práctica 7: Equivalencia entre GIC y Autómatas de Pila (ADP)

### Arquitectura Implementada
- **`src/equivalence.py`:** Motor lógico para validación de Gramáticas Independientes del Contexto (`ContextFreeGrammar`), derivación más a la izquierda mediante BFS, conversión `GIC -> ADP` (`cfg_to_pda`) con trazabilidad numerada y coloreada, evaluación comparativa por lote (`aceptación`, `rechazo`, `inconcluso`) y conversión inversa `ADP -> GIC` (`pda_to_cfg`) con depuración de símbolos no generadores e inalcanzables.
- **`src/equivalence_tab.py`:** Pestaña interactiva (`6. Equivalencia GIC <-> ADP`) integrada en `src/app.py` con tabla de correspondencia entre producciones y transiciones, sincronización directa con `PDAVisualizerWidget`, reporte comparativo por lotes y conversión inversa.
- **`gramaticas/practica7/`:** Modelos en JFLAP (`.jff`) correspondientes a los reactivos 368, 369, 377, 378, 379 y 380 de la 6a Lista.
- **`tests/test_practica7.py`:** Suite de pruebas automatizadas que valida la equivalencia bidireccional, límites de exploración y carga de los `.jff` de la Lista 6.

---

## Práctica 6: Autómatas de Pila (PDA) y Simulación Gráfica

### Arquitectura Implementada
- **`src/pda.py`:** Motor lógico (`PushdownAutomaton` y `PDATransition`) para autómatas deterministas y no deterministas mediante búsqueda en anchura (BFS) sobre configuraciones instantáneas $(q, i, \gamma)$, con soporte de aceptación por estado final (`final_state`), pila vacía (`empty_stack`) o ambos, además de carga de archivos `.jff` de JFLAP.
- **`src/pda_visualizer.py`:** Constructor y simulador visual paso a paso en Flet (`PDAVisualizerWidget`) sobre `ft.canvas.Canvas`, con edición interactiva de transiciones, arrastre de nodos y visualización dinámica del estado de la pila (`Fondo -> Tope`).
- **`gramaticas/practica6/`:** Modelos en JFLAP (`.jff`) correspondientes a los ejercicios 345–361 de la 5a Lista.
- **`tests/test_practica6.py`:** Suite de pruebas unitarias automatizadas para el motor de PDA, criterios de aceptación y parser `.jff`.

---

## Práctica 5: Especificaciones Técnicas y Nuevas Funciones

### Nuevas Funciones en el Software Interactivo
- **Lienzo Gráfico Interactivo (`ft.canvas.Canvas`):** Renderizado propio de AFD, AFN y AFN-$\lambda$ con soporte para ciclos, aristas bidireccionales curvas y reubicación de nodos mediante arrastre (*drag & drop*).
- **Comparativa Visual:** Visualización simultánea del autómata original y el transformado para todas las operaciones de las Prácticas 3 y 4.
- **Simulación Gráfica Paso a Paso:** Navegación símbolo por símbolo (adelante y atrás) resaltando estados activos y transiciones disparadas.

---

## Práctica 4: Especificaciones Técnicas

### Notación Aceptada por el Analizador de ER
El motor de expresiones regulares acepta la notación estándar del curso respetando la jerarquía de operadores (Cerradura $>$ Concatenación $>$ Unión):

- **Unión:** Símbolo `+` (ejemplo: `a+b`)
- **Concatenación:** Yuxtaposición explícita o implícita (ejemplo: `ab`)
- **Cerradura de Kleene:** Símbolo `*` (ejemplo: `a*`)
- **Agrupación y Precedencia:** Paréntesis `()` (ejemplo: `(a+b)*ab`)

### Validadores del Sistema (Ejercicio 4)
- **Correo Electrónico:** Formato simplificado basado en RFC 5322 (`user@gmail.com`).
- **Teléfono Nacional:** Validación a 10 dígitos según la normativa del IFT México.
- **URL:** Formato de dominio Web HTTP basado en RFC 3986 (`[http://domain.com](http://domain.com)`).

---

## Instrucciones para Ejecutar el Entorno y Pruebas

### Requisitos
- Docker y Docker Compose V2 (o entorno virtual Python 3.11+ con las dependencias de `requirements.txt`)

### 1. Ejecutar las Pruebas Unitarias (`pytest` en CI/CD)
Para correr la suite completa de pruebas (incluyendo los casos de congruencia entre autómatas y el módulo `re`, validación de layout, simulación paso a paso y autómatas de pila):

```bash
cd entorno
docker compose run --rm app pytest