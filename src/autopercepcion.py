"""Frases en las que el usuario habla de cómo es él mismo (#42). No usa etiquetas.

    from src.autopercepcion import frases_sobre_si_mismo
    frases = frases_sobre_si_mismo(cargar_posts())
    # columnas: username, frase, patron, negada

Se usa en #43 (comparar cada frase con descripciones de los rasgos) y #45 (coherencia con el MBTI).

Reglas (todo en minúsculas):
- Una frase es un trozo de post separado por `.`, `!`, `?`, `;` o saltos (el dataset no tiene saltos de línea).
- Se queda si contiene una **expresión de autodescripción** en primera persona: "i'm …", "i consider myself …",
  "i tend to …", "i find it hard to …", "people tell me i'm …" (ver `PATRONES`).
- Se descartan:
  - preguntas (terminan en `?`) e hipótesis ("if i …", "i wish i …", "i'd …"), que no describen cómo es;
  - "i'm" seguido de algo que no es un rasgo ("i'm going to", "i'm sure", "i'm sorry"…, ver `NO_RASGO`)
    o de un verbo en -ing ("i'm studying"), salvo adjetivos como "outgoing" o "caring" (`ING_RASGO`);
  - frases muy cortas o muy largas.
- `negada` = la expresión va negada ("i'm not shy", "i never go out", "i rarely talk"). Las frases sobre otra persona
  ("my wife is shy") no entran porque exigimos sujeto "i"; si la frase cita a otro antes ("he said i'm …") se descarta.
- Citas de Reddit (`&gt; texto`): se descarta la primera frase tras `&gt;`, que es la citada. Sin saltos de línea no se sabe
  dónde termina una cita larga: si ocupa varias frases, las siguientes pueden quedar atribuidas al autor.
- Los apóstrofos curvos (`’`) se normalizan a rectos antes de buscar ("I’m", "don’t").
"""

from __future__ import annotations

import re

import pandas as pd

# Expresiones de autodescripción (sujeto "i"). El nombre es el patrón que se guarda en la tabla.
PATRONES = {
    "soy": r"\bi(?:'m|’m| am)\s+(?:(?:not|never|always|really|very|quite|pretty|so|too|kind of|kinda|a bit|a little|extremely|super|generally|usually|naturally|definitely|fairly|somewhat|rather|more|less|an?|the)\s+)*",
    "me_considero": r"\bi\s+(?:would\s+)?(?:consider|see|describe|call)\s+myself\b",
    "suelo": r"\bi\s+(?:tend to|usually|often|always|never|rarely|seldom|hardly ever|generally|typically|normally)\b",
    "me_cuesta": r"\bi\s+(?:find it|have a hard time|have trouble|struggle(?: to| with)?|can't stand|cannot stand)\b"
                 r"|\bi\s+(?:really\s+|just\s+|absolutely\s+)?(?:hate|love|enjoy|prefer|avoid|dislike)\s+(?:\w+ing\b|people|crowds|parties|socializing|small talk|being|meeting|talking|strangers|routine|rules|plans|change|conflict|attention|the spotlight)",
    "me_siento": r"\bi\s+(?:feel|get)\s+(?:(?:very|really|so|too|quite|pretty|a bit|kind of|kinda)\s+)*(?:awkward|anxious|nervous|uncomfortable|comfortable|lonely|drained|energized|stressed|overwhelmed|bored|guilty|insecure|confident|shy|calm|relaxed|angry|upset|irritated|worried|sad|happy)\b",
    "dicen_que_soy": r"\b(?:people|everyone|everybody|friends|my friends|others)\s+(?:say|tell me|think|often say|always say|always tell me|have told me)\s+(?:that\s+)?i(?:'m|’m| am)\b",
}

