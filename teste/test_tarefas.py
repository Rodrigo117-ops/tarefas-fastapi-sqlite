from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_criar_tarefa():
    response = client.post(
        "/tarefas",
        json={
            "titulo": "Testar API",
            "descricao": "Criando tarefa via teste"
        }
    )
    assert response.status_code == 201

    data = response.json()
    assert data["titulo"] == "Testar API"
    assert data["descricao"] == "Criando tarefa via teste"
    assert data["concluida"] is False


def test_listar_tarefas():
    response = client.get("/tarefas")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_atualizar_tarefa():
    # cria primeiro
    create = client.post(
        "/tarefas",
        json={"titulo": "Atualizar", "descricao": "Antes"}
    )
    tarefa_id = create.json()["id"]

    # atualiza
    response = client.put(
        f"/tarefas/{tarefa_id}",
        json={
            "titulo": "Atualizar",
            "descricao": "Depois",
            "concluida": True
        }
    )
    assert response.status_code == 200
    assert response.json()["concluida"] is True


def test_deletar_tarefa():
    # cria primeiro
    create = client.post(
        "/tarefas",
        json={"titulo": "Excluir", "descricao": None}
    )
    tarefa_id = create.json()["id"]

    # deleta
    response = client.delete(f"/tarefas/{tarefa_id}")
    assert response.status_code == 204
