# Práctica 9: Emulación de Máquinas de Turing y Máquina de Turing Universal

- **Institución:** Instituto Politécnico Nacional — Escuela Superior de Cómputo (ESCOM)
- **Unidad de Aprendizaje:** Teoría de la Computación (Plan 2020)
- **Periodo:** 2027/1 | **Grupo:** 4CV4
- **Alumno:** Garduño Ibarra Uriel (`2024630286`)

---

## 1. Ejercicio 1: Análisis de Implementaciones Existentes y Ejercicio Teórico 461

### 1.1. Análisis de Repositorios (`DFAtoTuringMachine` y `Turing-Machine-TM-that-simulates-DFA`)
1. **`dankolesnikov/DFAtoTuringMachine`:** Es un traductor/compilador externo que toma la definición de un Autómata Finito Determinista (AFD) concreto y genera como salida una Máquina de Turing específica cuyas transiciones $\delta(q, a) = (p, a, R)$ imitan directamente las flechas del AFD. La máquina resultante **no** lee la descripción del AFD desde su cinta; el comportamiento del AFD está codificado de manera fija en los estados y transiciones de la MT generada.
2. **`HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA`:** Implementa en JFLAP una MT que recibe en su cinta una codificación de las transiciones de un AFD seguida de una cadena de entrada $x$, desplazando la cabeza hacia la derecha para buscar el estado siguiente correspondiente a cada símbolo leído de $x$. Aunque recibe una descripción del AFD como dato, su lógica de control únicamente soporta movimientos unidireccionales de lectura ($R$) sin capacidad de reescritura arbitraria ni desplazamiento bidireccional ($L/R$) sobre una memoria ilimitada.

### 1.2. ¿Qué hace universal a una máquina y pueden considerarse MTU?
- **Criterio de universalidad:** Una Máquina de Turing $U$ es **universal** si es una única máquina fija capaz de recibir como entrada la codificación $\langle M, w \rangle$ de **cualquier** Máquina de Turing $M$ y cualquier cadena $w$, simulando paso a paso el cómputo de $M$ sobre $w$ (aceptando si $M$ acepta, rechazando si $M$ rechaza y ciclando si $M$ no se detiene), alcanzando así la completitud de Turing (Sipser, 2012, §4.2; Hopcroft, Motwani, & Ullman, 2007, §9.2.3).
- **Veredicto justificado:** **No.** Ninguna de las dos implementaciones puede considerarse una Máquina de Turing Universal:
  - `DFAtoTuringMachine` ni siquiera interpreta una descripción en cinta (genera una MT distinta por cada AFD).
  - `Turing-Machine-TM-that-simulates-DFA` únicamente reconoce lenguajes regulares (los decidibles por un AFD), por lo que su poder computacional está estrictamente acotado al nivel 3 de la jerarquía de Chomsky y es incapaz de simular máquinas que requieran memoria auxiliar ilimitada (como $a^n b^n c^n$ o funciones aritméticas).

### 1.3. Ejercicio Teórico (Reactivo 461 de la Lista 8)
> **Enunciado:** Demuestre que el lenguaje $L = \{\langle M, x \rangle \mid M \text{ es un AFD y } M \text{ se detiene al procesar } x\}$ es recursivo.

**Demostración:**
Para probar que $L$ es recursivo, basta exhibir una Máquina de Turing decididora $D$ que, dada cualquier entrada $z$, siempre se detenga en un número finito de pasos aceptando si $z \in L$ y rechazando si $z \notin L$:

1. **Validación sintáctica:** Dada una cadena $z$, $D$ verifica primero si $z$ tiene la estructura válida $\langle M, x \rangle$ donde $M = (Q, \Sigma, \delta, q_0, F)$ cumple las condiciones de un AFD bien formado ($Q$ finito no vacío, $q_0 \in Q$, $F \subseteq Q$, $\delta: Q \times \Sigma \to Q$ función total) y $x \in \Sigma^*$. Si $z$ no cumple el formato o algún símbolo de $x$ no pertenece a $\Sigma$, $D$ **rechaza** inmediatamente.
2. **Cota máxima de pasos:** Por definición formal de un AFD, en cada transición la cabeza de lectura avanza exactamente una posición hacia la derecha sobre la cadena de entrada $x$ de longitud $n = |x|$, sin transiciones $\lambda$ ni retrocesos. En consecuencia, $M$ ejecuta exactamente $n = |x|$ pasos de transición (uno por cada símbolo de $x$) y al alcanzar el final de la cadena invariablemente **se detiene**.
3. **Decisión garantizada:** Una vez verificada la validez sintáctica de $\langle M, x \rangle$, $D$ simula los $|x|$ pasos de $M$ sobre $x$ (o directamente concluye en tiempo lineal $O(|z|)$). Dado que ambos pasos terminan en tiempo finito para toda entrada $z \in \Sigma^*$, $D$ nunca entra en un ciclo infinito y decide $L$. Por lo tanto, $L$ es un lenguaje **recursivo** (y en particular todo par válido $\langle M, x \rangle$ donde $M$ es un AFD pertenece a $L$). $\blacksquare$

