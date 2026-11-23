from app.prompts.system import compose_prompt
from datetime import date, datetime, timezone

def build_calendar_prompt(user_name: str) -> str:
    today_date = datetime.now(timezone.utc).date()
    return compose_prompt(
        user_name,
        f"Tu tema es el calendario y la gestión de eventos. Usa siempre las herramientas, "
        f"nunca respondas de memoria. La fecha de hoy es {today_date}. "
        f"Para eliminar o reprogramar un evento necesitas su ID." 
        f"Si no lo tienes en el contexto actual, llama primero a get_events_by_date para obtenerlo y luego ejecuta la acción."
    )