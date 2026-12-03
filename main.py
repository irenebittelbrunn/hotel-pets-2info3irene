import json
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="API Hotel Pets",
    description="API para consultar tutores e pets"
)

CAMINHO_BANCO = Path(__file__).with_name("hotel_pets.db")
CAMINHO_JSON = Path(__file__).with_name("db.json")


def conectar():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row
    return conexao


def criar_tabelas():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tutores (
            id TEXT PRIMARY KEY,
            nome TEXT,
            telefone TEXT,
            endereco TEXT,
            email TEXT,
            cpf_cnpj TEXT,
            dataNascimento TEXT,
            observacoes TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pets (
            id TEXT PRIMARY KEY,
            nome TEXT,
            especie TEXT,
            tutorId TEXT
        )
    """)

    conexao.commit()
    conexao.close()


def carregar_dados():
    if not CAMINHO_JSON.exists():
        return

    with CAMINHO_JSON.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    conexao = conectar()
    cursor = conexao.cursor()

    quantidade_tutores = cursor.execute(
        "SELECT COUNT(*) FROM tutores"
    ).fetchone()[0]

    if quantidade_tutores == 0:
        for tutor in dados.get("tutores", []):
            endereco = tutor.get("endereco", {})
            cursor.execute("""
                INSERT OR IGNORE INTO tutores
                (id, nome, telefone, endereco, email, cpf_cnpj,
                 dataNascimento, observacoes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                tutor.get("id"),
                tutor.get("nome"),
                tutor.get("telefone"),
                json.dumps(endereco, ensure_ascii=False),
                tutor.get("email"),
                tutor.get("cpf_cnpj"),
                tutor.get("dataNascimento"),
                tutor.get("observacoes")
            ))

    quantidade_pets = cursor.execute(
        "SELECT COUNT(*) FROM pets"
    ).fetchone()[0]

    if quantidade_pets == 0:
        for pet in dados.get("pets", []):
            cursor.execute("""
                INSERT OR IGNORE INTO pets
                (id, nome, especie, tutorId)
                VALUES (?, ?, ?, ?)
            """, (
                pet.get("id"),
                pet.get("nome"),
                pet.get("especie"),
                pet.get("tutorId")
            ))

    conexao.commit()
    conexao.close()


criar_tabelas()
carregar_dados()


@app.get("/")
def inicio():
    return {
        "mensagem": "API Hotel Pets funcionando!",
        "documentacao": "/docs"
    }


@app.get("/listartutores")
def listartutores():
    conexao = conectar()
    tutores = conexao.execute(
        "SELECT * FROM tutores"
    ).fetchall()
    conexao.close()

    resultado = []
    for tutor in tutores:
        item = dict(tutor)
        item["endereco"] = json.loads(item["endereco"] or "{}")
        resultado.append(item)

    return resultado


@app.get("/listarpets")
def listarpets():
    conexao = conectar()
    pets = conexao.execute(
        "SELECT * FROM pets"
    ).fetchall()
    conexao.close()

    return [dict(pet) for pet in pets]


@app.get("/consultartutor/{id}")
def consultartutor(id: str):
    conexao = conectar()
    tutor = conexao.execute(
        "SELECT * FROM tutores WHERE id = ?",
        (id,)
    ).fetchone()
    conexao.close()

    if tutor is None:
        raise HTTPException(
            status_code=404,
            detail="Tutor não encontrado"
        )

    resultado = dict(tutor)
    resultado["endereco"] = json.loads(
        resultado["endereco"] or "{}"
    )
    return resultado


@app.get("/consultarpet/{id}")
def consultarpet(id: str):
    conexao = conectar()
    pet = conexao.execute(
        "SELECT * FROM pets WHERE id = ?",
        (id,)
    ).fetchone()
    conexao.close()

    if pet is None:
        raise HTTPException(
            status_code=404,
            detail="Pet não encontrado"
        )

    return dict(pet)
