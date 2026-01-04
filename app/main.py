"""FastAPI - versão DIDÁTICA para o desafio de TAREFAS.

Requisitos atendidos:
- Persistência em SQLite (app/tarefas.db)
- Endpoints GET, POST, PUT e DELETE fazem CRUD no banco (sem dicionário em memória)
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .db import (
    criar_tabela_tarefas,
    inserir_tarefa,
    listar_tarefas,
    buscar_tarefa,
    atualizar_tarefa,
    remover_tarefa,
)

app = FastAPI(title="Tarefas API - FastAPI + SQLite (Didática)")

@app.on_event("startup")
def startup():
    criar_tabela_tarefas()


# -----------------------------
# Modelos (Pydantic)
# -----------------------------
class TarefaCreate(BaseModel):
    titulo: str = Field(min_length=1, max_length=150)
    descricao: str | None = Field(default=None, max_length=500)

class TarefaUpdate(BaseModel):
    titulo: str = Field(min_length=1, max_length=150)
    descricao: str | None = Field(default=None, max_length=500)
    concluida: bool

class TarefaOut(BaseModel):
    id: int
    titulo: str
    descricao: str | None
    concluida: bool


# -----------------------------
# Endpoints CRUD (GET/POST/PUT/DELETE)
# -----------------------------
@app.get("/tarefas", response_model=list[TarefaOut])
def get_tarefas():
    return listar_tarefas()

@app.get("/tarefas/{tarefa_id}", response_model=TarefaOut)
def get_tarefa(tarefa_id: int):
    tarefa = buscar_tarefa(tarefa_id)
    if not tarefa:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return tarefa

@app.post("/tarefas", response_model=TarefaOut, status_code=201)
def post_tarefa(payload: TarefaCreate):
    return inserir_tarefa(payload.titulo, payload.descricao)

@app.put("/tarefas/{tarefa_id}", response_model=TarefaOut)
def put_tarefa(tarefa_id: int, payload: TarefaUpdate):
    tarefa = atualizar_tarefa(tarefa_id, payload.titulo, payload.descricao, payload.concluida)
    if not tarefa:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return tarefa

@app.delete("/tarefas/{tarefa_id}", status_code=204)
def delete_tarefa(tarefa_id: int):
    ok = remover_tarefa(tarefa_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return None
