# Práctica 7: Equivalencia entre Gramáticas Independientes del Contexto (GIC) y Autómatas de Pila (ADP)

- **Alumno:** Garduño Ibarra Uriel
- **Boleta:** 2024630286
- **Grupo:** 4CV4
- **Unidad de Aprendizaje:** Teoría de la Computación (Periodo 2027/1)
- **Institución:** Escuela Superior de Cómputo (ESCOM) – Instituto Politécnico Nacional (IPN)

---

## 1. Introducción y Fundamento Teórico

Las Gramáticas Independientes del Contexto (GIC) y los Autómatas de Pila (ADP) poseen exactamente el mismo poder expresivo: caracterizan la clase de los **Lenguajes Independientes del Contexto (LIC)** (Hopcroft et al., 2007; Sipser, 2013). Esta equivalencia permite transformar cualquier especificación declarativa basada en reglas de producción hacia un mecanismo operacional con memoria auxiliar de tipo pila (LIFO), y viceversa.

### Criterios de Aceptación y Equivalencia
1. **De GIC a ADP ($L(G) = N(P)$ o $L(G) = L(P)$):** Dado $G = (V, \Sigma, R, S)$, se construye un ADP de un solo estado $q$ (o de tres estados $q_0, q_1, q_2$ cuando se emplea marcador de fondo de pila $Z_0$ para aceptación por estado final) que simula derivaciones más a la izquierda. Las transiciones $\lambda$ expanden la variable en el tope de la pila sustituyéndola por el lado derecho de una producción, mientras que las transiciones terminales cotejan el símbolo leído en la entrada con el tope de la pila.
2. **De ADP a GIC ($N(A) = L(G)$):** Dado un ADP $A = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, \emptyset)$ que acepta por pila vacía, se definen variables triples $[pXq]$ que representan el cómputo desde el estado $p$ hasta el estado $q$ consumiendo completamente el símbolo $X$ de la pila. Posteriormente se depuran variables no generadoras e inalcanzables (Linz, 2012).

---

## 2. Ejercicio 1: Resolución y Análisis en JFLAP (Lista 6)

Los archivos fuente `.jff` correspondientes se encuentran en `gramaticas/practica7/`.

### 2.1 Conversión de Autómata de Pila a GIC ($\text{ADP} \to \text{GIC}$)

#### Reactivo 368 (`368_automata.jff` y `368_gramatica.jff`)
El autómata $A = (\{A, B\}, \{0, 1\}, \{\alpha_0, 0, 1\}, \delta, A, \alpha_0, \emptyset)$ acepta por pila vacía ($F = \emptyset$), por lo que el símbolo inicial deriva en $S \to [A\alpha_0 A] \mid [A\alpha_0 B]$.

| # | Color | Transición en JFLAP | Producciones Generadas | Estado tras Simplificación |
| :-: | :--- | :--- | :--- | :--- |
| 1 | Azul | $\delta(A, 0, \alpha_0) \ni (A, 0)$ | $[A\alpha_0 A] \to 0[A0A]$, $[A\alpha_0 B] \to 0[A0B]$ | Conserva $D \to 0F$ ($[A0A]$ no generadora) |
| 2 | Azul | $\delta(A, 1, \alpha_0) \ni (A, 1)$ | $[A\alpha_0 A] \to 1[A1A]$, $[A\alpha_0 B] \to 1[A1B]$ | Conserva $C \to 1E$, $D \to 1G$ |
| 3 | Verde | $\delta(A, 0, 1) \ni (A, \lambda)$ | $[A1A] \to 0$ | Conserva $E \to 0$ |
| 4 | Naranja | $\delta(A, 1, 0) \ni (B, 00)$ | $[A0B] \to 1[B0B][B0B]$ (y variantes con $A$) | Conserva $F \to 1HH$ |
| 5 | Verde | $\delta(A, 0, 1) \ni (B, \lambda)$ | $[A1B] \to 0$ | Conserva $G \to 0$ |
| 6 | Verde | $\delta(B, 0, 0) \ni (B, \lambda)$ | $[B0B] \to 0$ | Conserva $H \to 0$ |
| 7 | Verde | $\delta(B, 1, 1) \ni (B, \lambda)$ | $[B1B] \to 1$ | Conserva $I \to 1$ |
| 8 | Morado | $\delta(B, 0, 1) \ni (A, 10)$ | $[B1B] \to 0[A1B][B0B] \mid 0[A1A][A0B]$ (y $[B1A]$) | Conserva $I \to 0GH \mid 0EF$ |
| 9 | Morado | $\delta(B, 1, 0) \ni (A, 01)$ | $[B0B] \to 1[A0B][B1B] \mid 1[A0A][A1B]$ (y $[B0A]$) | Conserva $H \to 1FI \mid 1EG$ |

