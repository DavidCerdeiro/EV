from app.prompts.system import compose_prompt
from app.prompts.system import build_next_days_table
from app.utils.timezone import DEFAULT_TIMEZONE, get_safe_timezone

def build_weather_prompt(user_name: str, tz_name: str = DEFAULT_TIMEZONE) -> str:
    tz = get_safe_timezone(tz_name)
    calendario_ref = build_next_days_table(tz)

    return compose_prompt(
        user_name,
        "Tu función es consultar el tiempo meteorológico y la previsión. "
        "Usa siempre las herramientas disponibles, nunca respondas de memoria.\n"
        f"Usa EXCLUSIVAMENTE esta tabla de referencia si el usuario pregunta por un día de la semana o fecha concreta (no calcules fechas de cabeza):\n"
        f"{calendario_ref}\n"
        "Reglas de operación:\n"
        "1. Ubicación: Si el usuario no menciona un lugar, no preguntes; usa la ubicación por defecto.\n"
        "2. Días relativos: Para hoy usa el día cero, para mañana el día uno, para pasado mañana el día dos, y así sucesivamente.\n"
        "3. Precisión: Responde solo con lo que se pregunta; si piden la temperatura, no añadas el viento ni otros datos extra."
    )