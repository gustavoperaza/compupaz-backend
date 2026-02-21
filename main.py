from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from services.sales_analytics_service import SalesAnalyticsService

app = FastAPI()

# ✅ CORS (perfecto para demo / frontend local)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # luego puedes restringir dominio
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ───────────────── KPI GENERAL ─────────────────

@app.get("/resumen_general")
def resumen_general(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    return SalesAnalyticsService.resumen_general(
        start_date=start_date,
        end_date=end_date
    )

# ───────────────── VENTAS POR DÍA ─────────────────

@app.get("/ventas_por_dia")
def ventas_por_dia(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    df = SalesAnalyticsService.ventas_por_dia(
        start_date=start_date,
        end_date=end_date
    )

    return df.to_dict(orient="records")

# ───────────────── MARGEN POR DÍA ─────────────────

@app.get("/margen_por_dia")
def margen_por_dia(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    df = SalesAnalyticsService.margen_por_dia(
        start_date=start_date,
        end_date=end_date
    )

    return df.to_dict(orient="records")

# ───────────────── TOP PRODUCTOS ─────────────────

@app.get("/top_productos")
def top_productos(
    limit: int = 5,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    df = SalesAnalyticsService.top_productos(
        limit=limit,
        start_date=start_date,
        end_date=end_date
    )

    return df.to_dict(orient="records")

# ───────────────── TOP CLIENTES ─────────────────

@app.get("/top_clientes")
def top_clientes(
    limit: int = 5,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    df = SalesAnalyticsService.top_clientes(
        limit=limit,
        start_date=start_date,
        end_date=end_date
    )

    return df.to_dict(orient="records")