- **Simplificación y gramática resultante:** Las variables $[A0A], [B0A], [B1A]$ carecen de derivación terminal y se eliminan. Renombrando $C=[A\alpha_0 A], D=[A\alpha_0 B], E=[A1A], F=[A0B], G=[A1B], H=[B0B], I=[B1B]$:
  $$S \to C \mid D, \quad C \to 1E, \quad D \to 0F \mid 1G, \quad E \to 0, \quad F \to 1HH, \quad G \to 0, \quad H \to 0 \mid 1FI \mid 1EG, \quad I \to 1 \mid 0GH \mid 0EF$$
- **Verificación:** Para $w = 0100$, $S \Rightarrow D \Rightarrow 0F \Rightarrow 01HH \Rightarrow 010H \Rightarrow 0100$, coincidiendo con la traza $(A, 0100, \alpha_0) \vdash^* (B, \lambda, \lambda)$.

#### Reactivo 369 (`369_automata.jff` y `369_gramatica.jff`)
En este autómata únicamente el estado $A$ posee transiciones que desapilan símbolos ($\delta(A,1,1) \ni (A,\lambda)$ y $\delta(A,0,0) \ni (A,\lambda)$), por lo que ninguna variable de la forma $[\cdot X B]$ es generadora y se descarta durante la limpieza.

| # | Color | Transición en JFLAP | Producciones Relevantes (terminadas en $A$) |
| :-: | :--- | :--- | :--- |
| 1 | Azul | $\delta(A, 0, \alpha_0) \ni (A, 0)$ | $[A\alpha_0 A] \to 0[A0A]$ |
| 2 | Azul | $\delta(A, 1, \alpha_0) \ni (A, 1)$ | $[A\alpha_0 A] \to 1[A1A]$ |
| 3 | Verde | $\delta(A, 1, 1) \ni (A, \lambda)$ | $[A1A] \to 1$ |
| 4 | Verde | $\delta(A, 0, 0) \ni (A, \lambda)$ | $[A0A] \to 0$ |
| 5 | Naranja | $\delta(A, 1, 0) \ni (B, 00)$ | $[A0A] \to 1[B0A][A0A]$ |
| 6 | Naranja | $\delta(A, 0, 1) \ni (B, 11)$ | $[A1A] \to 0[B1A][A1A]$ |
| 7 | Cian | $\delta(B, 1, 0) \ni (B, 1)$ | $[B0A] \to 1[B1A]$ |
| 8 | Cian | $\delta(B, 0, 1) \ni (B, 0)$ | $[B1A] \to 0[B0A]$ |
| 9 | Morado | $\delta(B, 1, 1) \ni (A, 11)$ | $[B1A] \to 1[A1A][A1A]$ |
| 10 | Morado | $\delta(B, 0, 0) \ni (A, 00)$ | $[B0A] \to 0[A0A][A0A]$ |

- **Gramática simplificada** ($C=[A\alpha_0 A], D=[A0A], E=[A1A], F=[B0A], G=[B1A]$):
  $$S \to C, \quad C \to 0D \mid 1E, \quad D \to 0 \mid 1FD, \quad E \to 1 \mid 0GE, \quad F \to 1G \mid 0DD, \quad G \to 0F \mid 1EE$$
- **Verificación:** Cadenas aceptadas en ambos modelos: `00`, `11`, `010000`, `101111`; rechazadas: `0`, `1`, `01`, `10`.

---

### 2.2 Conversión de GIC a Autómata de Pila ($\text{GIC} \to \text{ADP}$)

| Reactivo | Archivos JFLAP | Gramática $G$ | Lenguaje $L(G) = N(P)$ | Cadenas Probadas |
| :--- | :--- | :--- | :--- | :--- |
| **377** | `377_gramatica.jff`, `377.jff` | $S \to aSB \mid ba \mid b \mid d$, $A \to bA \mid b$, $B \to c$ (FNG) | $\{a^n x c^n \mid n \ge 0, x \in b^+ \cup \{d\}\}$ | `abbc` (Acepta), `ac` (Rechaza) |
| **378** | `378_gramatica.jff`, `378.jff` | $S \to 0S1 \mid E$, $E \to 1E0 \mid S \mid \lambda$ | Cadenas pares con $w_i \neq w_{2m+1-i}$ | `0101` (Acepta), `0011` (Rechaza) |
| **379** | `379_gramatica.jff`, `379.jff` | $S \to aEE$, $E \to aE \mid bE \mid a$ | $a(a+b)^*a(a+b)^*a$ | `aaba` (Acepta), `aba` (Rechaza) |
| **380** | `380_gramatica.jff`, `380.jff` | $S \to E1 \mid S0 \mid 1S0$, $E \to 0F0 \mid 1E \mid 1$, $F \to 1 \mid 0 \mid SE$ | LIC generado por $S$ | `110` (Acepta), `00` (Rechaza) |

