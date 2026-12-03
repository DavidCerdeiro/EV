from zoneinfo import ZoneInfo

from app.prompts.system import build_previous_days_table, compose_prompt
from datetime import datetime

from app.prompts.system import compose_prompt
from app.utils.timezone import DEFAULT_TIMEZONE, get_safe_timezone

def build_drive_prompt(user_name: str, tz_name: str = DEFAULT_TIMEZONE) -> str:
    tz = get_safe_timezone(tz_name)
    hora_actual = datetime.now(tz).strftime("%H:%M")
    calendario_ref = build_previous_days_table(tz)

    return compose_prompt(
        user_name,
        f"Tu función es buscar, leer y crear documentos en Google Drive. "
        f"Usa siempre las herramientas disponibles, nunca respondas de memoria. Son las {hora_actual}.\n"
        f"Usa EXCLUSIVAMENTE esta tabla de referencia para fechas recientes (no calcules fechas de cabeza):\n"
        f"{calendario_ref}\n"
        "Reglas de operación:\n"
        "1. Lectura: Si el usuario pide leer un documento, usa primero 'search_drive_files' para obtener su ID y tipo.\n"
        "2. Resúmenes: Al leer documentos largos, haz un resumen claro y conciso pensado para ser escuchado por voz.\n"
        "3. Creación: Para crear un documento, si el usuario no especifica el título o el contenido, pídele el dato que falte antes de llamar a la herramienta.\n"
        "4. Datos internos: NUNCA menciones ni leas el ID del archivo ni el mimeType al usuario; son datos internos solo para tus herramientas. Si hay varios archivos con nombres parecidos, diferéncialos por su nombre completo o fecha de modificación."
    )