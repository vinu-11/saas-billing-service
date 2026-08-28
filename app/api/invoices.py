from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.invoice import (
    InvoiceGenerateRequest,
    InvoiceResponse,
)
from app.services.invoice import invoice_service


router = APIRouter(
    prefix="/invoices",
    tags=["Invoices"],
)


# -----------------------------------------
# GENERATE INVOICE
# -----------------------------------------

@router.post(
    "/generate",
    response_model=InvoiceResponse,
)
def generate_invoice(
    data: InvoiceGenerateRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    invoice, created = invoice_service.generate_invoice(
        db,
        data,
    )

    if created:
        response.status_code = status.HTTP_201_CREATED
    else:
        response.status_code = status.HTTP_200_OK

    return invoice


# -----------------------------------------
# GET ONE
# -----------------------------------------

@router.get(
    "/{invoice_id}",
    response_model=InvoiceResponse,
)
def get_invoice(
    invoice_id: UUID,
    db: Session = Depends(get_db),
):
    return invoice_service.get_invoice(
        db,
        invoice_id,
    )


# -----------------------------------------
# LIST
# -----------------------------------------

@router.get(
    "",
    response_model=list[InvoiceResponse],
)
def list_invoices(
    customer_id: UUID | None = Query(
        default=None,
    ),
    page: int = Query(
        default=1,
        ge=1,
    ),
    page_size: int = Query(
        default=20,
        ge=1,
        le=100,
    ),
    db: Session = Depends(get_db),
):
    return invoice_service.list_invoices(
        db,
        customer_id,
        page,
        page_size,
    )