# Mídias Digitais — MVP

## Como rodar localmente

### 1) Requisitos
- Python 3.10+
- pip

### 2) Crie o ambiente e instale dependências
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install fastapi uvicorn pydantic
```

### 3) Crie o banco SQLite e tabelas
```bash
python - <<'PY'
import sqlite3, pathlib
schema = pathlib.Path("db/schema.sql").read_text()
conn = sqlite3.connect("app.db")
conn.executescript(schema)
conn.commit()
print("Banco e tabelas criados: app.db")
PY
```

### 4) Inicie a API
```bash
uvicorn api.main:app --reload --port 8000
```

Acesse a documentação interativa: `http://127.0.0.1:8000/docs`

### 5) Exemplos rápidos (via curl)
- Criar pessoa:
```bash
curl -X POST http://127.0.0.1:8000/people -H "Content-Type: application/json" -d '{"name":"Fulano","email":"fulano@empresa.com"}'
```
- Criar mídia:
```bash
curl -X POST http://127.0.0.1:8000/media -H "Content-Type: application/json" -d '{
  "title":"Live de Lançamento",
  "description":"Apresentação do novo sistema",
  "platform":"youtube",
  "url":"https://www.youtube.com/watch?v=XXXX",
  "published_at":"2025-01-15",
  "line_id":1,
  "system_id":1,
  "people":[{"person_id":1,"role":"responsavel"}]
}'
```

- Relatório por pessoa (JSON):
```bash
curl "http://127.0.0.1:8000/reports/by-person?person_id=1"
```

- Relatório por pessoa (CSV download):
```bash
curl -OJ "http://127.0.0.1:8000/reports/by-person?person_id=1&csv_export=true"
```

## Estrutura do Projeto
```
media-mvp/
├─ api/
│  └─ main.py
├─ db/
│  └─ schema.sql
├─ docs/
│  └─ mvp_requisitos.md
└─ README.md
```

---

### Próximos passos (opcionais)
- Autenticação simples por token de ambiente
- Importar CSV da planilha legada
- Geração de PDF do relatório
- Integração com APIs Vimeo/YouTube