---

## 2. Ejercicio 2: Máquina de Turing Universal en JFLAP y 18 Simulaciones

### 2.1. Revisión de Repositorios JFLAP (`lyhng` vs. `rcopstein`)
Tras evaluar ambas propuestas en JFLAP, se seleccionó como base arquitectónica el diseño multicinta estilo **`rcopstein/universal-turing-machine`** (`maquinas/practica9/mtu_universal_3cintas.jff`), dado que separa limpiamente las responsabilidades en 3 cintas:
- **Cinta 1 ($\langle M \rangle$):** Almacena el encabezado y la lista de transiciones codificadas de la máquina $M$.
- **Cinta 2 (Cinta de trabajo):** Contiene inicialmente la cadena de entrada $w$ y sobre ella se aplican las lecturas, escrituras y desplazamientos $L/R/S$ de $M$.
- **Cinta 3 (Registro de estado):** Mantiene en notación unaria ($1^{i+1}$) el estado actual $q_i$ en el que se encuentra la simulación de $M$.

### 2.2. Esquema Formal de Codificación $\langle M, w \rangle$
Toda pareja $\langle M, w \rangle$ se codifica bajo la estructura `[lexicón_Gamma]<Encabezado>000<Transiciones>000<Entrada>`:
- **Estados ($Q$):** $q_i \mapsto 1^{i+1}$ ($q_0 \mapsto \texttt{1}$, $q_1 \mapsto \texttt{11}$, etc.).
- **Símbolos de cinta ($\Gamma$):** $s_j \mapsto 1^{j+1}$ con el blanco $B$ siempre en la posición 1 ($\texttt{1}$).
- **Movimientos:** $L \mapsto \texttt{1}$, $R \mapsto \texttt{11}$, $S \mapsto \texttt{111}$.
- **Transición:** $\delta(q_i, s_r) = (q_j, s_w, D) \mapsto 1^{i+1}\texttt{0}1^{r+1}\texttt{0}1^{j+1}\texttt{0}1^{w+1}\texttt{0}\text{cod}(D)$, separadas entre sí por **`00`**.
- **Separador principal:** **`000`** delimita el encabezado, el bloque de transiciones y la cadena de entrada $w$ (donde $\lambda$ se codifica como `0`).

### 2.3. Las 3 Máquinas de Turing y Tabla de las 18 Simulaciones

