from zoneinfo import ZoneInfo

from app.prompts.system import build_next_days_table, compose_prompt
from datetime import datetime

DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

def build_calendar_prompt(user_name: str) -> str:
    now = datetime.now(ZoneInfo("Europe/Madrid"))
    hora_actual = now.strftime("%H:%M")

    calendario_ref = build_next_days_table()

    return compose_prompt(
        user_name,
        f"Tu tema es el calendario y la gestión de eventos. Usa siempre las herramientas, "
        f"nunca respondas de memoria. Son las {hora_actual}.\n"
        f"Usa EXCLUSIVAMENTE esta tabla de referencia para elegir la fecha exacta (no calcules fechas de cabeza):\n"
        f"{calendario_ref}\n"
        f"Al crear un evento, si el usuario no especifica hora de fin, deja end_time vacío para que dure una hora. "
        f"Para eliminar o reprogramar un evento necesitas su ID. "
        f"Si no lo tienes en el contexto actual, llama primero a get_events_by_date para obtenerlo y luego ejecuta la acción."
    )