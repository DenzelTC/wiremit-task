import os
from decimal import Decimal, ROUND_HALF_UP
from typing import Literal

import psycopg
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://wiremit:wiremit_pass@localhost:5432/wiremit")
app = FastAPI(title="Wiremit Transfers API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


def db():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)

#calculate fee, fixing decimal places to for the amount
def calculate_fee(amount: Decimal | float | int | str) -> Decimal:
    fee = (Decimal(str(amount)) * Decimal("0.03")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return max(Decimal("2.00"), fee)


class TransferIn(BaseModel):
    customerId: int = Field(..., gt=0)
    recipientId: int = Field(..., gt=0)
    amount: Decimal = Field(..., ge=10, le=1000)


@app.exception_handler(RequestValidationError)
async def bad_request(_: Request, exc: RequestValidationError):
    err = exc.errors()[0]
    return JSONResponse(status_code=400, content={"detail": f"{err['loc'][-1]}: {err['msg']}"})


@app.get("/health")
def health():
    try:
        with db() as conn:
            conn.execute("SELECT 1;")
        return {"status": "ok"}
    except Exception as e:
        return JSONResponse(status_code=503, content={"status": "error", "detail": str(e)})


@app.post("/transfers", status_code=201)
def create_transfer(body: TransferIn):
    fee = calculate_fee(body.amount)
    with db() as conn:
        if not conn.execute("SELECT 1 FROM customers WHERE id=%s", (body.customerId,)).fetchone():
            raise HTTPException(400, "Customer not found")
        if not conn.execute(
            "SELECT 1 FROM recipients WHERE id=%s AND customer_id=%s", (body.recipientId, body.customerId)
        ).fetchone():
            raise HTTPException(400,"Recipient does not belong to customer")
        return conn.execute(
            """INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status)
               VALUES (%s, %s, %s, %s, %s, 'PENDING') RETURNING *""",
            (body.customerId, body.recipientId, body.amount, fee, body.amount + fee),
        ).fetchone()


@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int):
    with db() as conn:
        row = conn.execute("SELECT * FROM transfers WHERE id=%s", (transfer_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Transfer not found")
    return row


@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int):
    with db() as conn:
        row = conn.execute("SELECT status FROM transfers WHERE id=%s", (transfer_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Transfer not found")
        if row["status"] != "PENDING":
            raise HTTPException(409, "Only PENDING transfers can be cancelled")
        return conn.execute(
            "UPDATE transfers SET status='CANCELLED' WHERE id=%s RETURNING *", (transfer_id,)
        ).fetchone()


@app.get("/customers/{customer_id}/transfers")
def customer_transfers(
    customer_id: int, status: Literal["PENDING", "PAID", "FAILED", "CANCELLED"] | None = None
):
    with db() as conn:
        if not conn.execute("SELECT 1 FROM customers WHERE id=%s", (customer_id,)).fetchone():
            raise HTTPException(404, "Customer not found")
        sql = "SELECT * FROM transfers WHERE customer_id=%s"
        params: list = [customer_id]
        if status:
            sql += " AND status=%s"
            params.append(status)
        return conn.execute(sql + " ORDER BY created_at DESC", params).fetchall()