from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, List, Literal
import sqlite3, csv, io, datetime

DB_PATH = "app.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

app = FastAPI(title="Mídias Digitais - MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----- Models (Pydantic) -----
class PersonIn(BaseModel):
    name: str
    email: Optional[str] = None

class PersonOut(PersonIn):
    id: int

class LineIn(BaseModel):
    name: str

class LineOut(LineIn):
    id: int

class SystemIn(BaseModel):
    name: str

class SystemOut(SystemIn):
    id: int

Role = Literal["responsavel", "participante"]
Platform = Literal["vimeo", "youtube"]

class MediaPersonLink(BaseModel):
    person_id: int
    role: Role

class MediaIn(BaseModel):
    title: str
    description: Optional[str] = None
    platform: Platform
    url: HttpUrl
    published_at: datetime.date
    line_id: Optional[int] = None
    system_id: Optional[int] = None
    people: List[MediaPersonLink] = Field(default_factory=list)

class MediaOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    platform: Platform
    url: str
    published_at: str
    line_id: Optional[int]
    system_id: Optional[int]
    people: List[MediaPersonLink] = []

# ----- Helpers -----
def execute(db, q, args=()):
    cur = db.execute(q, args)
    db.commit()
    return cur

def query_all(db, q, args=()):
    cur = db.execute(q, args)
    rows = [dict(r) for r in cur.fetchall()]
    return rows

def query_one(db, q, args=()):
    cur = db.execute(q, args)
    r = cur.fetchone()
    return dict(r) if r else None

# ----- CRUD People -----
@app.post("/people", response_model=PersonOut)
def create_person(p: PersonIn):
    db = get_db()
    cur = execute(db, "INSERT INTO person(name,email) VALUES(?,?)", (p.name, p.email))
    pid = cur.lastrowid
    row = query_one(db, "SELECT id,name,email FROM person WHERE id=?", (pid,))
    return row

@app.get("/people", response_model=List[PersonOut])
def list_people():
    db = get_db()
    rows = query_all(db, "SELECT id,name,email FROM person ORDER BY name")
    return rows

@app.get("/people/{pid}", response_model=PersonOut)
def get_person(pid: int):
    db = get_db()
    row = query_one(db, "SELECT id,name,email FROM person WHERE id=?", (pid,))
    if not row:
        raise HTTPException(404, "Pessoa não encontrada")
    return row

@app.put("/people/{pid}", response_model=PersonOut)
def update_person(pid: int, p: PersonIn):
    db = get_db()
    execute(db, "UPDATE person SET name=?, email=? WHERE id=?", (p.name, p.email, pid))
    return get_person(pid)

@app.delete("/people/{pid}")
def delete_person(pid: int):
    db = get_db()
    execute(db, "DELETE FROM person WHERE id=?", (pid,))
    return {"ok": True}

# ----- CRUD Lines -----
@app.post("/lines", response_model=LineOut)
def create_line(l: LineIn):
    db = get_db()
    cur = execute(db, "INSERT INTO line(name) VALUES(?)", (l.name,))
    lid = cur.lastrowid
    row = query_one(db, "SELECT id,name FROM line WHERE id=?", (lid,))
    return row

@app.get("/lines", response_model=List[LineOut])
def list_lines():
    db = get_db()
    rows = query_all(db, "SELECT id,name FROM line ORDER BY name")
    return rows

@app.put("/lines/{lid}", response_model=LineOut)
def update_line(lid: int, l: LineIn):
    db = get_db()
    execute(db, "UPDATE line SET name=? WHERE id=?", (l.name, lid))
    row = query_one(db, "SELECT id,name FROM line WHERE id=?", (lid,))
    if not row:
        raise HTTPException(404, "Linha não encontrada")
    return row

@app.delete("/lines/{lid}")
def delete_line(lid: int):
    db = get_db()
    execute(db, "DELETE FROM line WHERE id=?", (lid,))
    return {"ok": True}

# ----- CRUD Systems -----
@app.post("/systems", response_model=SystemOut)
def create_system(s: SystemIn):
    db = get_db()
    cur = execute(db, "INSERT INTO system(name) VALUES(?)", (s.name,))
    sid = cur.lastrowid
    row = query_one(db, "SELECT id,name FROM system WHERE id=?", (sid,))
    return row

@app.get("/systems", response_model=List[SystemOut])
def list_systems():
    db = get_db()
    rows = query_all(db, "SELECT id,name FROM system ORDER BY name")
    return rows

@app.put("/systems/{sid}", response_model=SystemOut)
def update_system(sid: int, s: SystemIn):
    db = get_db()
    execute(db, "UPDATE system SET name=? WHERE id=?", (s.name, sid))
    row = query_one(db, "SELECT id,name FROM system WHERE id=?", (sid,))
    if not row:
        raise HTTPException(404, "Sistema não encontrado")
    return row

@app.delete("/systems/{sid}")
def delete_system(sid: int):
    db = get_db()
    execute(db, "DELETE FROM system WHERE id=?", (sid,))
    return {"ok": True}

# ----- CRUD Media -----
@app.post("/media", response_model=MediaOut)
def create_media(m: MediaIn):
    db = get_db()
    cur = execute(db, """
        INSERT INTO media(title, description, platform, url, published_at, line_id, system_id, updated_at)
        VALUES(?,?,?,?,?,?,?, datetime('now'))
    """, (m.title, m.description, m.platform, str(m.url), m.published_at.isoformat(), m.line_id, m.system_id))
    mid = cur.lastrowid
    # links
    for link in m.people:
        execute(db, "INSERT INTO media_person(media_id, person_id, role) VALUES(?,?,?)",
                (mid, link.person_id, link.role))
    return get_media(mid)

def _media_people(db, mid: int):
    rows = query_all(db, "SELECT person_id, role FROM media_person WHERE media_id=?", (mid,))
    return rows

@app.get("/media/{mid}", response_model=MediaOut)
def get_media(mid: int):
    db = get_db()
    row = query_one(db, "SELECT * FROM media WHERE id=?", (mid,))
    if not row:
        raise HTTPException(404, "Mídia não encontrada")
    row['people'] = _media_people(db, mid)
    return row

@app.get("/media", response_model=List[MediaOut])
def list_media(
    platform: Optional[Platform] = None,
    person_id: Optional[int] = None,
    line_id: Optional[int] = None,
    system_id: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
):
    db = get_db()
    filters = []
    args = []
    if platform:
        filters.append("m.platform = ?")
        args.append(platform)
    if line_id:
        filters.append("m.line_id = ?")
        args.append(line_id)
    if system_id:
        filters.append("m.system_id = ?")
        args.append(system_id)
    if date_from:
        filters.append("m.published_at >= ?")
        args.append(date_from)
    if date_to:
        filters.append("m.published_at <= ?")
        args.append(date_to)

    base = "SELECT m.* FROM media m"
    if person_id:
        base += " JOIN media_person mp ON mp.media_id = m.id AND mp.person_id = ?"
        args = [person_id] + args

    if filters:
        base += " WHERE " + " AND ".join(filters)
    base += " ORDER BY m.published_at DESC"

    rows = query_all(db, base, tuple(args))
    for r in rows:
        r["people"] = _media_people(db, r["id"])
    return rows

@app.put("/media/{mid}", response_model=MediaOut)
def update_media(mid: int, m: MediaIn):
    db = get_db()
    execute(db, """
        UPDATE media SET title=?, description=?, platform=?, url=?, published_at=?, line_id=?, system_id=?, updated_at=datetime('now')
        WHERE id=?
    """, (m.title, m.description, m.platform, str(m.url), m.published_at.isoformat(), m.line_id, m.system_id, mid))
    # reset people links
    execute(db, "DELETE FROM media_person WHERE media_id=?", (mid,))
    for link in m.people:
        execute(db, "INSERT INTO media_person(media_id, person_id, role) VALUES(?,?,?)",
                (mid, link.person_id, link.role))
    return get_media(mid)

@app.delete("/media/{mid}")
def delete_media(mid: int):
    db = get_db()
    execute(db, "DELETE FROM media WHERE id=?", (mid,))
    return {"ok": True}

# ----- Reports -----
@app.get("/reports/by-person")
def report_by_person(
    person_id: int = Query(..., description="ID da pessoa"),
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    platform: Optional[Platform] = None,
    line_id: Optional[int] = None,
    system_id: Optional[int] = None,
    csv_export: bool = False
):
    # reuse list_media with person_id
    # return CSV when csv_export=true
    from fastapi.responses import StreamingResponse, JSONResponse
    items = list_media(platform=platform, person_id=person_id, line_id=line_id, system_id=system_id, date_from=date_from, date_to=date_to)
    if not csv_export:
        return items
    # CSV export
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["media_id", "title", "platform", "url", "published_at", "line_id", "system_id"])
    for it in items:
        w.writerow([it["id"], it["title"], it["platform"], it["url"], it["published_at"], it["line_id"], it["system_id"]])
    buf.seek(0)
    headers = {"Content-Disposition": "attachment; filename=relatorio_por_pessoa.csv"}
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv", headers=headers)
