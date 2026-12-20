import pandas as pd
import sqlite3

df=pd.read_csv("housingData.csv",dtype={"RegionName":str}) #reading in .csv file
zhvi = pd.read_csv("housingData2.csv", dtype={"RegionName": str}) #reading in 2nd .csv file
print(df.columns.to_list()[:10])
riv = df
print(riv.shape) #shows us  the size as tuple (rows,cloumns)
print(riv[["RegionName", "City"]].head(10)) # filterting to show regiion name, city. printing first 10 rows

#reshaping from wide to long
id_cols = ["RegionName", "City", "CountyName", "State"]
month_cols = [c for c in riv.columns if c[:2] == "20"] #month columns ending in 20

rent = riv.melt(id_vars=id_cols,value_vars = month_cols, var_name = "month", value_name="rent")
rent["month"] = pd.to_datetime(rent["month"]) # converting to an actual date that python understands
rent = rent.dropna(subset=["rent"]) # dropping missing entries from our rent column( drops the whole row)

print(rent.shape) #printing tuple (row,column)
print(rent.head()) #printing first 5 rows by default
print(rent["RegionName"].nunique()) #shows unqiue regions as whole number

#database
#creating tables
conn=sqlite3.connect("housing.db")
conn.executescript("""
DROP TABLE IF EXISTS rent;
DROP TABLE IF EXISTS zip_codes;

create table zip_codes (
    zip text primary key,
    city text,
    county text,
    state text
);

create table rent (
    zip text references zip_codes(zip),
    month text,
    rent real,
    primary key (zip,month)
);
""")

zips = rent[["RegionName","City","CountyName", "State"]].drop_duplicates() #dropping duplicates from specified columns
zips.columns = ["zip","city","county","state"] #renaming columns of zip
zips.to_sql("zip_codes", conn, if_exists = "append",index=False) 

r=rent[["RegionName", "month", "rent"]].copy() # copying into r (seperate table), copy() allows independence from original dataFrame
r.columns=["zip","month","rent"] #renaming columns to match rent table we created above, allows for .to_sql
r["month"] = r["month"].dt.strftime("%Y-%m-%d")
r.to_sql("rent", conn, if_exists = "append", index =False) #.to_sql creates a new table. This new table now lives on disk rather then RAM(dataframe).
#this also allows us to enforece rules, use aggregate functions in sql

print(pd.read_sql("""
    select z.city,r.month,r.rent
    from rent r join zip_codes z on z.zip = r.zip
    where r.zip = '92592'
    order by r.month desc
    limit 5
""", conn))

growth = pd.read_sql("""
    WITH yoy AS (
        SELECT zip, month, rent,
               LAG(rent, 12) OVER (PARTITION BY zip ORDER BY month) AS rent_12mo_ago
        FROM rent
    )
    SELECT z.city, y.zip, y.rent,
           ROUND((y.rent - y.rent_12mo_ago) * 100.0 / y.rent_12mo_ago, 2) AS growth_pct
    FROM yoy y JOIN zip_codes z ON z.zip = y.zip
    WHERE y.month = '2026-10-31' AND y.rent_12mo_ago IS NOT NULL
    ORDER BY growth_pct DESC
""", conn)

print(growth.head(10))
print(growth.tail(10))
print(growth[growth["zip"] == "92592"])

print(zhvi.shape)

print(pd.read_sql("""
    SELECT zip, MIN(month) AS first_month, COUNT(*) AS months
    FROM rent GROUP BY zip ORDER BY months
    LIMIT 10
""", conn))

#for housingdata2
zhvi_riv = zhvi[(zhvi["State"] == "CA") & (zhvi["CountyName"] == "Riverside County")] #filter saved to variable
print(zhvi_riv.shape)

z_months = [c for c in zhvi_riv.columns if c[:2] in ("19", "20")] #filtering for columns that haves dates
value = zhvi_riv.melt(id_vars=["RegionName", "City", "CountyName", "State"],
                      value_vars=z_months, var_name="month", value_name="home_value")
value = value.dropna(subset=["home_value"])

# add any zips the rent file didn't have
have = set(pd.read_sql("SELECT zip FROM zip_codes", conn)["zip"])
new = value[["RegionName", "City", "CountyName", "State"]].drop_duplicates()
new = new[~new["RegionName"].isin(have)]
new.columns = ["zip", "city", "county", "state"]
new.to_sql("zip_codes", conn, if_exists="append", index=False)

conn.execute("DROP TABLE IF EXISTS home_value")
conn.execute("CREATE TABLE home_value (zip TEXT REFERENCES zip_codes(zip), month TEXT, home_value REAL, PRIMARY KEY (zip, month))")
hv = value[["RegionName", "month", "home_value"]].copy()
hv.columns = ["zip", "month", "home_value"]
hv.to_sql("home_value", conn, if_exists="append", index=False)

print(pd.read_sql("SELECT COUNT(*) AS rows, COUNT(DISTINCT zip) AS zips, MIN(month) AS first FROM home_value", conn))

conn.close()
def cash_flow(zip_code, price, down_pct=0.20, rate=0.065, years=30):
    c = sqlite3.connect("housing.db")
    rent = pd.read_sql(
        "SELECT rent FROM rent WHERE zip = ? ORDER BY month DESC LIMIT 1",
        c, params=(zip_code,))["rent"].iloc[0]
    c.close()

    loan = price * (1 - down_pct)
    n = years * 12
    r = rate / 12

    mortgage = loan * r / (1 - (1 + r) ** -n)

    tax = price * 0.0125 / 12
    insurance = price * 0.004 / 12
    vacancy = rent * 0.05
    maintenance = rent * 0.08

    return rent - mortgage - tax - insurance - vacancy - maintenance

print(cash_flow("92592", 750000))

for price in range(300000, 800000, 50000): #start at 300000, step 50000, stop at 800000
    print(price, round(cash_flow("92592", price)))
    

def max_price(zip_code, **kwargs):
    a = cash_flow(zip_code, 0, **kwargs)
    slope = (cash_flow(zip_code, 1_000_000, **kwargs) - a) / 1_000_000
    return -a / slope

print(round(max_price("92592")))