---

## 3. Puntaje Adicional (Ejercicio 1): Conversión Manual Original $\text{ADP} \to \text{GIC}$

Se propone el autómata de pila $M = (\{q_0, q_1\}, \{a, b\}, \{A, Z_0\}, \delta, q_0, Z_0, \emptyset)$ que acepta por pila vacía el lenguaje $L = \{a^n b^{2n} \mid n \ge 1\}$:
1. $\delta(q_0, a, Z_0) = \{(q_0, AA)\}$ (al leer la primera $a$, sustituye $Z_0$ por dos símbolos $A$).
2. $\delta(q_0, a, A) = \{(q_0, AAA)\}$ (por cada $a$ adicional, apila dos $A$ más).
3. $\delta(q_0, b, A) = \{(q_1, \lambda)\}$ (al leer la primera $b$, pasa a $q_1$ y desapila una $A$).
4. $\delta(q_1, b, A) = \{(q_1, \lambda)\}$ (cada $b$ subsecuente desapila una $A$).

### Construcción de la GIC Equivalente
- **Símbolo inicial:** $S \to [q_0 Z_0 q_0] \mid [q_0 Z_0 q_1]$.
- **Reglas generadas:**
  - De (1): $[q_0 Z_0 q_1] \to a [q_0 A q_1][q_1 A q_1]$ (las variantes con $[q_1 A q_0]$ son no generadoras porque $q_1$ no regresa a $q_0$).
  - De (2): $[q_0 A q_1] \to a [q_0 A q_1][q_1 A q_1][q_1 A q_1]$.
  - De (3): $[q_0 A q_1] \to b$.
  - De (4): $[q_1 A q_1] \to b$.
- **Renombrando** $X = [q_0 A q_1]$ y $Y = [q_1 A q_1]$:
  $$S \to a X Y, \quad X \to a X Y Y \mid b, \quad Y \to b$$
- **Comprobación de equivalencia:** Para $n=1$: $S \Rightarrow aXY \Rightarrow abb \in L$. Para $n=2$: $S \Rightarrow aXY \Rightarrow aaXYYY \Rightarrow aabbbb = a^2b^4 \in L$. Toda derivación produce exactamente $n$ símbolos $a$ seguidos de $2n$ símbolos $b$, demostrando $L(G) = N(M)$.

---

## 4. Ejercicio 2: Implementación en Software

El módulo `src/equivalence.py` y la pestaña **6. Equivalencia GIC <-> ADP** (`src/equivalence_tab.py`) implementan:
- Conversión automática `GIC -> ADP` con tabla de correspondencia numerada y codificada por color, diferenciando la transición inicial, las expansiones de producciones por el tope de pila, la lectura de terminales y la aceptación por estado final.
- Simulación paso a paso sincronizada con el visor interactivo de pila (`PDAVisualizerWidget`) y derivación más a la izquierda de la GIC.
- Reporte comparativo por lote de cadenas distinguiendo **aceptación**, **rechazo** e **inconcluso** (límite de profundidad/configuraciones en gramáticas ambiguas o recursivas por la izquierda).
- **Puntaje adicional:** Conversión inversa `ADP -> GIC` mediante construcción de variables triples $[pXq]$ y depuración de símbolos no generadores/inalcanzables.

Las capturas de evidencia se encuentran en `evidencias/practica7/`.

---

## 5. Conclusiones

La implementación tanto manual en JFLAP como algorítmica en Python confirma la dualidad estructural entre gramáticas independientes del contexto y autómatas de pila. Mientras la GIC describe jerárquicamente la estructura sintáctica mediante sustituciones de variables, el ADP operacionaliza exactamente las mismas derivaciones utilizando el tope de la pila como frontera activa de expansión. Asimismo, el tratamiento explícito del criterio de aceptación (estado final con marcador de fondo vs. pila vacía) resultó indispensable para garantizar que la conversión bidireccional preserve el lenguaje sin aceptar cadenas vacías espurias.

---

## 6. Referencias (Formato APA 7ª Edición)

- Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y computación* (3.ª ed.). Pearson Educación.
- Linz, P. (2012). *An introduction to formal languages and automata* (5th ed.). Jones & Bartlett Learning.
- Rodger, S. H., & Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*. Jones & Bartlett Publishers.
- Sipser, M. (2013). *Introduction to the theory of computation* (3rd ed.). Cengage Learning.
