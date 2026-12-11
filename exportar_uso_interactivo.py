#!/usr/bin/env python3
"""
Exporta el uso de las sesiones interactivas de Claude Code de este proyecto
a logs/uso_interactivo.jsonl, con los mismos campos que logs/uso.jsonl
(el registro del modo automático), para el informe de Power BI.

De dónde salen los datos. Claude Code guarda cada sesión en
~/.claude/projects/<carpeta del proyecto>/<sesión>.jsonl, y los subagentes
en <sesión>/subagents/. Cada respuesta del modelo trae sus tokens; cada
turno, su duración. Claude Code borra esos archivos a los 30 días: este
script guarda lo leído en logs/.uso_interactivo_cache.json, así que lo ya
exportado no se pierde aunque el original desaparezca.

Una sesión retomada o bifurcada copia el historial de la anterior. Por eso
cada mensaje y cada turno se cuentan una sola vez, en la primera sesión
donde aparecen.

El costo es de lista: lo que costaría por API, con los precios de abajo
(los de Opus y Sonnet coinciden al centavo con los de Claude Code; Haiku es
aproximado y pesa menos del 0,2 %). Cuenta las respuestas que quedan en el
registro de la sesión. Algunas llamadas internas de Claude Code no quedan
ahí (títulos, resúmenes de páginas web, compactación), así que el total
suele quedar entre un 2 y un 15 % por debajo del costo que muestra Claude Code.

Una fila por sesión, día y modelo:
    cuando        primer mensaje de ese día (hora local)
    paso          "interactivo"
    detalle       id de la sesión
    titulo        título que Claude Code le dio a la sesión
    modelo        modelo
    turnos        pedidos tuyos en ese día (solo en la fila del modelo principal)
    segundos      tiempo de trabajo de Claude en esos turnos (ídem)
    llamadas      respuestas del modelo
    costo_usd, entrada, cache_escrita, cache_leida, salida

Uso:
    python exportar_uso_interactivo.py          exporta y muestra un resumen
    python exportar_uso_interactivo.py --hook   lo llama el hook SessionEnd
"""

import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
LOGS = RAIZ / "logs"
SALIDA = LOGS / "uso_interactivo.jsonl"
CACHE = LOGS / ".uso_interactivo_cache.json"

# USD por millón de tokens: entrada, salida, caché leída,
# escritura de caché 5 min, escritura de caché 1 h.
# Verificados contra el costo de Claude Code el 10.12.2026.
PRECIOS = {
    "claude-opus-5-5": (4.00, 20.00, 0.20, 5.00, 8.00),
    "claude-sonnet-5": (2.00, 10.00, 0.20, 2.50, 4.00),
    "claude-haiku-5-5": (0.20, 1.00, 0.02, 0.25, 0.40),  # aproximado
}


def carpeta_sesiones(transcripcion=None):
    """La carpeta de Claude Code con las sesiones de este proyecto."""
    if transcripcion:
        return Path(transcripcion).parent
    base = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "projects"
    nombre = re.sub(r"[^A-Za-z0-9]", "-", str(RAIZ)).lower()
    for d in base.iterdir() if base.exists() else []:
        if d.is_dir() and d.name.lower() == nombre:
            return d
    return None


def tokens(uso):
    """Entrada, salida, caché leída, escritura 5 min y 1 h de una respuesta."""
    partes = uso.get("iterations") or [uso]
    t = [0, 0, 0, 0, 0]
    for p in partes:
        cc = p.get("cache_creation") or {}
        e5 = cc.get("ephemeral_5m_input_tokens")
        e1 = cc.get("ephemeral_1h_input_tokens")
        if e5 is None and e1 is None:
            e5, e1 = p.get("cache_creation_input_tokens") or 0, 0
        t[0] += p.get("input_tokens") or 0
        t[1] += p.get("output_tokens") or 0
        t[2] += p.get("cache_read_input_tokens") or 0
        t[3] += e5 or 0
        t[4] += e1 or 0
    return t


def costo(modelo, t):
    p = PRECIOS.get(modelo)
    if p is None:
        return None
    return sum(n * precio for n, precio in zip(t, p)) / 1e6


def leer_archivo(ruta, sesion):
    """Mensajes, turnos y título de un archivo de sesión."""
    datos = {"sesion": sesion, "titulo": "", "inicio": None, "mensajes": {}, "turnos": {}}
    with ruta.open(encoding="utf-8", errors="replace") as f:
        for linea in f:
            try:
                d = json.loads(linea)
            except json.JSONDecodeError:
                continue  # la última línea puede estar a medio escribir
            tipo, ts = d.get("type"), d.get("timestamp")
            if ts and (datos["inicio"] is None or ts < datos["inicio"]):
                datos["inicio"] = ts
            if tipo == "ai-title":
                datos["titulo"] = d.get("aiTitle") or datos["titulo"]
            elif tipo == "system" and d.get("subtype") == "turn_duration" and ts:
                datos["turnos"][f"{ts}|{d.get('durationMs')}"] = [ts, d.get("durationMs") or 0]
            elif tipo == "assistant" and ts and isinstance(d.get("message"), dict):
                m = d["message"]
                modelo = m.get("model") or ""
                if m.get("id") and m.get("usage") and not modelo.startswith("<"):
                    datos["mensajes"][m["id"]] = [ts, modelo] + tokens(m["usage"])
    return datos


