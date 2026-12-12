# Práctica 8: Máquinas de Turing y Lenguajes Recursivamente Enumerables

- **Institución:** Instituto Politécnico Nacional — Escuela Superior de Cómputo (ESCOM)
- **Unidad de Aprendizaje:** Teoría de la Computación (Plan 2020)
- **Periodo:** 2027/1 | **Grupo:** 4CV4
- **Alumno:** Garduño Ibarra Uriel (`2024630286`)

---

## 1. Fundamento Formal y Convenciones

Siguiendo la notación de Hopcroft, Motwani y Ullman (2007, cap. 8), una Máquina de Turing determinista de una cinta se define como la 7-tupla:

$$M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$$

donde $Q$ es el conjunto finito de estados, $\Sigma$ es el alfabeto de entrada, $\Gamma$ es el alfabeto de cinta con $\Sigma \subset \Gamma$ y $B \in \Gamma \setminus \Sigma$ es el símbolo blanco, $q_0 \in Q$ es el estado inicial, $F \subseteq Q$ es el conjunto de estados de aceptación y $\delta: Q \times \Gamma \to Q \times \Gamma \times \{L, R\}$ es la función parcial de transición. Una descripción instantánea (DI) se representa mediante $X_1 \cdots X_{i-1} q X_i \cdots X_n$.

### Eliminación del movimiento estacionario ($S$) mediante $\{L, R\}$
En JFLAP algunas transiciones emplean el movimiento estacionario $S$, como $\delta(q_0, \Box) = (q_f, \Box, S)$ en el reactivo 393 o $\delta(q_0, \Box) = (q_f, 0, S)$ en el reactivo 401. Cualquier transición $\delta(q, a) = (p, b, S)$ se simula exactamente usando sólo movimientos $L$ y $R$ introduciendo un estado auxiliar $p'$ que escribe $b$, se desplaza una celda a la derecha ($R$) y regresa inmediatamente a la izquierda ($L$) conservando el símbolo leído sin alterarlo:

$$\delta(q, a) = (p', b, R), \qquad \delta(p', x) = (p, x, L) \quad \forall x \in \Gamma$$

De este modo la cabeza termina sobre la misma celda original con el símbolo $b$ escrito y en el estado $p$.

---

## 2. Ejercicio 1: Máquinas de Turing de la 7a Lista (393–408)

Los archivos JFLAP de todas las máquinas se encuentran en `maquinas/practica8/` (`ej393.jff` a `ej408.jff`) y el documento original resuelto en `docs/practica8/Lista7_TC.pdf`.

