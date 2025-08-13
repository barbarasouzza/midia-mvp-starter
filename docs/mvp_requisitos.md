# Controle e Relatórios de Mídias Digitais — MVP

## 1) Objetivo
Centralizar informações de vídeos no **Vimeo** e lives no **YouTube**, permitir **cadastro/edição** das mídias
e **gerar relatórios por pessoa** (quem participou / foi responsável).

## 2) Escopo do MVP
- Cadastro manual de mídias (formulário web ou API) com campos:
  - **Pessoa(s) envolvidas** (uma ou mais), papel (responsável, participante)
  - **Linha do sistema** (ex.: Produto, Educação, etc.)
  - **Sistema associado** (ex.: CRM, ERP, Plataforma X)
  - **Título** e **descrição** (opcional)
  - **Link direto** do vídeo/live
  - **Plataforma**: `vimeo` ou `youtube`
  - **Data da publicação**
- CRUD básico de **Pessoas**, **Linhas**, **Sistemas**.
- Relatório por **Pessoa**:
  - Listar todas as mídias em que a pessoa participou ou foi responsável
  - Filtros: por período, por plataforma, por linha/sistema
  - Exportação CSV (e PDF — opcional para próxima iteração)
- Importação **CSV** (opcional) para migrar da planilha atual.
- **Autenticação simples** (opcional para MVP): e.g. um usuário admin.

## 3) Fora de Escopo (versões futuras)
- Sincronização automática com APIs do Vimeo/YouTube
- Análises avançadas (gráficos, dashboards complexos)
- Gestão de permissões por time/unidade
- Webhooks e automações

## 4) Modelo de Dados (Proposto)
Entidades principais:
- **Person** (Pessoa): `id`, `name`, `email` (único), `created_at`
- **Line** (Linha do Sistema): `id`, `name`
- **System** (Sistema): `id`, `name`
- **Media** (Mídia): `id`, `title`, `description`, `platform` (`vimeo|youtube`), `url`, `published_at`, `line_id`, `system_id`, `created_at`, `updated_at`
- **MediaPerson** (junção N:N): `media_id`, `person_id`, `role` (`responsavel|participante`)

### Diagrama (ASCII)
```
Person (id, name, email)             Line (id, name)
           \                             |
            \                         Media (id, title, description, platform, url, published_at, line_id, system_id, ...)
             \                         /  |
              MediaPerson (media_id, person_id, role)   |
             /                                          System (id, name)
            /
        (N:N)
```

**Índices sugeridos**
- `person.email` único
- `media.platform`
- `media.published_at`
- `mediaperson.role`, (`mediaperson.person_id`, `mediaperson.media_id`) composto

## 5) API/Rotas (MVP)
- **Pessoas**
  - `POST /people` — cria pessoa
  - `GET /people` — lista (com paginação)
  - `GET /people/{id}` — detalhar
  - `PUT /people/{id}` — atualizar
  - `DELETE /people/{id}` — remover (soft delete opcional)
- **Linhas**
  - `POST /lines`, `GET /lines`, `PUT /lines/{id}`, `DELETE /lines/{id}`
- **Sistemas**
  - `POST /systems`, `GET /systems`, `PUT /systems/{id}`, `DELETE /systems/{id}`
- **Mídias**
  - `POST /media` — cria mídia (incluindo pessoas + papéis)
  - `GET /media` — listar com filtros (plataforma, período, linha, sistema, pessoa)
  - `GET /media/{id}` — detalhar
  - `PUT /media/{id}` — atualizar
  - `DELETE /media/{id}` — remover
- **Relatórios**
  - `GET /reports/by-person?person_id=...&from=YYYY-MM-DD&to=YYYY-MM-DD&platform=...&line_id=...&system_id=...`
  - `GET /reports/by-person.csv? ...` — exportar CSV

## 6) Regras e Validações
- `url` deve ser válida e obrigatória
- `platform` ∈ {`vimeo`, `youtube`}
- `published_at` obrigatório
- Pelo menos **uma pessoa** associada por mídia (idealmente com **1 responsável**)

## 7) Arquitetura (Sugerida)
- **Backend**: FastAPI (Python), SQLAlchemy, SQLite (local) ou Postgres (prod)
- **Banco**: SQLite para MVP (arquivo `app.db`)
- **Serialização/Validação**: Pydantic
- **Exportação CSV**: nativa (módulo `csv`)
- **Autenticação**: simples (token fixo em env) — opcional
- **Front** (opcional): React/Vite *ou* páginas Jinja2 para CRUD básico

## 8) Passo a Passo (Plano de Entrega)
1. **Inicialização** do repositório + virtualenv + dependências
2. **Modelo de dados** + migração inicial (criar tabelas)
3. **CRUD Pessoas/Linhas/Sistemas**
4. **CRUD Mídias** (incluindo MediaPerson)
5. **Listagem/Busca** com filtros
6. **Relatório por Pessoa** + CSV
7. **Importação CSV** da planilha (opcional)
8. **Documentação** (README com instruções de execução) e exemplos de uso
9. **Teste manual** e correções

## 9) Critérios de Aceite (MVP)
- Consigo **cadastrar** pessoas, linhas, sistemas e mídias
- Consigo **listar/filtrar** mídias
- Consigo **gerar relatório por pessoa** (na tela e CSV)
- Código organizado, tratativa básica de erros e documentação clara

---

**Versão:** 1.0 (MVP)
