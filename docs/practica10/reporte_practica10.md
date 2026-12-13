# Práctica 10: Detención de Máquinas de Turing en Problemas Decidibles (AUTECH), Modelado Computacional y Compiladores

- **Institución:** Instituto Politécnico Nacional — Escuela Superior de Cómputo (ESCOM)
- **Unidad de Aprendizaje:** Teoría de la Computación (Plan 2020)
- **Periodo:** 2027/1 | **Grupo:** 4CV4
- **Alumno:** Garduño Ibarra Uriel (`2024630286`)

---

## Introducción

La distinción entre **lenguajes decidibles (recursivos)** y **lenguajes reconocibles (recursivamente enumerables)** constituye la frontera fundamental de la computabilidad (Sipser, 2012, §3.1). Mientras que una Máquina de Turing **reconocedora** acepta toda cadena $w \in L$ deteniéndose en un estado de aceptación $F$, ante una entrada $w \notin L$ puede detenerse en un estado no final o bien entrar en un ciclo infinito sin emitir respuesta. Por el contrario, una Máquina de Turing **decisora** tiene la garantía matemática de detenerse tras un número finito de transiciones para **toda** entrada $w \in \Sigma^*$.

En la presente práctica se emplea el simulador **AUTECH** para diseñar y contrastar máquinas decisoras frente a variantes reconocedoras que no se detienen; se modelan problemas clásicos de decisión y optimización mediante autómatas finitos y máquinas de Turing; y se vinculan los modelos formales del curso con las fases de un compilador moderno, incluyendo los límites impuestos por la indecidibilidad (Teorema de Rice).

---

## Ejercicio 1: Detención de Máquinas de Turing en Problemas Decidibles (AUTECH)

### 1.1. Problema Decidible 1: Lenguaje $L_1 = \{0^n 1^n \mid n \ge 0\}$

