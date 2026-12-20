import sqlite3
import pandas as pd

def cash_flow(zip_code, price, down_pct=0.20, rate=0.065, years=30, tax_rate=.0125,ins_rate=.004):
    c = sqlite3.connect("housing.db")
    rent = pd.read_sql(
        "SELECT rent FROM rent WHERE zip = ? ORDER BY month DESC LIMIT 1",
        c, params=(zip_code,))["rent"].iloc[0]
    c.close()

    loan = price * (1 - down_pct)
    n = years * 12
    r = rate / 12

    mortgage = loan * r / (1 - (1 + r) ** -n)

    tax = price * tax_rate / 12
    insurance = price * ins_rate / 12
    vacancy = rent * 0.05
    maintenance = rent * 0.08

    return rent - mortgage - tax - insurance - vacancy - maintenance

print(cash_flow("92592", 750000))

for price in range(300000, 800000, 50000):
    print(price, round(cash_flow("92592", price)))
    

def max_price(zip_code, **kwargs):
    a = cash_flow(zip_code, 0, **kwargs)
    slope = (cash_flow(zip_code, 1_000_000, **kwargs) - a) / 1_000_000
    return -a / slope

print(round(max_price("92592")))