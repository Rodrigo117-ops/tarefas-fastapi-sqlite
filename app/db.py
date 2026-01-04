"""Camada de banco (SQLite) - versão DIDÁTICA para TAREFAS.

Objetivo do desafio:
- Substituir dicionário em memória por SQLite
- Implementar CRUD: inserir, listar, atualizar e remover tarefas
- Conectar endpoints GET, POST, PUT e DELETE ao banco

Tabela:
    tarefas(id, titulo, descricao, concluida)
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "tarefas.db"


@contextmanager
def get_conn():
    """Abre conexão e fecha automaticamente."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


# -----------------------------
# PASSO A) Criar tabela
# -----------------------------
def criar_tabela_tarefas() -> None:
    """Cria a tabela tarefas (se não existir)."""
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tarefas (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo     TEXT NOT NULL,
                descricao  TEXT,
                concluida  INTEGER NOT NULL DEFAULT 0 CHECK (concluida IN (0,1))
            );
            """
        )


def _row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "titulo": row["titulo"],
        "descricao": row["descricao"],
        "concluida": bool(row["concluida"]),
    }


# -----------------------------
# CRUD (usado pelos endpoints)
# -----------------------------
def inserir_tarefa(titulo: str, descricao: str | None = None) -> dict:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO tarefas (titulo, descricao) VALUES (?, ?)",
            (titulo, descricao),
        )
        tarefa_id = cur.lastrowid
    return buscar_tarefa(tarefa_id)  # type: ignore[arg-type]


def listar_tarefas() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM tarefas ORDER BY id ASC").fetchall()
        return [_row_to_dict(r) for r in rows]


def buscar_tarefa(tarefa_id: int) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM tarefas WHERE id = ?", (tarefa_id,)).fetchone()
        return _row_to_dict(row) if row else None


def atualizar_tarefa(tarefa_id: int, titulo: str, descricao: str | None, concluida: bool) -> dict | None:
    with get_conn() as conn:
        cur = conn.execute(
            """UPDATE tarefas
               SET titulo = ?, descricao = ?, concluida = ?
               WHERE id = ?""",
            (titulo, descricao, 1 if concluida else 0, tarefa_id),
        )
        if cur.rowcount == 0:
            return None
    return buscar_tarefa(tarefa_id)


def remover_tarefa(tarefa_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM tarefas WHERE id = ?", (tarefa_id,))
        return cur.rowcount > 0