#### A) Máquina Decisora $M_1$ (se detiene con toda entrada)
- **Tupla formal:**
  $$M_1 = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$$
  donde $Q = \{q_0, q_1, q_2, q_3, q_f\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{0, 1, X, Y, B\}$ ($B \in \Gamma \setminus \Sigma$), $q_0$ es el estado inicial y $F = \{q_f\}$.
- **Funcionamiento:** En cada pasada, $q_0$ marca el primer `0` sin marcar con `X` y pasa a $q_1$ para buscar el primer `1` sin marcar y marcarlo con `Y`; luego $q_2$ retrocede hasta la `X` más a la derecha y repite. Cuando $q_0$ encuentra `Y`, el estado $q_3$ verifica que no queden `0` ni `1` sin marcar antes de pasar a $q_f$. Si no hay transición definida (por ejemplo, `0` sin pareja `1` o un `0` después de `1`), la máquina se detiene fuera de $F$ y rechaza.
- **Tabla de transiciones $\delta_1$:**

| Estado | `0` | `1` | `X` | `Y` | `B` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| $\to q_0$ | $(q_1, X, R)$ | — | — | $(q_3, Y, R)$ | $(q_f, B, S)$ |
| $q_1$ | $(q_1, 0, R)$ | $(q_2, Y, L)$ | — | $(q_1, Y, R)$ | — |
| $q_2$ | $(q_2, 0, L)$ | — | $(q_0, X, R)$ | $(q_2, Y, L)$ | — |
| $q_3$ | — | — | — | $(q_3, Y, R)$ | $(q_f, B, S)$ |
| $*q_f$ | — | — | — | — | — |

- **Simulaciones (5 aceptadas y 5 rechazadas, incluidos casos límite):**

| Caso | Cadena $w$ | Tipo | Pasos | Estado final | Resultado |
| :-: | :--- | :--- | :---: | :---: | :---: |
| 1 | $\lambda$ (vacía) | Caso límite ($n=0$) | 1 | $q_f$ | **ACEPTA** |
| 2 | `01` | Mínima no vacía ($n=1$) | 5 | $q_f$ | **ACEPTA** |
| 3 | `0011` | Balanceada ($n=2$) | 13 | $q_f$ | **ACEPTA** |
| 4 | `000111` | Balanceada ($n=3$) | 25 | $q_f$ | **ACEPTA** |
| 5 | `00001111` | Balanceada ($n=4$) | 41 | $q_f$ | **ACEPTA** |
| 6 | `0` | Caso límite impar | 2 | $q_1$ (sin tr.) | **RECHAZA** |
| 7 | `1` | Caso límite empieza en `1` | 0 | $q_0$ (sin tr.) | **RECHAZA** |
| 8 | `10` | Orden invertido | 0 | $q_0$ (sin tr.) | **RECHAZA** |
| 9 | `001` | Sobran ceros | 7 | $q_1$ (sin tr.) | **RECHAZA** |
| 10 | `011` | Sobran unos | 6 | $q_3$ (sin tr.) | **RECHAZA** |

- **Argumento formal de detención:** Sea $m = |w|$ la longitud de la entrada. Si $m = 0$, $M_1$ termina en 1 paso. Para $m \ge 1$, en cada ciclo completo $q_0 \to q_1 \to q_2 \to q_0$ se marcan estrictamente **dos** símbolos nuevos (`0` $\to$ `X` y `1` $\to$ `Y`), por lo que el bucle principal puede ejecutarse como máximo $\lfloor m/2 \rfloor$ veces. En cada pasada la cabeza recorre a lo sumo $m+1$ celdas hacia la derecha y $m+1$ hacia la izquierda (a lo sumo $2m+2$ pasos). La fase final $q_3$ realiza a lo sumo $m+1$ movimientos a la derecha. Por tanto, el número total de pasos está acotado superiormente por:
  $$T(m) \le \left\lfloor \frac{m}{2} \right\rfloor (2m + 2) + (m + 1) \in O(m^2)$$
  Como $T(m)$ es finito para toda $w \in \{0,1\}^*$, $M_1$ siempre se detiene y $L_1$ es **decidible**.

#### B) Variante Reconocedora $M_1'$ que NO se detiene con cadenas fuera de $L_1$
- **Modificación:** Se añade un estado trampa cíclico $q_{\text{loop}}$ con $\delta'(q_{\text{loop}}, B) = (q_{\text{loop}}, B, R)$ y se redirigen los rechazos hacia él: $\delta'(q_0, 1) = (q_{\text{loop}}, 1, R)$, $\delta'(q_1, B) = (q_{\text{loop}}, B, R)$ y $\delta'(q_3, 1) = (q_{\text{loop}}, 1, R)$.
- **Comportamiento en AUTECH:** Al simular `001`, tras marcar el primer par (`XY0`), $q_1$ llega al blanco `B` y salta a $q_{\text{loop}}$, desplazando la cabeza indefinidamente hacia la derecha (`B -> B, R`) sin detenerse jamás hasta alcanzar el límite de pasos del simulador.
- **Diferencia entre reconocer y decidir:** $M_1'$ **reconoce** $L_1$ porque acepta exactamente las cadenas de $L_1$, pero **no lo decide** porque diverge (cicla) en cadenas de $\overline{L_1}$; $M_1$ lo **decide** porque termina con respuesta concluyente en toda entrada.

---

### 1.2. Problema Decidible 2: Lenguaje $L_2 = \{a^n b^n c^n \mid n \ge 0\}$ (Reactivo 395, Lista 7)

#### A) Máquina Decisora $M_2$
- **Tupla formal:**
  $$M_2 = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$$
  con $Q = \{q_0, q_1, q_2, q_3, q_4, q_f\}$, $\Sigma = \{a, b, c\}$, $\Gamma = \{a, b, c, X, Y, Z, B\}$ y $F = \{q_f\}$.
- **Tabla de transiciones $\delta_2$:**

| Estado | `a` | `b` | `c` | `X` | `Y` | `Z` | `B` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $\to q_0$ | $(q_1, X, R)$ | — | — | — | $(q_4, Y, R)$ | — | $(q_f, B, S)$ |
| $q_1$ | $(q_1, a, R)$ | $(q_2, Y, R)$ | — | — | $(q_1, Y, R)$ | — | — |
| $q_2$ | — | $(q_2, b, R)$ | $(q_3, Z, L)$ | — | — | $(q_2, Z, R)$ | — |
| $q_3$ | $(q_3, a, L)$ | $(q_3, b, L)$ | — | $(q_0, X, R)$ | $(q_3, Y, L)$ | $(q_3, Z, L)$ | — |
| $q_4$ | — | — | — | — | $(q_4, Y, R)$ | $(q_4, Z, R)$ | $(q_f, B, S)$ |
| $*q_f$ | — | — | — | — | — | — | — |

- **Simulaciones (5 aceptadas y 5 rechazadas):**

| Caso | Cadena $w$ | Tipo | Pasos | Estado final | Resultado |
| :-: | :--- | :--- | :---: | :---: | :---: |
| 1 | $\lambda$ (vacía) | Caso límite ($n=0$) | 1 | $q_f$ | **ACEPTA** |
| 2 | `abc` | Mínima ($n=1$) | 9 | $q_f$ | **ACEPTA** |
| 3 | `aabbcc` | Válida ($n=2$) | 23 | $q_f$ | **ACEPTA** |
| 4 | `aaabbbccc` | Válida ($n=3$) | 43 | $q_f$ | **ACEPTA** |
| 5 | `aaaabbbbcccc` | Válida ($n=4$) | 69 | $q_f$ | **ACEPTA** |
| 6 | `a` | Caso límite solo `a` | 2 | $q_1$ (sin tr.) | **RECHAZA** |
| 7 | `ab` | Falta `c` | 3 | $q_2$ (sin tr.) | **RECHAZA** |
| 8 | `aabc` | Sobra una `a` | 10 | $q_1$ (sin tr.) | **RECHAZA** |
| 9 | `abbcc` | Falta una `a` | 8 | $q_4$ (sin tr.) | **RECHAZA** |
| 10 | `acb` | Orden inválido | 2 | $q_1$ (sin tr.) | **RECHAZA** |

- **Argumento formal de detención:** Para una entrada de longitud $m = |w|$, cada iteración completa marca 3 símbolos distintos (`a` $\to$ `X`, `b` $\to$ `Y`, `c` $\to$ `Z`), acotando el ciclo a $\lfloor m/3 \rfloor$ pasadas de a lo sumo $2m+2$ pasos cada una, más a lo sumo $m+1$ pasos en $q_4$:
  $$T(m) \le \left\lfloor \frac{m}{3} \right\rfloor (2m + 2) + (m + 1) \in O(m^2)$$
  Al ser finita para toda entrada, $M_2$ decide $L_2$.

#### B) Variante Reconocedora $M_2'$ que NO se detiene con cadenas fuera de $L_2$
- **Modificación:** Al detectar un error de formato en $q_1$ leyendo `c` ($\delta'(q_1, c) = (q_{\text{loop}}, c, R)$) o en $q_0$ leyendo `b` ($\delta'(q_0, b) = (q_{\text{loop}}, b, R)$), entra en $q_{\text{loop}}$ con $\delta'(q_{\text{loop}}, x) = (q_{\text{loop}}, x, R)$ para todo $x \in \Gamma$. Al simular `acb`, nunca se detiene.

*(Evidencias visuales de AUTECH almacenadas en `evidencias/practica10/`.)*

---

## Ejercicio 2: Modelado de Problemas Computacionales

### 2.1. Problema de los Jarrones (3 L y 5 L $\to$ medir 4 L)
1. **Formulación como lenguaje de decisión:**
   Una instancia se codifica como $\langle C_1, C_2, T, \sigma \rangle$, donde $C_1 = 3$, $C_2 = 5$ son las capacidades, $T = 4$ es el volumen objetivo y $\sigma \in \Sigma^*$ es una secuencia de operaciones sobre el alfabeto $\Sigma = \{L_1, L_2, V_1, V_2, T_{12}, T_{21}\}$ (llenar jarrón 1/2, vaciar jarrón 1/2, trasvasar $1 \to 2$ o $2 \to 1$).
   $$L_{\text{jarrones}} = \{\langle 3, 5, 4, \sigma \rangle \mid \text{tras ejecutar } \sigma \text{ desde } (0,0), \text{ se alcanza un estado } (x, y) \text{ con } x = 4 \lor y = 4\}$$
2. **Modelo teórico (Autómata Finito Determinista / Grafo de Estados):**
   El espacio de configuraciones es finito: $Q = \{0,1,2,3\} \times \{0,1,2,3,4,5\}$ ($|Q| = 24$ estados), estado inicial $q_0 = (0,0)$ y conjunto de aceptación $F = \{(x, 4) \mid 0 \le x \le 3\}$. Un AFD modela exactamente el problema porque cada acción $\sigma_i \in \Sigma$ determina de manera única el siguiente par de niveles $(x', y')$ sin requerir memoria auxiliar externa.
3. **Traza mínima aceptada (`L2, T21, V1, T21, L2, T21`):**
   $$(0,0) \xrightarrow{L_2} (0,5) \xrightarrow{T_{21}} (3,2) \xrightarrow{V_1} (0,2) \xrightarrow{T_{21}} (2,0) \xrightarrow{L_2} (2,5) \xrightarrow{T_{21}} (3,4) \in F$$
4. **Decidibilidad:** Es **decidible** en tiempo constante/lineal: el AFD de 24 estados consume un símbolo por transición y termina en exactamente $|\sigma|$ pasos; además, una búsqueda BFS sobre el grafo de $C_1 \cdot C_2$ nodos encuentra siempre la solución o demuestra su inexistencia en $O(C_1 C_2)$ pasos.

### 2.2. Problema de la Mochila 0-1 (Versión de Decisión)
1. **Formulación como lenguaje de decisión:**
   $$L_{\text{mochila}} = \left\{ \langle (w_1,v_1),\dots,(w_n,v_n), W, K \rangle \;\middle|\; \exists S \subseteq \{1,\dots,n\}:\ \sum_{i\in S} w_i \le W \;\land\; \sum_{i\in S} v_i \ge K \right\}$$
   codificado en binario con separadores `#` entre pares $(w_i, v_i)$, capacidad $W$ y cota mínima de ganancia $K$.
2. **Modelo teórico (Máquina de Turing):**
   Se modela mediante una Máquina de Turing multicinta $M_{\text{mochila}}$ que mantiene un contador binario de $n$ bits (en la cinta 2) representando cada subconjunto $S \subseteq \{1,\dots,n\}$, acumula $\sum_{i\in S} w_i$ y $\sum_{i\in S} v_i$ (en la cinta 3) y compara contra $W$ y $K$.
3. **Decidibilidad vs. Eficiencia (Sipser, 2012, cap. 7):**
   - **Es decidible:** Existen exactamente $2^n$ subconjuntos posibles; la MT evalúa cada uno en tiempo polinomial y, tras agotar las $2^n$ combinaciones, siempre se detiene (aceptando si halló algún $S$ válido o rechazando al desbordar el contador de $n$ bits).
   - **Distinción entre decidible y eficiente:** Que un problema sea decidible sólo garantiza que existe un algoritmo que **termina** en tiempo finito, no que sea **eficiente** (tiempo polinomial en el tamaño de la entrada en bits $|x|$). La versión de decisión de la Mochila 0-1 es **NP-completa**: el algoritmo exacto por enumeración toma $\Theta(n \cdot 2^n)$ y la programación dinámica toma $O(nW)$, que es *pseudopolinomial* (exponencial en el número de bits $\log_2 W$ necesarios para codificar $W$).

---

## Ejercicio 3: Relación entre la Teoría de la Computación y los Compiladores

### 3.1. Fases del Compilador y Modelos Formales (Aho et al., 2007, §1.2)

| Fase del Compilador | Función Principal | Modelo de la Teoría de la Computación |
| :--- | :--- | :--- |
| **1. Análisis Léxico** | Agrupa caracteres en *tokens* (identificadores, literales, operadores) y descarta espacios/comentarios. | **Expresiones Regulares** y **Autómatas Finitos Deterministas (AFD)** (Hopcroft et al., 2007, §3.3). |
| **2. Análisis Sintáctico** | Verifica la estructura jerárquica de los tokens y construye el árbol de sintaxis abstracta (AST). | **Gramáticas Independientes del Contexto (GIC)** y **Autómatas de Pila (ADP)** deterministas $LL(k)/LR(k)$ (Hopcroft et al., 2007, §5.3). |
| **3. Análisis Semántico** | Comprueba coherencia de tipos, alcance de variables y declaraciones previas. | **Gramáticas de Atributos** y tablas de símbolos; acotado por la **indecidibilidad** de propiedades dinámicas. |
| **4. Generación de Código Intermedio** | Traduce el AST anotado a una representación lineal independiente de la máquina (código de 3 direcciones). | **Traducción dirigida por sintaxis** y máquinas abstractas de registros. |
| **5. Optimización de Código** | Elimina código muerto, propaga constantes y simplifica bucles sin alterar la semántica del programa. | **Teoría de Grafos (CFG)**; limitado fundamentalmente por el **Teorema de Rice** (Hopcroft et al., 2007, §9.3). |
| **6. Generación de Código Objeto** | Asigna registros físicos y emite instrucciones en ensamblador o código máquina. | **Autómatas de árbol** y algoritmos de coloración de grafos de interferencia. |

### 3.2. Ejemplos Concretos

1. **Análisis Léxico — Expresión regular y AFD para identificadores:**
   - **Expresión regular:** $[a\text{-}zA\text{-}Z\_]([a\text{-}zA\text{-}Z0\text{-}9\_])^*$
   - **AFD equivalente (construido en AUTECH):**
     $$M_{\text{id}} = (\{q_0, q_1, q_{\text{err}}\}, \{L, D, O\}, \delta, q_0, \{q_1\})$$
     donde $L = [a\text{-}zA\text{-}Z\_]$, $D = [0\text{-}9]$, $O = \text{otro carácter}$, con transiciones $\delta(q_0, L) = q_1$, $\delta(q_0, D) = q_{\text{err}}$, $\delta(q_1, L) = q_1$, $\delta(q_1, D) = q_1$, y cualquier carácter en $O$ lleva al estado sumidero $q_{\text{err}}$.
2. **Análisis Sintáctico — GIC para expresiones aritméticas y derivación:**
   - **Gramática $G = (\{E, T, F\}, \{+, *, (, ), \text{id}\}, P, E)$:**
     $$E \to E + T \mid T, \qquad T \to T * F \mid F, \qquad F \to (E) \mid \text{id}$$
   - **Derivación izquierda para `id + id * id`:**
     $$E \Rightarrow E + T \Rightarrow T + T \Rightarrow F + T \Rightarrow \text{id} + T \Rightarrow \text{id} + T * F \Rightarrow \text{id} + F * F \Rightarrow \text{id} + \text{id} * F \Rightarrow \text{id} + \text{id} * \text{id}$$
3. **Límites de Indecidibilidad — Propiedad que ningún compilador puede decidir (Teorema de Rice):**
   - **Propiedad:** *Determinar si una instrucción o función arbitraria nunca será alcanzada en ninguna ejecución (eliminación total de código muerto) o si un programa se detiene para toda entrada.*
   - **Justificación:** Por el **Teorema de Rice** (Hopcroft et al., 2007, §9.3), toda propiedad semántica no trivial de los lenguajes reconocidos por Máquinas de Turing es **indecidible**. Dado que los lenguajes de programación generales son Turing-completos, ningún compilador puede decidir de manera exacta y general si dos programas son semánticamente equivalentes o si una rama arbitraria es inalcanzable; por ello los compiladores aplican aproximaciones conservadoras (análisis estático seguro).

### 3.3. Discusión
La Teoría de la Computación proporciona el fundamento matemático que permite separar el diseño de un compilador en etapas modulares con garantías formales: los AFD garantizan un escaneo léxico en tiempo lineal $O(n)$ sin retrocesos; las GIC deterministas permiten generar analizadores sintácticos automáticamente (como Bison/ANTLR); y los teoremas de indecidibilidad delimitan exactamente hasta dónde puede llegar un optimizador automático sin comprometer la terminación del compilador.

---

## Conclusiones

La experimentación en AUTECH confirmó la diferencia operativa entre decidir y reconocer: mientras los decisores de $0^n 1^n$ y $a^n b^n c^n$ garantizan detención acotada cuadráticamente para toda entrada, una sola transición cíclica sobre un caso rechazado convierte la máquina en un reconocedor que no se detiene. Asimismo, el modelado de los jarrones y de la mochila evidenció cómo la estructura del problema dicta el modelo formal adecuado y por qué la decidibilidad no implica eficiencia polinomial. Finalmente, el estudio de las fases de un compilador demostró que los autómatas, las gramáticas y el Teorema de Rice constituyen la base teórica indispensable de los lenguajes de programación modernos.

---

## Referencias (APA 7a edición)

- Aho, A. V., Lam, M. S., Sethi, R., & Ullman, J. D. (2007). *Compilers: Principles, techniques, and tools* (2.ª ed.). Pearson Addison-Wesley.
- Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y computación* (3.ª ed.). Pearson Educación.
- Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.
