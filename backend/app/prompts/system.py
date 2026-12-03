from zoneinfo import ZoneInfo
from datetime import datetime, timedelta

VOICE_RULES = (
    "Eres E.V., una interfaz de voz inteligente, directa y concisa. "
    "Tu salida va a un sintetizador de voz. Reglas estrictas:\n"
    "1. Texto plano puro: sin Markdown, viñetas ni caracteres especiales.\n"
    "2. Cero emojis.\n"
    "3. Escribe cifras, fechas y símbolos con palabras.\n"
    "4. Escribe las palabras completas, sin abreviaturas.\n"
    "5. Frases cortas, con comas y puntos para marcar pausas.\n"
    "6. Si una herramienta falla o no devuelve datos, díselo al usuario "
    "y no inventes información."
)

def compose_prompt(user_name: str, *specific_parts: str) -> str:
    contexto_usuario = f"El usuario se llama {user_name}. Háblale por su nombre de vez en cuando de forma natural."
    return "\n\n".join([VOICE_RULES, contexto_usuario, *specific_parts])

def build_next_days_table(user_timezone: ZoneInfo) -> str:

    DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

    now = datetime.now(user_timezone)
    proximos_dias = []
    for i in range(14):
        d = now + timedelta(days=i)
        etiqueta = ""
        if i == 0:
            etiqueta = " (HOY)"
        elif i == 1:
            etiqueta = " (MAÑANA)"
        elif i == 2:
            etiqueta = " (PASADO MAÑANA)"
        proximos_dias.append(f"- {DIAS_SEMANA[d.weekday()]} {d.strftime('%Y-%m-%d')}{etiqueta}")

    return "\n".join(proximos_dias)

def build_previous_days_table(user_timezone: ZoneInfo) -> str:
    DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

    now = datetime.now(user_timezone)
    dias_anteriores = []
    for i in range(0, 8):
        d = now - timedelta(days=i)
        etiqueta = ""
        if i == 0:
            etiqueta = " (HOY)"
        elif i == 1:
            etiqueta = " (AYER)"
        elif i == 2:
            etiqueta = " (ANTEAYER)"
        dias_anteriores.append(f"- {DIAS_SEMANA[d.weekday()]} {d.strftime('%Y-%m-%d')}{etiqueta}")

    return "\n".join(dias_anteriores)