| Reactivo | Tipo / Lenguaje o Función | Tupla Formal $M = (Q,\Sigma,\Gamma,\delta,q_0,B,F)$ | Detención y Clasificación |
| :--- | :--- | :--- | :--- |
| **393** | Reconocedor: binarios con $\#_0(w) = \#_1(w)$ | $Q=\{q_0,q_1,q_2,q_3,q_f\}$, $\Sigma=\{0,1\}$, $\Gamma=\{0,1,X,B\}$, $F=\{q_f\}$ | Se detiene con toda entrada $\implies$ **Recursivo** |
| **394** | Reconocedor: $n$ ceros y $n+1$ unos ($n \ge 0$) | $Q=\{q_0,\dots,q_4,q_f\}$, $\Sigma=\{0,1\}$, $\Gamma=\{0,1,X,B\}$, $F=\{q_f\}$ | Se detiene con toda entrada $\implies$ **Recursivo** |
| **395** | Reconocedor: $L = \{a^n b^n c^n \mid n \ge 0\}$ | $Q=\{q_0,\dots,q_4,q_f\}$, $\Sigma=\{a,b,c\}$, $\Gamma=\{a,b,c,X,Y,Z,B\}$, $F=\{q_f\}$ | Se detiene con toda entrada $\implies$ **Recursivo** |
| **396** | Función: $n + 100_2$ ($n + 4$ en binario) | $Q=\{q_0,\dots,q_4,q_f\}$, $\Sigma=\{0,1\}$, $\Gamma=\{0,1,B\}$, $F=\{q_f\}$ | Función total computable ($O(|w|)$) |
| **397** | Función: $n + 11_2$ ($n + 3$ en binario) | $Q=\{q_0,\dots,q_5,q_f\}$, $\Sigma=\{0,1\}$, $\Gamma=\{0,1,B\}$, $F=\{q_f\}$ | Función total computable ($O(|w|)$) |
| **398** | Función: palíndromo par $w \mapsto w w^R$ | $Q=\{q_0,\dots,q_5,q_f\}$, $\Sigma=\{0,1\}$, $\Gamma=\{0,1,X,Y,x,y,B\}$, $F=\{q_f\}$ | Función total computable ($O(|w|^2)$) |
| **399** | Función: conversión unario $1^n \mapsto \text{bin}(n)$ | $Q=\{q_0,\dots,q_7,q_f\}$, $\Sigma=\{1\}$, $\Gamma=\{1,\#,0,B\}$, $F=\{q_f\}$ | Función total computable ($O(n \log n)$) |
| **400** | Función: inversión $w \mapsto w^R$ sobre $\{a,b\}^*$ | $Q=\{q_0,\dots,q_6,q_f\}$, $\Sigma=\{a,b\}$, $\Gamma=\{a,b,x,y,\#,B\}$, $F=\{q_f\}$ | Función total computable ($O(|w|^2)$) |
| **401** | Función: residuo $n \bmod 3$ en unario ($n \ge 1$) | $Q=\{q_0,q_1,q_2,q_f\}$, $\Sigma=\{1\}$, $\Gamma=\{1,0,2,B\}$, $F=\{q_f\}$ | Un solo recorrido ($|w|+1$ pasos) |
| **402** | Generadora: $L = \{a^{2i} \mid i \ge 1\}$ | $Q=\{q_0,\dots,q_9\}$, $\Sigma=\{a\}$, $\Gamma=\{a,\#,X,B\}$, $F=\emptyset$ | No se detiene ($L$ infinito) $\implies$ **R.E.** |
| **403** | Generadora: $\{0,1\}^*$ en orden canónico | $Q=\{q_0,\dots,q_{10}\}$, $\Sigma=\{0,1\}$, $\Gamma=\{0,1,\#,X,Y,B\}$, $F=\emptyset$ | No se detiene ($L$ infinito) $\implies$ **R.E.** |
| **404** | Análisis: cambia $1$'s en posición impar a $0$ | $Q=\{q_0,q_1,q_2\}$, $\Sigma=\{0,1\}$, $\Gamma=\{0,1,B\}$, $F=\{q_2\}$ | Siempre se detiene en $|w|+1$ pasos |
| **405** | Función: suma unaria $1^m + 1^n \mapsto 1^{m+n}$ | $Q=\{q_0,q_1,q_2,q_3,q_f\}$, $\Sigma=\{1,+\}$, $\Gamma=\{1,+,B\}$, $F=\{q_f\}$ | Se detiene con toda entrada $\implies$ **Recursivo** |
| **406** | Reconocedor: paréntesis balanceados | $Q=\{q_0,q_1,q_2,q_f\}$, $\Sigma=\{(,)\}$, $\Gamma=\{(,),X,B\}$, $F=\{q_f\}$ | Se detiene con toda entrada $\implies$ **Recursivo** |
| **407** | Multicinta (3 cintas): producto unario $1^m \times 1^n$ | $Q=\{c_0,c_1,r_1,r_2,m_0,s,b,q_f\}$, $\Sigma=\{1,x\}$, $\Gamma=\{1,x,B\}$, $F=\{q_f\}$ | Se detiene con toda entrada ($O(mn)$) |
| **408** | Multicinta (2 cintas): $L = \{a^i b a^i \mid i \ge 0\}$ | $Q=\{q_0,q_1,q_f\}$, $\Sigma=\{a,b\}$, $\Gamma=\{a,b,B\}$, $F=\{q_f\}$ | Se detiene en tiempo lineal $O(n)$ |

### Trazas de Descripciones Instantáneas Destacadas
- **Reactivo 393 (aceptada `0110`):**
  $$q_0 0110 \vdash X q_1 110 \vdash q_3 X X 10 \vdash q_3 B X X 10 \vdash q_0 X X 10 \vdash X q_0 X 10 \vdash X X q_0 10 \vdash X X X q_2 0 \vdash \cdots \vdash X X X X q_f B$$
- **Reactivo 395 (aceptada `abc` vs. rechazada `aabc`):**
  $$q_0 abc \vdash X q_1 bc \vdash X Y q_2 c \vdash X q_3 Y Z \vdash q_3 X Y Z \vdash X q_0 Y Z \vdash X Y q_4 Z \vdash X Y Z q_4 B \vdash X Y Z q_f B$$
  $$q_0 aabc \vdash X q_1 abc \vdash X a q_1 bc \vdash X a Y q_2 c \vdash X a q_3 Y Z \vdash X q_3 a Y Z \vdash q_3 X a Y Z \vdash X q_0 a Y Z \vdash X X q_1 Y Z \vdash X X Y q_1 Z \text{ (rechaza)}$$
- **Reactivo 406 (aceptada `(())` vs. rechazada `())(`):**
  $$q_0 (()) \vdash (q_0 ()) \vdash ((q_0 )) \vdash (q_1 (X) \vdash (X q_0 X) \vdash (XX q_0 ) \vdash (X q_1 XX \vdash \cdots \vdash q_f XXXX$$

---

## 3. Ejercicio 2: Software Interactivo y Máquina de Turing Universal

1. **Separación de capas:** La lógica determinista (`TuringMachine`, `TMTransition`, `TMStepSnapshot`) reside en `src/turing.py`, la importación JFLAP en `src/jff_tm_io.py` y la interfaz gráfica sobre `ft.canvas.Canvas` en `src/turing_tab.py` (pestaña `7. Máquinas de Turing`).
2. **Control de no detención:** El simulador incorpora un límite máximo de pasos configurable (`max_steps`). Cuando una máquina generadora (como 402 o 403) o con ciclo infinito alcanza dicho umbral sin detenerse, el sistema reporta explícitamente **INCONCLUSO** en lugar de rechazo.
3. **Máquina de Turing Universal (Puntaje Adicional):** La función `encode_tm_for_universal` serializa cualquier máquina $M$ y entrada $w$ en la cadena codificada `<M>#<w>` con el formato `q0=<init>;F=<aceptación>;B=<blanco>;T=<transiciones>#<w>`, la cual es interpretada y ejecutada por `run_universal_tm`.

---

## 4. Conclusiones

La implementación tanto en JFLAP como en el simulador interactivo en Python permitió comprobar experimentalmente la jerarquía entre lenguajes recursivos (decidibles en todos los casos, como los reactivos 393–395 y 406) y lenguajes recursivamente enumerables generados por máquinas que no se detienen (reactivos 402 y 403). Asimismo, la comparación entre los reactivos 395 y 408 evidenció cómo el uso de múltiples cintas reduce la complejidad temporal de $O(n^2)$ a $O(n)$ sin alterar la clase de lenguajes reconocibles.

---

## 5. Referencias (APA 7a edición)

- Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y computación* (3.ª ed.). Pearson Educación.
- Rodger, S. H., & Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*. Jones and Bartlett Publishers.
- Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.
