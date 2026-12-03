import json
import sqlite3
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="API Hotel Pets",
    description="API para cadastro e consulta de tutores e pets"
)

CAMINHO_BANCO = Path(__file__).with_name("hotel_pets.db")
CAMINHO_JSON = Path(__file__).with_name("db.json")


# MODELOS DOS DADOS RECEBIDOS PELA API
class TutorEntrada(BaseModel):
    nome: str
    telefone: str | None = None
    endereco: dict = Field(default_factory=dict)
    email: str | None = None
    cpf_cnpj: str | None = None
    dataNascimento: str | None = None
    observacoes: str | None = None


class TutorAtualizacao(BaseModel):
    nome: str | None = None
    telefone: str | None = None
    endereco: dict | None = None
    email: str | None = None
    cpf_cnpj: str | None = None
    dataNascimento: str | None = None
    observacoes: str | None = None


class PetEntrada(BaseModel):
    nome: str
    especie: str
    tutorId: str


class PetAtualizacao(BaseModel):
    nome: str | None = None
    especie: str | None = None
    tutorId: str | None = None


# CONEXÃO COM O BANCO DE DADOS

def conectar():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


# CRIAÇÃO DAS TABELAS

def criar_tabelas():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tutores (
            id TEXT PRIMARY KEY,
            nome TEXT NOT NULL,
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
            nome TEXT NOT NULL,
            especie TEXT NOT NULL,
            tutorId TEXT NOT NULL,
            FOREIGN KEY (tutorId) REFERENCES tutores(id)
        )
    """)

    conexao.commit()
    conexao.close()


# GERA UM NOVO ID

def gerar_id(tabela):
    conexao = conectar()
    ids = conexao.execute(
        f"SELECT id FROM {tabela}"
    ).fetchall()
    conexao.close()

    numeros = []
    for item in ids:
        try:
            numeros.append(int(item["id"]))
        except (ValueError, TypeError):
            pass

    if len(numeros) == len(ids):
        return str(max(numeros, default=0) + 1)

    return str(uuid4())


# IMPORTA OS DADOS DO DB.JSON NA PRIMEIRA EXECUÇÃO

def carregar_dados():
    if not CAMINHO_JSON.exists():
        return

    with CAMINHO_JSON.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    conexao = conectar()
    cursor = conexao.cursor()

    quantidade = cursor.execute(
        "SELECT COUNT(*) FROM tutores"
    ).fetchone()[0]

    if quantidade == 0:
        for tutor in dados.get("tutores", []):
            cursor.execute("""
                INSERT OR IGNORE INTO tutores
                (id, nome, telefone, endereco, email, cpf_cnpj,
                 dataNascimento, observacoes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(tutor.get("id")),
                tutor.get("nome"),
                tutor.get("telefone"),
                json.dumps(tutor.get("endereco", {}), ensure_ascii=False),
                tutor.get("email"),
                tutor.get("cpf_cnpj"),
                tutor.get("dataNascimento"),
                tutor.get("observacoes")
            ))

    quantidade = cursor.execute(
        "SELECT COUNT(*) FROM pets"
    ).fetchone()[0]

    if quantidade == 0:
        for pet in dados.get("pets", []):
            cursor.execute("""
                INSERT OR IGNORE INTO pets (id, nome, especie, tutorId)
                VALUES (?, ?, ?, ?)
            """, (
                str(pet.get("id")),
                pet.get("nome"),
                pet.get("especie"),
                str(pet.get("tutorId"))
            ))

    conexao.commit()
    conexao.close()


criar_tabelas()
carregar_dados()


# ROTA INICIAL
@app.get("/")
def inicio():
    return {"mensagem": "API Hotel Pets funcionando!", "documentacao": "/docs"}


# 1. LISTAR TODOS OS TUTORES
@app.get("/listartutores")
def listartutores():
    conexao = conectar()
    tutores = conexao.execute("SELECT * FROM tutores").fetchall()
    conexao.close()

    resultado = []
    for tutor in tutores:
        item = dict(tutor)
        item["endereco"] = json.loads(item["endereco"] or "{}")
        resultado.append(item)

    return resultado


# 2. LISTAR TODOS OS PETS
@app.get("/listarpets")
def listarpets():
    conexao = conectar()
    pets = conexao.execute("SELECT * FROM pets").fetchall()
    conexao.close()
    return [dict(pet) for pet in pets]


# 3. CONSULTAR UM TUTOR PELO ID
@app.get("/consultartutor/{id}")
def consultartutor(id: str):
    conexao = conectar()
    tutor = conexao.execute(
        "SELECT * FROM tutores WHERE id = ?", (id,)
    ).fetchone()
    conexao.close()

    if tutor is None:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    resultado = dict(tutor)
    resultado["endereco"] = json.loads(resultado["endereco"] or "{}")
    return resultado


# 4. CONSULTAR UM PET PELO ID
@app.get("/consultarpet/{id}")
def consultarpet(id: str):
    conexao = conectar()
    pet = conexao.execute(
        "SELECT * FROM pets WHERE id = ?", (id,)
    ).fetchone()
    conexao.close()

    if pet is None:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    return dict(pet)


