from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from psycopg_pool import AsyncConnectionPool
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from sqlalchemy import text
from fastembed import TextEmbedding

from app.api import chat_router, auth_router, user_router
from app.core.config import settings
from app.core.database import engine, Base
from app.agents.graph import get_compiled_graph
from app.models.note_embedding import NoteEmbedding
# Lifespan event to create database tables on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 0. Habilitar extensión pgvector antes de crear tablas
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))

    # 1. Tus tablas actuales de SQLAlchemy (AppToken, Note, etc.)
    Base.metadata.create_all(bind=engine)

    # 2. Precargar modelo de embeddings en memoria (evita cold-start)
    app.state.embedding_model = TextEmbedding(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )

    # 3. Pool asíncrono y tablas de checkpoints de LangGraph
    db_uri = (
        f"postgresql://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}"
        f"@db_ev:5432/{settings.POSTGRES_DB}"
    )

    async with AsyncConnectionPool(
        conninfo=db_uri,
        max_size=10,
        kwargs={"autocommit": True, "prepare_threshold": 0},
    ) as pool:
        checkpointer = AsyncPostgresSaver(pool)
        await checkpointer.setup()

        app.state.ev_graph = get_compiled_graph(checkpointer)
        yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:3000"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar los enrutadores
app.include_router(chat_router.router)
app.include_router(auth_router.router)
app.include_router(user_router.router)