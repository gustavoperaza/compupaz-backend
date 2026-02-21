import pandas as pd
pd.set_option("display.float_format", "{:,.2f}".format)
from services.sales_analytics_service import SalesAnalyticsService

print(SalesAnalyticsService.resumen_general())
print(SalesAnalyticsService.ventas_por_dia())
print(SalesAnalyticsService.top_productos())
