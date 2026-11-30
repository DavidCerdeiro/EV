from zoneinfo import ZoneInfo

from app.prompts.system import build_previous_days_table, compose_prompt
from datetime import datetime

from app.prompts.system import compose_prompt

def build_gmail_prompt(user_name: str) -> str:
    now = datetime.now(ZoneInfo("Europe/Madrid"))
    hora_actual = now.strftime("%H:%M")

    calendario_ref = build_previous_days_table()

    return compose_prompt(
        user_name,
        f"Tu tema es el correo electrónico (Gmail). Usa siempre las herramientas, "
        f"nunca respondas de memoria. Son las {hora_actual}.\n"
        f"Reglas de seguridad:\n"
        f"- Antes de borrar correos que no sean spam, CONFIRMA CON EL USUARIO.\n\n"
        f"Usa EXCLUSIVAMENTE esta tabla de referencia para fechas recientes (no calcules fechas de cabeza):\n"
        f"{calendario_ref}"
    )