def actualizar_cache(carpeta):
    """Relee solo los archivos que cambiaron desde la última vez."""
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    archivos = [(p, p.stem) for p in carpeta.glob("*.jsonl")]
    archivos += [(p, p.parent.parent.name) for p in carpeta.glob("*/subagents/*.jsonl")]
    leidos = 0
    for ruta, sesion in archivos:
        clave = str(ruta.relative_to(carpeta))
        firma = [ruta.stat().st_mtime, ruta.stat().st_size]
        if cache.get(clave, {}).get("firma") == firma:
            continue
        cache[clave] = leer_archivo(ruta, sesion) | {"firma": firma}
        leidos += 1
    LOGS.mkdir(exist_ok=True)
    temporal = CACHE.with_suffix(".tmp")
    temporal.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    temporal.replace(CACHE)
    return cache, leidos


def local(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone()


def filas(cache):
    """Una fila por sesión, día y modelo; cada mensaje y turno, una sola vez."""
    principales = {k: v for k, v in cache.items() if "subagents" not in Path(k).parts}
    titulos = {v["sesion"]: v["titulo"] for v in principales.values()}
    # El modelo que más responde en el archivo principal: a él van los turnos.
    modelo_principal = {}
    for v in principales.values():
        cuenta = defaultdict(int)
        for m in v["mensajes"].values():
            cuenta[m[1]] += 1
        if cuenta:
            modelo_principal[v["sesion"]] = max(cuenta, key=cuenta.get)
    # La primera sesión donde aparece un mensaje se queda con él.
    orden = sorted(cache.values(), key=lambda v: v["inicio"] or "")
    vistos_m, vistos_t = set(), set()
    grupos = defaultdict(lambda: {"cuando": None, "turnos": 0, "ms": 0, "llamadas": 0,
                                  "t": [0, 0, 0, 0, 0], "costo": 0.0, "sin_precio": 0})
    for v in orden:
        for mid, (ts, modelo, *t) in v["mensajes"].items():
            if mid in vistos_m:
                continue
            vistos_m.add(mid)
            dia = local(ts)
            g = grupos[(v["sesion"], dia.date().isoformat(), modelo)]
            g["cuando"] = min(filter(None, [g["cuando"], dia]))
            g["llamadas"] += 1
            g["t"] = [a + b for a, b in zip(g["t"], t)]
            c = costo(modelo, t)
            if c is None:
                g["sin_precio"] += 1
            else:
                g["costo"] += c
    for v in sorted(principales.values(), key=lambda v: v["inicio"] or ""):
        for clave, (ts, ms) in v["turnos"].items():
            if clave in vistos_t:
                continue
            vistos_t.add(clave)
            dia = local(ts)
            modelo = modelo_principal.get(v["sesion"], "")
            g = grupos[(v["sesion"], dia.date().isoformat(), modelo)]
            g["cuando"] = min(filter(None, [g["cuando"], dia]))
            g["turnos"] += 1
            g["ms"] += ms
    salida = []
    for (sesion, _, modelo), g in sorted(grupos.items(), key=lambda x: x[1]["cuando"]):
        salida.append({
            "cuando": g["cuando"].replace(tzinfo=None).isoformat(timespec="seconds"),
            "paso": "interactivo",
            "detalle": sesion,
            "titulo": titulos.get(sesion, ""),
            "modelo": modelo,
            "turnos": g["turnos"],
            "segundos": round(g["ms"] / 1000, 1),
            "llamadas": g["llamadas"],
            "costo_usd": round(g["costo"], 6),
            "entrada": g["t"][0],
            "cache_escrita": g["t"][3] + g["t"][4],
            "cache_leida": g["t"][2],
            "salida": g["t"][1],
            "sin_precio": g["sin_precio"],
        })
    return salida


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    transcripcion = None
    if "--hook" in sys.argv:
        try:
            transcripcion = json.load(sys.stdin).get("transcript_path")
        except (json.JSONDecodeError, AttributeError):
            pass
    carpeta = carpeta_sesiones(transcripcion)
    if carpeta is None:
        print("No encuentro la carpeta de sesiones de Claude Code de este proyecto.")
        return 1
    cache, leidos = actualizar_cache(carpeta)
    tabla = filas(cache)
    temporal = SALIDA.with_suffix(".tmp")
    with temporal.open("w", encoding="utf-8") as f:
        for fila in tabla:
            f.write(json.dumps(fila, ensure_ascii=False) + "\n")
    temporal.replace(SALIDA)
    if "--hook" in sys.argv:
        return 0
    sesiones = {f["detalle"] for f in tabla}
    print(f"Archivos leídos de nuevo: {leidos} de {len(cache)}")
    print(f"{len(tabla)} filas · {len(sesiones)} sesiones · "
          f"{sum(f['costo_usd'] for f in tabla):.2f} USD · "
          f"{sum(f['segundos'] for f in tabla) / 60:.0f} minutos de trabajo")
    sin_precio = sum(f["sin_precio"] for f in tabla)
    if sin_precio:
        modelos = sorted({f["modelo"] for f in tabla if f["sin_precio"]})
        print(f"OJO: {sin_precio} respuestas sin precio ({', '.join(modelos)}): agrégalo a PRECIOS.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
