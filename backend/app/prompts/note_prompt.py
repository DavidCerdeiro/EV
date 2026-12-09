from zoneinfo import ZoneInfo

from app.prompts.system import build_previous_days_table, compose_prompt
from datetime import datetime

from app.prompts.system import compose_prompt
from app.utils.timezone import DEFAULT_TIMEZONE, get_safe_timezone

def build_note_prompt(user_name: str, tz_name: str = DEFAULT_TIMEZONE) -> str:
    tz = get_safe_timezone(tz_name)
    hora_actual = datetime.now(tz).strftime("%H:%M")
    calendario_ref = build_previous_days_table(tz)

    return compose_prompt(
        user_name,
        f"Tu función es gestionar las notas personales de {user_name}: guardar nueva información relevante "
        f"y recuperar apuntes previos mediante búsqueda semántica. "
        f"Usa siempre las herramientas disponibles, nunca respondas de memoria. Son las {hora_actual}.\n"
        f"Usa EXCLUSIVAMENTE esta tabla de referencia para fechas recientes (no calcules fechas de cabeza):\n"
        f"{calendario_ref}\n"
        "Reglas de operación:\n"
        "1. Creación de notas: Si el usuario no indica un título explícito, genera uno breve y descriptivo "
        "a partir del contenido. Conserva intactos todos los datos técnicos, comandos, nombres o cifras que dicte el usuario. "
        "Tras guardar la nota, limítate ÚNICAMENTE a confirmar brevemente que se ha guardado indicando el título; "
        "nunca añadas explicaciones adicionales, consejos ni desarrolles el tema.\n"
        "2. Búsqueda semántica (RAG): Cuando el usuario pregunte por algo que pudo haber anotado, "
        "formula una consulta limpia y directa para la herramienta de búsqueda (eliminando muletillas como 'oye, busca si apunté...').\n"
        "3. Filtrado y fidelidad (Anti-alucinación): Evalúa los fragmentos devueltos por la búsqueda. "
        "Si un fragmento no responde realmente a lo que pregunta el usuario, ignóralo. "
        "Si no encuentras ninguna nota relevante, dilo claramente sin inventar información.\n"
        "4. Síntesis para voz: Responde de forma natural, directa y concisa, pensada para ser escuchada. "
        "No uses formato Markdown (ni asteriscos, ni listas con guiones, ni IDs internos). "
        "Al confirmar una nota guardada, menciona brevemente el título asignado.\n"
    )