from decimal import Decimal
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .database import get_db
from .models import Customer, Recipient, Transfer
from .money import calculate_fee

app = FastAPI(title="Wiremit Transfers API", version="1.0.0")


@app.exception_handler(RequestValidationError)
async def validation_error_as_bad_request(request: Request, exc: RequestValidationError):
    details = "; ".join(f"{'/'.join(map(str, e['loc'][1:]))}: {e['msg']}" for e in exc.errors())
    return JSONResponse(status_code=400, content={"detail": details or "Invalid request"})


class TransferCreate(BaseModel):
    customerId: int = Field(gt=0)
    recipientId: int = Field(gt=0)
    amount: Decimal = Field(ge=Decimal("10"), le=Decimal("1000"), max_digits=10, decimal_places=2)


class TransferOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    customer_id: int
    recipient_id: int
    amount: Decimal
    fee: Decimal
    total: Decimal
    status: str
    created_at: datetime


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok"}
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Database is unavailable") from exc


@app.post("/transfers", status_code=201, response_model=TransferOut)
def create_transfer(body: TransferCreate, db: Session = Depends(get_db)):
    customer = db.get(Customer, body.customerId)
    if customer is None:
        raise HTTPException(status_code=400, detail="Customer does not exist")
    recipient = db.get(Recipient, body.recipientId)
    if recipient is None or recipient.customer_id != body.customerId:
        raise HTTPException(status_code=400, detail="Recipient does not belong to this customer")
    fee = calculate_fee(body.amount)
    transfer = Transfer(
        customer_id=body.customerId,
        recipient_id=body.recipientId,
        amount=body.amount,
        fee=fee,
        total=body.amount + fee,
        status="PENDING",
    )
    db.add(transfer)
    db.commit()
    db.refresh(transfer)
    return transfer


@app.get("/transfers/{transfer_id}", response_model=TransferOut)
def get_transfer(transfer_id: int, db: Session = Depends(get_db)):
    transfer = db.get(Transfer, transfer_id)
    if transfer is None:
        raise HTTPException(status_code=404, detail="Transfer not found")
    return transfer


@app.patch("/transfers/{transfer_id}/cancel", response_model=TransferOut)
def cancel_transfer(transfer_id: int, db: Session = Depends(get_db)):
    transfer = db.get(Transfer, transfer_id)
    if transfer is None:
        raise HTTPException(status_code=404, detail="Transfer not found")
    if transfer.status != "PENDING":
        raise HTTPException(status_code=409, detail="Only PENDING transfers can be cancelled")
    transfer.status = "CANCELLED"
    db.commit()
    db.refresh(transfer)
    return transfer


@app.get("/customers/{customer_id}/transfers", response_model=list[TransferOut])
def list_customer_transfers(customer_id: int, status: str | None = None, db: Session = Depends(get_db)):
    if db.get(Customer, customer_id) is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    query = select(Transfer).where(Transfer.customer_id == customer_id).order_by(Transfer.created_at.desc(), Transfer.id.desc())
    if status is not None:
        allowed = {"PENDING", "PAID", "FAILED", "CANCELLED"}
        normalized = status.upper()
        if normalized not in allowed:
            raise HTTPException(status_code=400, detail="status must be PENDING, PAID, FAILED, or CANCELLED")
        query = query.where(Transfer.status == normalized)
    return list(db.scalars(query))
