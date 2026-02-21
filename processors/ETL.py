import pandas as pd
from pathlib import Path
import logging
import re

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


class SalesProcessor:

    REQUIRED_COLUMNS = [
        "Ventas — Fecha de Venta",
        "Cantidad",
        "Cliente",
        "Producto",
        "P.U. s/Desc.",
        "Inventariables — Costo de compra con impuestos",
        "Ventas — Almacén",
        "Margen"
    ]

    def __init__(self, tipo_cambio: float = 17.50):
        self.supported_formats = ['.xlsx', '.xls', '.csv']
        self.tipo_cambio = tipo_cambio

        self.base_dir = Path(__file__).resolve().parent.parent
        self.default_file = self.base_dir / "data" / "ventas.xlsx"

    # =========================
    # API PRINCIPAL
    # =========================

    def process_file(self, file_path: Path = None) -> pd.DataFrame:

        if file_path is None:
            file_path = self.default_file

        df = self.load_file(file_path)
        logger.info(f"Archivo '{file_path.name}' cargado correctamente.")

        df = self.transform(df)
        logger.info("Transformaciones ETL aplicadas correctamente.")

        return df

    # =========================
    # EXTRACCIÓN
    # =========================

    def load_file(self, file_path: Path) -> pd.DataFrame:

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"El archivo '{path}' no existe.")

        if path.suffix.lower() not in self.supported_formats:
            raise ValueError(f"Formato no soportado: {path.suffix}")

        try:
            if path.suffix.lower() == '.csv':
                df = pd.read_csv(path, encoding="utf-8-sig")
            else:
                df = pd.read_excel(path)

        except Exception as e:
            logger.error(f"Error al leer archivo: {e}")
            raise ValueError(f"No se pudo leer el archivo: {e}")

        if df.empty:
            raise ValueError("El archivo está vacío.")

        df.columns = df.columns.str.strip()
        self._validate_columns(df)

        return df

    def _validate_columns(self, df: pd.DataFrame):

        missing_columns = [
            col for col in self.REQUIRED_COLUMNS
            if col not in df.columns
        ]

        if missing_columns:
            raise ValueError(f"Faltan columnas requeridas: {missing_columns}")

        logger.debug("Columnas validadas correctamente.")

    # =========================
    # TRANSFORMACIÓN
    # =========================

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:

        df = df.copy()

    # ✅ LIMPIEZA PRIMERO (MUY IMPORTANTE)
        df["Cantidad"] = df["Cantidad"].apply(self._limpiar_cantidad)

        df["Precio_Unitario"] = df["P.U. s/Desc."].apply(self._limpiar_moneda)
        df["Costo_USD"] = df["Inventariables — Costo de compra con impuestos"].apply(self._limpiar_moneda)
        df["Margen_ERP"] = df["Margen"].apply(self._limpiar_moneda)

        # ✅ AHORA SÍ CÁLCULOS SEGUROS
        df["Venta_MXN"] = df["Precio_Unitario"] * df["Cantidad"]
        df["Costo_MXN"] = df["Costo_USD"] * self.tipo_cambio
        df["Margen_Recalc"] = df["Venta_MXN"] - df["Costo_MXN"]
        df["Diff_Margen"] = df["Margen_ERP"] - df["Margen_Recalc"]

        df["Fecha_Venta"] = pd.to_datetime(
            df["Ventas — Fecha de Venta"],
            errors="coerce"
        )

        return df
    # =========================
    # HELPERS DE LIMPIEZA
    # =========================
    def _limpiar_moneda(self, valor):

        if pd.isna(valor):
            return 0.0

        valor = str(valor)
        valor = re.sub(r"[^\d.-]", "", valor)

        try:
            return float(valor)
        except:
            return 0.0

    def _limpiar_cantidad(self, valor):

        if pd.isna(valor):
            return 0

        try:
            return int(float(valor))
        except:
            return 0

# ✅ Instancia reutilizable


sales_processor = SalesProcessor()


if __name__ == "__main__":
    try:
        df = sales_processor.process_file()
        print("\nETL ejecutado correctamente ✅\n")
        print(df.head())
    except Exception as e:
        print(f"\nError en ETL ❌ → {e}\n")
