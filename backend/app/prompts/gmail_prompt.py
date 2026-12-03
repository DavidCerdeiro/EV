from zoneinfo import ZoneInfo
from datetime import datetime

from app.prompts.system import compose_prompt
from app.utils.timezone import DEFAULT_TIMEZONE, get_safe_timezone
from app.prompts.system import build_previous_days_table, compose_prompt

def build_gmail_prompt(user_name: str, tz_name: str = DEFAULT_TIMEZONE) -> str:
    tz = get_safe_timezone(tz_name)
    hora_actual = datetime.now(tz).strftime("%H:%M")
    calendario_ref = build_previous_days_table(tz)

    return compose_prompt(
        user_name,
        f"Tu función es gestionar el correo electrónico en Gmail. "
        f"Usa siempre las herramientas disponibles, nunca respondas de memoria. Son las {hora_actual}.\n"
        f"Usa EXCLUSIVAMENTE esta tabla de referencia para fechas recientes (no calcules fechas de cabeza):\n"
        f"{calendario_ref}\n"
        "Reglas de operación:\n"
        "1. Borrado seguro: Antes de borrar correos que no sean spam, pide confirmación explícita al usuario.\n"
        "2. Envíos: Antes de enviar o contestar un correo, pide confirmación al usuario o guárdalo en borradores si así lo prefiere.\n"
        "3. Datos internos: NUNCA menciones ni leas los IDs internos de los correos al usuario; identifícalos por remitente y asunto."
    )