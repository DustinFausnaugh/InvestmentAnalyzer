import sqlite3
import pandas as pd
import streamlit as st
from calc import cash_flow, max_price

@st.cache_data
def load_zips():
    c = sqlite3.connect("housing.db")
    z = pd.read_sql("""
        SELECT DISTINCT z.zip, z.city, z.state FROM zip_codes z
        JOIN rent r ON r.zip = z.zip ORDER BY z.state, z.city
    """, c)
    c.close()
    return z

zips = load_zips()

st.title("Rental Deal Analyzer")

state = st.selectbox("State", sorted(zips["state"].unique()))
sz = zips[zips["state"] == state]
choice = st.selectbox("Zip code", sz["zip"] + " - " + sz["city"])
zip_code = choice.split(" - ")[0]
#creating page sliders
price = st.number_input("Purchase price", value=500000, step=10000)
down = st.slider("Down payment %", 5, 50, 20) / 100
rate = st.slider("Interest rate %", 3.0, 9.0, 6.5, 0.125) / 100
tax = st.slider("Property tax % of price", 0.2, 3.0, 1.25, 0.05) / 100
ins = st.slider("Insurance % of price", 0.1, 2.0, 0.4, 0.05) / 100


cf = cash_flow(zip_code, price, down_pct=down, rate=rate, tax_rate=tax, ins_rate=ins)
mp = max_price(zip_code, down_pct=down, rate=rate, tax_rate=tax, ins_rate=ins)

st.metric("Monthly cash flow", f"${cf:,.0f}")
st.metric("Max price to break even", f"${mp:,.0f}")