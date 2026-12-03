# API Hotel Pets

Projeto acadêmico em Python com FastAPI e SQLite, baseado nos dados do projeto Hotel Pets disponibilizado pelo professor.

## Estrutura

- `main.py`: criação do banco, importação dos dados e quatro endpoints.
- `db.json`: dados originais de tutores e pets do projeto fornecido.
- `requirements.txt`: dependências Python.
- `hotel_pets.db`: será criado automaticamente na primeira execução.

## Requisitos

- Python 3.10 ou superior
- pip

## Como executar no Linux

Abra o terminal nesta pasta e execute:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Depois abra no navegador:

- API: http://127.0.0.1:8000/
- Documentação e testes: http://127.0.0.1:8000/docs

Mantenha o terminal aberto enquanto estiver usando a API. Para parar o servidor, pressione `Ctrl + C`.

## Endpoints solicitados

| Método | Rota | Função |
|---|---|---|
| GET | `/listartutores` | Lista todos os tutores |
| GET | `/listarpets` | Lista todos os pets |
| GET | `/consultartutor/{id}` | Consulta um tutor pelo ID |
| GET | `/consultarpet/{id}` | Consulta um pet pelo ID |

Os IDs são textos, conforme os dados originais do `db.json`.

## Observação

O arquivo `db.json` precisa ficar na mesma pasta do `main.py`. Na primeira execução, os dados são importados para o banco SQLite `hotel_pets.db`. Se quiser importar os dados originais novamente do zero, pare o servidor e apague `hotel_pets.db` antes de iniciar a API.
