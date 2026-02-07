from fastapi import FastAPI, HTTPException, Depends, status, Response
from typing import List
import asyncpg
from app.models import ServerCreate, ServerResponse, ServerUpdate
from app.database import db, get_db_conn
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await db.connect()
    yield
    # Shutdown
    await db.disconnect()

app = FastAPI(title="Inventory API", lifespan=lifespan)

# --- Routes ---

@app.post("/servers", response_model=ServerResponse, status_code=status.HTTP_201_CREATED)
async def create_server(server: ServerCreate, conn: asyncpg.Connection = Depends(get_db_conn)):
    try:
        query = """
                INSERT INTO servers (hostname, ip_address, state)
                VALUES ($1, $2, $3)
                    RETURNING id, hostname, ip_address, state; \
                """
        # Convert IP to string for storage; asyncpg handles the rest
        row = await conn.fetchrow(query, server.hostname, str(server.ip_address), server.state.value)
        return dict(row)
    except asyncpg.UniqueViolationError:
        raise HTTPException(status_code=409, detail="Hostname already exists")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/servers", response_model=List[ServerResponse])
async def list_servers(conn: asyncpg.Connection = Depends(get_db_conn)):
    query = "SELECT id, hostname, ip_address, state FROM servers;"
    rows = await conn.fetch(query)
    return [dict(row) for row in rows]

@app.get("/servers/{server_id}", response_model=ServerResponse)
async def get_server(server_id: int, conn: asyncpg.Connection = Depends(get_db_conn)):
    query = "SELECT id, hostname, ip_address, state FROM servers WHERE id = $1;"
    row = await conn.fetchrow(query, server_id)

    if not row:
        raise HTTPException(status_code=404, detail="Server not found")
    return dict(row)

@app.put("/servers/{server_id}", response_model=ServerResponse)
async def update_server(server_id: int, server: ServerUpdate, conn: asyncpg.Connection = Depends(get_db_conn)):
    update_fields = []
    values = []
    idx = 1

    if server.hostname:
        update_fields.append(f"hostname = ${idx}")
        values.append(server.hostname)
        idx += 1
    if server.ip_address:
        update_fields.append(f"ip_address = ${idx}")
        values.append(str(server.ip_address))
        idx += 1
    if server.state:
        update_fields.append(f"state = ${idx}")
        values.append(server.state.value)
        idx += 1

    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields provided for update")

    values.append(server_id)
    query = f"""
        UPDATE servers 
        SET {', '.join(update_fields)} 
        WHERE id = ${idx} 
        RETURNING id, hostname, ip_address, state;
    """

    try:
        row = await conn.fetchrow(query, *values)
        if not row:
            raise HTTPException(status_code=404, detail="Server not found")
        return dict(row)
    except asyncpg.UniqueViolationError:
        raise HTTPException(status_code=409, detail="Hostname already exists")

@app.delete("/servers/{server_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_server(server_id: int, conn: asyncpg.Connection = Depends(get_db_conn)):
    query = "DELETE FROM servers WHERE id = $1 RETURNING id;"
    row = await conn.fetchrow(query, server_id)

    if not row:
        raise HTTPException(status_code=404, detail="Server not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
