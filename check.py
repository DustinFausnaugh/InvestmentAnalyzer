import sqlite3
import pandas as pd

c = sqlite3.connect("housing.db")
print(pd.read_sql("""
    SELECT state, COUNT(*) AS zips
    FROM zip_codes GROUP BY state ORDER BY zips DESC
""", c))