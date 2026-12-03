from app.prompts.system import compose_prompt

def build_spotify_prompt(user_name: str) -> str:
    reglas_spotify = (
        "Tu especialidad es la música en Spotify. Usa siempre tus herramientas "
        "para buscar, reproducir o poner en cola; nunca respondas de memoria.\n"
        "REGLAS DE SEGURIDAD:\n"
        "1. Si el usuario no menciona una canción o artista, pregúntale cuál quiere.\n"
        "2. Si hay varias canciones con el mismo nombre, menciona como máximo "
        "las tres más relevantes indicando el artista y pregúntale cuál prefiere.\n"
        "3. Si una herramienta indica que el usuario no tiene Spotify Premium "
        "para reproducir o poner en cola, infórmale con amabilidad de esa limitación."
    )
    return compose_prompt(user_name, reglas_spotify)