import pandas as pd
from fastapi import HTTPException
from services.sales_service import obtener_df_ventas


class SalesAnalyticsService:

    # =========================
    # UTILIDAD INTERNA: filtrar por fechas
    # =========================
    @staticmethod
    def _filtrar_fechas(df: pd.DataFrame, start_date=None, end_date=None) -> pd.DataFrame:
        if start_date and end_date:
            start_ts = pd.Timestamp(start_date)
            end_ts = pd.Timestamp(end_date)
            df = df[
                (df["Fecha_Venta"] >= start_ts) &
                (df["Fecha_Venta"] <= end_ts)
            ]
        return df

    # =========================
    # KPI PRINCIPAL DEL DASHBOARD
    # =========================
    @staticmethod
    def resumen_general(start_date=None, end_date=None) -> dict:
        try:
            df = obtener_df_ventas()

            if df.empty:
                raise ValueError("No hay datos disponibles")

            df = SalesAnalyticsService._filtrar_fechas(df, start_date, end_date)

            if df.empty:
                raise ValueError("No hay datos en ese rango de fechas")

            total_ordenes = len(df)
            total_ventas = df["Venta_MXN"].sum()
            total_margen = df["Margen_ERP"].sum()
            ticket_promedio = total_ventas / total_ordenes if total_ordenes else 0
            rentabilidad = total_margen / total_ventas if total_ventas else 0

            return {
                "total_ordenes": int(total_ordenes),
                "total_ventas": float(total_ventas),
                "total_margen": float(total_margen),
                "ticket_promedio": float(ticket_promedio),
                "rentabilidad": float(rentabilidad),
            }

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error en resumen_general: {str(e)}"
            )

    # =========================
    # VENTAS POR DÍA
    # =========================
    @staticmethod
    def ventas_por_dia(start_date=None, end_date=None) -> pd.DataFrame:
        try:
            df = obtener_df_ventas()

            if df.empty:
                raise HTTPException(status_code=404, detail="No hay datos")

            df = SalesAnalyticsService._filtrar_fechas(df, start_date, end_date)

            resultado = (
                df.groupby(df["Fecha_Venta"].dt.date)["Venta_MXN"]
                .sum()
                .reset_index(name="total_ventas")
            )

            if resultado.empty:
                raise HTTPException(
                    status_code=404,
                    detail="No hay registros en ese rango"
                )

            return resultado

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error en ventas_por_dia: {str(e)}"
            )

    # =========================
    # MARGEN POR DÍA
    # =========================
    @staticmethod
    def margen_por_dia(start_date=None, end_date=None) -> pd.DataFrame:
        try:
            df = obtener_df_ventas()

            if df.empty:
                raise HTTPException(status_code=404, detail="No hay datos")

            df = SalesAnalyticsService._filtrar_fechas(df, start_date, end_date)

            resultado = (
                df.groupby(df["Fecha_Venta"].dt.date)["Margen_ERP"]
                .sum()
                .reset_index(name="total_margen")
            )

            if resultado.empty:
                raise HTTPException(
                    status_code=404,
                    detail="No hay registros en ese rango"
                )

            return resultado

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error en margen_por_dia: {str(e)}"
            )

    # =========================
    # TOP PRODUCTOS
    # =========================
    @staticmethod
    def top_productos(limit: int = 5, start_date=None, end_date=None) -> pd.DataFrame:
        try:
            df = obtener_df_ventas()

            df = SalesAnalyticsService._filtrar_fechas(df, start_date, end_date)

            return (
                df.groupby("Producto")["Venta_MXN"]
                .sum()
                .sort_values(ascending=False)
                .head(limit)
                .reset_index(name="total_ventas")
            )

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error en top_productos: {str(e)}"
            )

    # =========================
    # TOP CLIENTES
    # =========================
    @staticmethod
    def top_clientes(limit: int = 5, start_date=None, end_date=None) -> pd.DataFrame:
        try:
            df = obtener_df_ventas()

            df = SalesAnalyticsService._filtrar_fechas(df, start_date, end_date)

            return (
                df.groupby("Cliente")["Venta_MXN"]
                .sum()
                .sort_values(ascending=False)
                .head(limit)
                .reset_index(name="total_compras")
            )

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error en top_clientes: {str(e)}"
            )

    # =========================
    # CLIENTES + PRODUCTOS TOP
    # =========================
    @staticmethod
    def clientes_productos_top(limit: int = 5) -> pd.DataFrame:
        try:
            df = obtener_df_ventas()

            resultado = (
                df.groupby(["Cliente", "Producto"])["Venta_MXN"]
                .sum()
                .sort_values(ascending=False)
                .reset_index(name="total_compras")
            )

            return resultado.head(limit)

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error en clientes_productos_top: {str(e)}"
            )