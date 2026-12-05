# Práctica 6: Autómatas de Pila (PDA) y Simulación Gráfica

**Autor:** Garduño Ibarra Uriel  
**Grupo:** 4CM2  

---

## 1. Arquitectura del Motor y Visualizador de PDA

Para extender la aplicación interactiva sin acoplar la lógica formal con la interfaz gráfica, la Práctica 6 se dividió en dos módulos independientes:

* **`src/pda.py`:** Implementa las clases `PDATransition`, `PDAStep` y `PushdownAutomaton`. Soporta autómatas deterministas y no deterministas mediante búsqueda en anchura (BFS) sobre configuraciones instantáneas $(q, i, \gamma)$ donde $q \in Q$ es el estado actual, $i$ es el índice de lectura sobre la entrada y $\gamma \in \Gamma^*$ es el contenido de la pila desde el fondo hasta el tope. Incluye soporte nativo para tres criterios de aceptación (`final_state`, `empty_stack` y `both`) y un analizador XML para archivos `.jff` de JFLAP.
* **`src/pda_visualizer.py`:** Implementa el componente `PDAVisualizerWidget` sobre `flet.canvas.Canvas` y `AutomatonLayout`. Permite construir o editar transiciones en tiempo real, arrastrar nodos sobre el lienzo, cargar archivos `.jff` y recorrer paso a paso las descripciones instantáneas mostrando visualmente el estado activo, la transición disparada y los bloques de la pila (`Fondo -> Tope`).

## 2. Validación de Ejercicios de la 5a Lista (Ejercicios 345–361)

Los 18 modelos de Autómatas con Pila correspondientes a los ejercicios **345 a 361** se encuentran almacenados en `gramaticas/practica6/` y en el documento de soluciones `docs/practica6/Lista5_TC.pdf`[cite: 19, 25]:

* **Aceptación por estado final (345–351):** Modelos deterministas y no deterministas para lenguajes independientes del contexto como $\{0^n 1^n : n \ge 0\}$, $\{a^i b^j c^k : i = j \lor j = k\}$, cadenas con $|w|_0 = 2|w|_1$ y prefijos con $|u|_0 \ge |u|_1$[cite: 19, 20].
* **Conversión de pila vacía a estado final (355–356):** Construcción de los autómatas $R$ con símbolo de fondo auxiliar $X_0$ equivalentes a $N(P)$ junto con sus árboles y trazas de descripciones instantáneas[cite: 22, 23].
* **Diseño por pila vacía y estado final (357–361):** Autómatas para $\{a^n b^m a^n : m, n \ge 1\}$, $\{a^n b^{2n} : n \ge 1\}$, $\{a^m b^m c^n : m, n \ge 1\}$ y $\{a^m b^n : n < m\}$[cite: 23, 24].

## 3. Pruebas Automatizadas

La suite `tests/test_practica6.py` verifica mediante `pytest` el funcionamiento del motor de PDA (traza paso a paso del Anexo 1, aceptación por pila vacía, no determinismo en palíndromos pares y lectura de archivos `.jff`), alcanzando **23 pruebas aprobadas** en integración continua.
