from zoneinfo import ZoneInfo

from app.prompts.system import compose_prompt
from datetime import datetime, timedelta

DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

def build_calendar_prompt(user_name: str) -> str:
    now = datetime.now(ZoneInfo("Europe/Madrid"))
    hora_actual = now.strftime("%H:%M")

    # Generamos los próximos 14 días para facilitar el trabajo del modelo con fechas exactas y evitar errores de cálculo de fechas.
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

    calendario_ref = "\n".join(proximos_dias)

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