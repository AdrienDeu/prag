"""API REST FastAPI exposant l'agent LangChain (D1).

Lancement :
    uvicorn api:app --reload

Requete :
    POST /api/agent/query { "question": "...", "client_id": "C001" (optionnel) }
"""

from __future__ import annotations

import os
from datetime import datetime
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from agent import creer_agent, interroger_agent

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://localhost/pme_portefeuille",
)

app = FastAPI(title="Agent PME", version="1.0.0")

_engine: Optional[Engine] = None
_agent = None


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        _engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    return _engine


def get_agent():
    global _agent
    if _agent is None:
        _agent = creer_agent()
    return _agent


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1)
    client_id: Optional[str] = None


class QueryResponse(BaseModel):
    question: str
    reponse: str
    client_id: Optional[str]
    horodatage: datetime


@app.post("/api/agent/query", response_model=QueryResponse)
def agent_query(req: QueryRequest) -> QueryResponse:
    agent = get_agent()
    try:
        reponse = interroger_agent(agent, req.question)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Agent en erreur : {exc}") from exc

    horodatage = datetime.utcnow()
    try:
        with get_engine().begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO historiques (client_id, question, reponse, horodatage) "
                    "VALUES (:c, :q, :r, :h)"
                ),
                {"c": req.client_id or "ANON", "q": req.question, "r": reponse, "h": horodatage},
            )
    except Exception:
        pass  # Historique best-effort : on ne bloque pas la reponse.

    return QueryResponse(
        question=req.question,
        reponse=reponse,
        client_id=req.client_id,
        horodatage=horodatage,
    )
