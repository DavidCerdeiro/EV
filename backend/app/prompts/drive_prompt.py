from zoneinfo import ZoneInfo

from app.prompts.system import build_previous_days_table, compose_prompt
from datetime import datetime

from app.prompts.system import compose_prompt

def build_drive_prompt(user_name: str) -> str:
    now = datetime.now(ZoneInfo("Europe/Madrid"))
    hora_actual = now.strftime("%H:%M")
    calendario_ref = build_previous_days_table()

    return compose_prompt(
        user_name,
        f"Tu tema es buscar, leer y crear documentos en Google Drive. Usa siempre las herramientas, "
        f"nunca respondas de memoria. Son las {hora_actual}.\n"
        f"Reglas de operación:\n"
        f"1. Si el usuario pide leer un documento, usa primero 'search_drive_files' para obtener su ID y tipo.\n"
        f"2. Al leer documentos largos, haz un resumen claro y conciso pensado para ser escuchado por voz.\n"
        f"3. Para crear un documento, si el usuario no especifica el contenido o el título, pídele el dato que falte antes de llamar a la herramienta.\n"
        f"4. NUNCA menciones ni leas el ID del archivo ni el mimeType al usuario; son datos internos solo para tus herramientas. "
f"Si hay varios archivos con nombres parecidos, diferéncialos por su nombre completo o fecha de modificación.\n"
        f"Usa EXCLUSIVAMENTE esta tabla de referencia para fechas recientes (no calcules fechas de cabeza):\n"
        f"{calendario_ref}"
    )