# 5. CADASTRAR UM TUTOR
@app.post("/criartutor", status_code=201)
def criartutor(tutor: TutorEntrada):
    novo_id = gerar_id("tutores")
    conexao = conectar()

    conexao.execute("""
        INSERT INTO tutores
        (id, nome, telefone, endereco, email, cpf_cnpj,
         dataNascimento, observacoes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        novo_id,
        tutor.nome,
        tutor.telefone,
        json.dumps(tutor.endereco, ensure_ascii=False),
        tutor.email,
        tutor.cpf_cnpj,
        tutor.dataNascimento,
        tutor.observacoes
    ))

    conexao.commit()
    conexao.close()
    return {"mensagem": "Tutor cadastrado com sucesso", "id": novo_id}


# 6. CADASTRAR UM PET
@app.post("/criarpet", status_code=201)
def criarpet(pet: PetEntrada):
    conexao = conectar()

    tutor = conexao.execute(
        "SELECT id FROM tutores WHERE id = ?", (pet.tutorId,)
    ).fetchone()

    if tutor is None:
        conexao.close()
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    novo_id = gerar_id("pets")
    conexao.execute("""
        INSERT INTO pets (id, nome, especie, tutorId)
        VALUES (?, ?, ?, ?)
    """, (novo_id, pet.nome, pet.especie, pet.tutorId))

    conexao.commit()
    conexao.close()
    return {"mensagem": "Pet cadastrado com sucesso", "id": novo_id}


# 7. ATUALIZAR UM TUTOR PELO ID
@app.put("/atualizatutor/{id}")
def atualizatutor(id: str, tutor: TutorAtualizacao):
    dados = tutor.model_dump(exclude_unset=True)

    if not dados:
        raise HTTPException(status_code=400, detail="Nenhum dado informado")

    if "endereco" in dados and dados["endereco"] is not None:
        dados["endereco"] = json.dumps(dados["endereco"], ensure_ascii=False)

    conexao = conectar()
    existe = conexao.execute(
        "SELECT id FROM tutores WHERE id = ?", (id,)
    ).fetchone()

    if existe is None:
        conexao.close()
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    campos_permitidos = {
        "nome", "telefone", "endereco", "email", "cpf_cnpj",
        "dataNascimento", "observacoes"
    }
    campos = [campo for campo in dados if campo in campos_permitidos]
    valores = [dados[campo] for campo in campos]
    comando = ", ".join([f"{campo} = ?" for campo in campos])

    conexao.execute(
        f"UPDATE tutores SET {comando} WHERE id = ?", valores + [id]
    )
    conexao.commit()
    conexao.close()
    return {"mensagem": "Tutor atualizado com sucesso"}


# 8. ATUALIZAR UM PET PELO ID
@app.put("/atualizapet/{id}")
def atualizapet(id: str, pet: PetAtualizacao):
    dados = pet.model_dump(exclude_unset=True)

    if not dados:
        raise HTTPException(status_code=400, detail="Nenhum dado informado")

    conexao = conectar()
    existe = conexao.execute(
        "SELECT id FROM pets WHERE id = ?", (id,)
    ).fetchone()

    if existe is None:
        conexao.close()
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    if dados.get("tutorId") is not None:
        tutor = conexao.execute(
            "SELECT id FROM tutores WHERE id = ?", (dados["tutorId"],)
        ).fetchone()
        if tutor is None:
            conexao.close()
            raise HTTPException(status_code=404, detail="Tutor não encontrado")

    campos_permitidos = {"nome", "especie", "tutorId"}
    campos = [campo for campo in dados if campo in campos_permitidos]
    valores = [dados[campo] for campo in campos]
    comando = ", ".join([f"{campo} = ?" for campo in campos])

    conexao.execute(
        f"UPDATE pets SET {comando} WHERE id = ?", valores + [id]
    )
    conexao.commit()
    conexao.close()
    return {"mensagem": "Pet atualizado com sucesso"}


# 9. EXCLUIR UM TUTOR PELO ID
@app.delete("/excluitutor/{id}")
def excluitutor(id: str):
    conexao = conectar()

    tutor = conexao.execute(
        "SELECT id FROM tutores WHERE id = ?", (id,)
    ).fetchone()

    if tutor is None:
        conexao.close()
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    pets = conexao.execute(
        "SELECT COUNT(*) FROM pets WHERE tutorId = ?", (id,)
    ).fetchone()[0]

    if pets > 0:
        conexao.close()
        raise HTTPException(
            status_code=400,
            detail="Não é possível excluir: este tutor ainda possui pets cadastrados"
        )

    conexao.execute("DELETE FROM tutores WHERE id = ?", (id,))
    conexao.commit()
    conexao.close()
    return {"mensagem": "Tutor excluído com sucesso"}


# 10. EXCLUIR UM PET PELO ID
@app.delete("/excluipet/{id}")
def excluipet(id: str):
    conexao = conectar()

    pet = conexao.execute(
        "SELECT id FROM pets WHERE id = ?", (id,)
    ).fetchone()

    if pet is None:
        conexao.close()
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    conexao.execute("DELETE FROM pets WHERE id = ?", (id,))
    conexao.commit()
    conexao.close()
    return {"mensagem": "Pet excluído com sucesso"}
