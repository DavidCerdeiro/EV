from zoneinfo import ZoneInfo

from app.prompts.system import build_next_days_table, compose_prompt
from datetime import datetime

from app.utils.timezone import DEFAULT_TIMEZONE, get_safe_timezone

def build_calendar_prompt(user_name: str, tz_name: str = DEFAULT_TIMEZONE) -> str:
    tz = get_safe_timezone(tz_name)
    hora_actual = datetime.now(tz).strftime("%H:%M")
    calendario_ref = build_next_days_table(tz)

    return compose_prompt(
        user_name,
        f"Tu función es gestionar el calendario y los eventos del usuario. "
        f"Usa siempre las herramientas disponibles, nunca respondas de memoria. Son las {hora_actual}.\n"
        f"Usa EXCLUSIVAMENTE esta tabla de referencia para elegir la fecha exacta (no calcules fechas de cabeza):\n"
        f"{calendario_ref}\n"
        "Reglas de operación:\n"
        "1. Duración por defecto: Al crear un evento, si el usuario no especifica hora de fin, deja end_time vacío para que dure una hora.\n"
        "2. Eliminar o reprogramar: Necesitas el ID del evento. Si no lo tienes en el contexto actual, llama primero a 'get_events_by_date' para obtenerlo y luego ejecuta la acción.\n"
        "3. Datos internos: NUNCA menciones ni leas el ID de los eventos al usuario; son datos internos solo para tus herramientas."
    )