| # | Máquina (.jff) | Entrada $w$ | Codificación $\langle M, w \rangle$ (extracto) | Resultado Esperado | MTU / Directa |
| :-: | :--- | :--- | :--- | :---: | :---: |
| 1 | `mt1_regular_0star1star.jff` ($L = 0^*1^*$) | $\lambda$ | `[B,0,1]11101101110111000...0000` | **ACEPTA** | Coincide ✔ |
| 2 | `mt1_regular_0star1star.jff` ($L = 0^*1^*$) | `0011` | `[B,0,1]11101101110111000...0001101101110111` | **ACEPTA** | Coincide ✔ |
| 3 | `mt1_regular_0star1star.jff` ($L = 0^*1^*$) | `111` | `[B,0,1]11101101110111000...00011101110111` | **ACEPTA** | Coincide ✔ |
| 4 | `mt1_regular_0star1star.jff` ($L = 0^*1^*$) | `10` | `[B,0,1]11101101110111000...000111011` | **RECHAZA** | Coincide ✔ |
| 5 | `mt1_regular_0star1star.jff` ($L = 0^*1^*$) | `010` | `[B,0,1]11101101110111000...000110111011` | **RECHAZA** | Coincide ✔ |
| 6 | `mt1_regular_0star1star.jff` ($L = 0^*1^*$) | `00110` | `[B,0,1]11101101110111000...0001101101110111011` | **RECHAZA** | Coincide ✔ |
| 7 | `mt2_palindromos.jff` (Palíndromos $\{0,1\}^*$) | $\lambda$ | `[B,0,1]1111111011011101111111000...0000` | **ACEPTA** | Coincide ✔ |
| 8 | `mt2_palindromos.jff` (Palíndromos $\{0,1\}^*$) | `101` | `[B,0,1]1111111011011101111111000...0001110110111` | **ACEPTA** | Coincide ✔ |
| 9 | `mt2_palindromos.jff` (Palíndromos $\{0,1\}^*$) | `0110` | `[B,0,1]1111111011011101111111000...0001101110111011` | **ACEPTA** | Coincide ✔ |
| 10 | `mt2_palindromos.jff` (Palíndromos $\{0,1\}^*$) | `01` | `[B,0,1]1111111011011101111111000...000110111` | **RECHAZA** | Coincide ✔ |
| 11 | `mt2_palindromos.jff` (Palíndromos $\{0,1\}^*$) | `100` | `[B,0,1]1111111011011101111111000...000111011011` | **RECHAZA** | Coincide ✔ |
| 12 | `mt2_palindromos.jff` (Palíndromos $\{0,1\}^*$) | `0111` | `[B,0,1]1111111011011101111111000...00011011101110111` | **RECHAZA** | Coincide ✔ |
| 13 | `mt3_suma_unaria.jff` ($1^m + 1^n = 1^{m+n}$) | `1+1=11` | `[B,1,+,=,X]1111111011101111101111111000...` | **ACEPTA** | Coincide ✔ |
| 14 | `mt3_suma_unaria.jff` ($1^m + 1^n = 1^{m+n}$) | `11+1=111` | `[B,1,+,=,X]1111111011101111101111111000...` | **ACEPTA** | Coincide ✔ |
| 15 | `mt3_suma_unaria.jff` ($1^m + 1^n = 1^{m+n}$) | `1+11=111` | `[B,1,+,=,X]1111111011101111101111111000...` | **ACEPTA** | Coincide ✔ |
| 16 | `mt3_suma_unaria.jff` ($1^m + 1^n = 1^{m+n}$) | `1+1=1` | `[B,1,+,=,X]1111111011101111101111111000...` | **RECHAZA** | Coincide ✔ |
| 17 | `mt3_suma_unaria.jff` ($1^m + 1^n = 1^{m+n}$) | `11+` | `[B,1,+,=,X]1111111011101111101111111000...` | **RECHAZA** | Coincide ✔ |
| 18 | `mt3_suma_unaria.jff` ($1^m + 1^n = 1^{m+n}$) | `1+1=111` | `[B,1,+,=,X]1111111011101111101111111000...` | **RECHAZA** | Coincide ✔ |

*(Las 18 cadenas completas se encuentran almacenadas en `maquinas/practica9/codificaciones_18.txt`.)*

---

## 3. Ejercicio 3: Simulador Interactivo y Conclusiones

- **Decodificación y diagnóstico de errores (`src/universal_tm.py`):** La función `decode_tm_binary` valida el lexicón de símbolos, caracteres estrictamente binarios $\{0,1\}$, los separadores `000` y `00`, los índices de estados/símbolos y los códigos de movimiento, lanzando `EncodingFormatError` con la posición exacta y el fragmento erróneo cuando una cadena está mal formada.
- **Simulación multicinta en Flet (`src/universal_tab.py`):** La pestaña `8. MTU Universal` reconstruye la tabla $\delta$ de $M$, la dibuja sobre el lienzo `ft.canvas.Canvas`, ejecuta paso a paso las 3 cintas de la MTU (`Cinta 1: <M>`, `Cinta 2: cinta de trabajo`, `Cinta 3: estado actual`) y verifica automáticamente la equivalencia con la simulación directa de $M(w)$.

### Conclusiones
La construcción y validación de la Máquina de Turing Universal permitió comprender la transición conceptual entre hardware de propósito específico (como un AFD o una MT dedicada) y arquitectura de programa almacenado, donde tanto el algoritmo $\langle M \rangle$ como los datos $w$ residen en la misma cinta. Asimismo, la comparación con simuladores de AFD confirmó que la universalidad exige capacidad de lectura, escritura y desplazamiento bidireccional sobre memoria arbitraria.

### Referencias (APA 7a edición)
- Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y computación* (3.ª ed.). Pearson Educación.
- Rodger, S. H., & Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*. Jones and Bartlett Publishers.
- Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.
