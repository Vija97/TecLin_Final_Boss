# Registro de experimentos

Una fila por variante evaluada con `src.evaluate.validacion_cruzada` (5 folds, SEED 42).
Se añade en el mismo commit que el notebook que la produce. Las que salen mal también se apuntan:
explican decisiones en el notebook final y la presentación.
"Variante" es el mismo nombre con el que se guardan sus predicciones en `predicciones/`.

| Fecha | Autor | Issue | Variante | Notebook | agre | open | cons | extr | neur | **Medio** | Notas (fugas declaradas, coste, conclusión) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-04 | Vija97 | — | media | `00_plantilla.ipynb` | 31.23 | 27.85 | 30.03 | 30.62 | 32.30 | **30.41** | Predice la media de train. Es lo mínimo que hay que batir. |
| 2026-11-18 | IagoVarelaR | #5 | sbert_minilm_p50_a10 | `notebooks/05_iago_sbert.ipynb` | 30.96 | 27.72 | 29.91 | 30.32 | 32.02 | **30.18** | MiniLM congelado; hasta 50 posts/usuario (69.472 posts), SEED 42, límite de 256 tokens; media por usuario y Ridge alpha=10. Los 39 usuarios sin posts reciben vector cero. Embeddings de train/test sin ajustar el encoder ni utilizar etiquetas. Generación y guardado: 74.9 s en RTX 3050 Laptop. Mejora de 0.224 frente a la media, no concluyente según el margen del equipo. |
| 2026-11-25 | Vija97 | #32 | tfidf_ridgecv | `notebooks/32_vija97_mbti.ipynb` | 29.75 | 26.96 | 29.39 | 28.73 | 31.19 | **29.20** | TF-IDF palabras (1-2) + caracteres (char_wb 2-5), hasta 500 posts/usuario, RidgeCV (alpha con validación interna, sin trampa). Vocabulario ajustado solo con el train de cada fold. ~12 min sin GPU. |
| 2026-11-25 | Vija97 | #32 | mbti_auto | `notebooks/32_vija97_mbti.ipynb` | 29.22 | 26.69 | 28.69 | 27.83 | 30.92 | **28.67** | `tfidf_ridgecv` + 4 letras del MBTI autoidentificado (+1/−1) e indicador. Tipo extraído del propio texto, sin etiquetas. −0,53, mejora en los 5 folds. |
| 2026-11-25 | Vija97 | #32 | mbti_auto_menc | `notebooks/32_vija97_mbti.ipynb` | 29.14 | 26.59 | 28.17 | 27.39 | 30.79 | **28.41** | Como `mbti_auto` y, si no hay autoidentificación, el tipo más mencionado (≥ 3 menciones, umbral fijado de antemano). Cobertura 32 % train / 26 % test. **−0,79**, mejora en los 5 folds. |
| 2026-11-25 | Vija97 | #7 | mbti_auto_menc_limpio | `notebooks/07_vija97_limpieza.ipynb` | 29.23 | 26.58 | 28.30 | 27.40 | 30.77 | **28.46** | `mbti_auto_menc` con todas las reglas de `src/limpieza.py` (html, markdown, urls, vacíos, dedup). +0,04 frente a sin limpieza: no mejora (ruido). Normalizar solo: 28,45; quitar solo: 28,44. |
| 2026-11-30 | Vija97 | #38 | mbti_todo | `notebooks/38_vija97_autoinforme.ipynb` | 29.13 | 26.57 | 28.27 | 27.04 | 30.56 | **28.32** | `mbti_auto_menc` con TF-IDF de todos los posts (no 500). Vocabulario TF-IDF ajustado con el train de cada fold. Ridge en forma de núcleo (= RidgeCV, #36). Matrices cacheadas en `data/processed/grams_tfidf/` (~8 min/fold si no existen). −0,09: poco. |
| 2026-11-30 | Vija97 | #38 | autoinforme_p500 | `notebooks/38_vija97_autoinforme.ipynb` | 28.83 | 26.17 | 27.98 | 26.81 | 30.51 | **28.06** | + rasgos declarados por el usuario ("I'm very introverted", "high in neuroticism"…, regex sin etiquetas, 9-16 % de usuarios) en dos pasos: Ridge TF-IDF (fuera de muestra con KFold interno) → RidgeCV con MBTI y rasgos declarados. 500 posts. −0,35, mejora en los 5 folds. `alpha` del paso 1 elegido dentro de cada split interno. Reglas escritas mirando posts de train: cifra quizá algo optimista. |
| 2026-11-30 | Vija97 | #38 | autoinforme | `notebooks/38_vija97_autoinforme.ipynb` | 28.79 | 26.09 | 28.04 | 26.46 | 30.25 | **27.93** | Igual con todos los posts. **Mejor variante: −0,48 frente a `mbti_auto_menc`, mejora en los 5 folds.** |

## Envíos

| Fecha de envío | Issue | Variantes enviadas | RMSE leaderboard | Comentario |
|---|---|---|---|---|
| 2026-11-19 | #6 | `tfidf_wordchar_ridge` (CV 29.18) · `sbert_minilm_p50_a10` (CV 30.18) · `tfidf_char_ridge` (CV 29.30) | word+char **29.140** · sbert **30.159** · char **29.184** (media del resto de equipos: 30.479) | **La CV coincide con la leaderboard** (diferencias ≤ 0,12): nos podemos fiar de la validación. Puesto 3 de 14 equipos (1º: 28.750). La leaderboard no cuenta los 10 usuarios de test sin posts. Objetivo: ver si la leaderboard se parece a la CV. Las TF-IDF salen de la PR #19 (commit `c995684`), con `alpha` elegido sobre los mismos folds: su CV puede ser algo optimista. |
| 2026-11-30 | #12 | `mbti_auto_menc` (CV 28.41, principal) · `mbti_auto` (CV 28.67) · `tfidf_ridgecv` (CV 29.20) | pendiente | Objetivo: comprobar en la leaderboard si el MBTI mejora al TF-IDF (−0,79 en CV, mejora en los 5 folds). `tfidf_ridgecv` es la referencia sin MBTI: elige `alpha` con RidgeCV interno, así que su CV no es optimista como la del Envío 1. Entre las dos MBTI hay 0,26 en CV, por debajo del ruido (~0,3). Todas salen de la PR #33 (`4b3de9b`). |
