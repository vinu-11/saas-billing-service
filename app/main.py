from fastapi import FastAPI
from sqlalchemy import text

from app.api.customers import router as customers_router
from app.api.plans import router as plans_router
from app.api.subscriptions import router as subscriptions_router
from app.api.usage import router as usage_router
from app.api.invoices import router as invoices_router
from app.core.database import engine


app = FastAPI(
    title="SaaS Billing Service",
    description="Subscription and Usage Billing Backend",
    version="1.0.0",
)

app.include_router(customers_router)
app.include_router(plans_router)
app.include_router(subscriptions_router)
app.include_router(usage_router)
app.include_router(invoices_router)


@app.get("/health")
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "success": True,
            "data": {
                "status": "healthy",
                "database": "connected",
            },
        }

    except Exception:
        return {
            "success": False,
            "error": {
                "code": "DATABASE_UNAVAILABLE",
                "message": "Database connection failed",
            },
        }