# Tras "i'm"/"i am", palabras que indican estado o acción, no un rasgo.
NO_RASGO = (
    "going", "gonna", "sure", "sorry", "glad", "talking", "saying", "trying", "thinking", "looking", "using", "getting",
    "doing", "not sure", "just", "still", "here", "in", "on", "at", "on the", "from", "currently", "now", "about",
    "assuming", "guessing", "pretty sure", "fairly sure", "afraid that", "aware", "done", "back", "out", "off", "home",
    "working", "playing", "watching", "reading", "listening", "waiting", "planning", "considering", "willing", "able",
    "unable", "allowed", "supposed", "referring", "speaking", "asking", "wondering", "curious if", "confused",
    "going to", "about to", "almost", "already", "there", "certain", "concerned", "also", "to", "impressed", "excited",
)
# Tras "i'm", un verbo en -ing es una acción ("i'm studying"), salvo estos adjetivos de rasgo.
ING_RASGO = {"outgoing", "boring", "caring", "loving", "easygoing", "demanding", "interesting", "understanding",
             "forgiving", "trusting", "accommodating", "giving", "willing", "daring", "charming", "annoying",
             "overbearing", "domineering", "calculating", "uncaring", "unforgiving", "outspoken"}

_PARTIR = re.compile(r"(?<=[.!?;])\s+|\s*(?:\*\*|•|\|)\s*")
_CITA = re.compile(r"&gt;|(?:^|\s)>")     # marca de cita de Reddit (el dataset la guarda como "&gt;")
_NEGACION = re.compile(r"\b(?:not|never|rarely|seldom|hardly|barely|no longer|isn't|don't|doesn't|can't|cannot|won't|n't)\b|n't\b")
_HIPOTESIS = re.compile(r"^(?:if|when|once|unless|maybe|perhaps)\b|\bi wish i\b|\bi'd\b|\bi would be\b|\bi could be\b|\bi might be\b")
_CITA_OTRO = re.compile(r"\b(?:he|she|they|you|my \w+)\s+(?:said|says|told|tells|thinks|thought)\b")
_SOY_NO_RASGO = re.compile(r"\bi(?:'m|’m| am)\s+(?:" + "|".join(re.escape(p) for p in NO_RASGO) + r")\b")
_CUALQUIERA = re.compile("|".join(f"(?P<{k}>{v})" for k, v in PATRONES.items()))
MIN_PALABRAS, MAX_PALABRAS = 2, 40


def _trozos(texto: str):
    """Frases del post sin las citas de otros: tras cada "&gt;" se descarta la primera frase, que es la citada.
    Como el dataset no tiene saltos de línea, no se sabe dónde acaba la cita: se asume que en el primer . ! ? ;"""
    partes = _CITA.split(texto)
    yield from _PARTIR.split(partes[0])
    for p in partes[1:]:
        yield from _PARTIR.split(p)[1:]


def _frases_de_post(texto: str):
    texto = texto.replace("’", "'").replace("‘", "'")     # apóstrofo curvo → recto ("don’t" → "don't")
    for f in _trozos(texto):
        f = f.strip(" \t\"'()[]*-_~")
        if not f:
            continue
        n = f.count(" ") + 1
        if n < MIN_PALABRAS or n > MAX_PALABRAS or f.endswith("?"):
            continue
        m = _CUALQUIERA.search(f)
        if not m:
            continue
        patron = m.lastgroup
        if patron == "soy":
            if _SOY_NO_RASGO.search(f[m.start():m.start() + 40]):
                continue
            siguiente = re.sub(r"[^\w']", "", (f[m.end():].split() or [""])[0])     # sin puntuación ("studying.")
            if siguiente.endswith("ing") and siguiente not in ING_RASGO:
                continue
        if _HIPOTESIS.search(f) or _CITA_OTRO.search(f[:m.start()]):
            continue
        # la negación cuenta si está en la expresión o en las 2 palabras siguientes ("i'm not", "i usually don't")
        trozo = m.group(0) + " " + " ".join(f[m.end():].split()[:2])
        yield f, patron, bool(_NEGACION.search(trozo))


def frases_sobre_si_mismo(posts: pd.DataFrame) -> pd.DataFrame:
    """Una fila por frase de autodescripción: username, frase (en minúsculas), patron, negada."""
    posts = posts.reset_index(drop=True)
    low = posts["body"].fillna("").str.lower()
    candidatos = low.str.contains(r"\bi\b", regex=True)        # filtro rápido: tiene que aparecer "i"
    filas = []
    for u, texto in zip(posts.loc[candidatos, "username"], low[candidatos]):
        for f, patron, negada in _frases_de_post(texto):
            filas.append((u, f, patron, negada))
    out = pd.DataFrame(filas, columns=["username", "frase", "patron", "negada"])
    return out.drop_duplicates(["username", "frase"]).reset_index(drop=True)
