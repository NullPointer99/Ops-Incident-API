import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException

from app.db import get_conn, init_db
from app.schemas import IncidentCreate, IncidentResponse, MTTRResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("ops-incident-api")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("Database initialized")
    yield


app = FastAPI(
    title="Ops Incident API",
    description="A minimal backend project for tracking operational incidents.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
def root():
    return {"message": "Ops Incident API is running"}


@app.post("/incidents", response_model=IncidentResponse, status_code=201)
def create_incident(payload: IncidentCreate):
    logger.info("Creating incident: %s", payload.title)
    now = utc_now_iso()

    with get_conn() as conn:
        cursor = conn.execute(
            """
            INSERT INTO incidents (title, description, severity, status, created_at)
            VALUES (?, ?, ?, 'open', ?)
            """,
            (payload.title, payload.description, payload.severity, now),
        )
        incident_id = cursor.lastrowid

        row = conn.execute(
            "SELECT * FROM incidents WHERE id = ?", (incident_id,)
        ).fetchone()

    return dict(row)


@app.get("/incidents", response_model=list[IncidentResponse])
def list_incidents():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM incidents ORDER BY created_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]


@app.get("/incidents/{incident_id}", response_model=IncidentResponse)
def get_incident(incident_id: int):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM incidents WHERE id = ?", (incident_id,)
        ).fetchone()

    if not row:
        logger.warning("Incident not found: %s", incident_id)
        raise HTTPException(status_code=404, detail="Incident not found")

    return dict(row)


@app.patch("/incidents/{incident_id}/resolve", response_model=IncidentResponse)
def resolve_incident(incident_id: int):
    resolved_at = utc_now_iso()

    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM incidents WHERE id = ?", (incident_id,)
        ).fetchone()

        if not row:
            logger.warning("Incident not found for resolve: %s", incident_id)
            raise HTTPException(status_code=404, detail="Incident not found")

        if row["status"] == "resolved":
            raise HTTPException(status_code=400, detail="Incident already resolved")

        conn.execute(
            """
            UPDATE incidents
            SET status = 'resolved', resolved_at = ?
            WHERE id = ?
            """,
            (resolved_at, incident_id),
        )

        updated = conn.execute(
            "SELECT * FROM incidents WHERE id = ?", (incident_id,)
        ).fetchone()

    logger.info("Resolved incident: %s", incident_id)
    return dict(updated)


@app.get("/metrics/mttr", response_model=MTTRResponse)
def get_mttr():
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT created_at, resolved_at
            FROM incidents
            WHERE status = 'resolved' AND resolved_at IS NOT NULL
            """
        ).fetchall()

    if not rows:
        return {
            "resolved_incident_count": 0,
            "mttr_seconds": 0.0,
            "mttr_hours": 0.0,
        }

    total_seconds = 0.0
    for row in rows:
        created = datetime.fromisoformat(row["created_at"])
        resolved = datetime.fromisoformat(row["resolved_at"])
        total_seconds += (resolved - created).total_seconds()

    mttr_seconds = total_seconds / len(rows)
    return {
        "resolved_incident_count": len(rows),
        "mttr_seconds": round(mttr_seconds, 2),
        "mttr_hours": round(mttr_seconds / 3600, 2),
    }
