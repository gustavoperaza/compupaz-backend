from processors.ETL import sales_processor


def obtener_df_ventas():
    try:
        df = sales_processor.process_file()

        if df.empty:
            raise ValueError("DataFrame vacío")

        return df

    except Exception as e:
        raise RuntimeError(f"Error obteniendo ventas: {str(e)}")
