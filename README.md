# Rental Deal Analyzer

Rental deal analyzer built on Zillow's public rent and home value data. Pick a state and zip code, then adjust price, down payment, interest rate, property tax, and insurance to see monthly cash flow and the maximum break even price. Data is stored in SQLite and queried with SQL and pandas.

## What it does

Choose a state and zip code, then move the sliders for purchase price, down payment, interest rate, property tax, and insurance. The app compares the estimated monthly cost of owning the property against the market rent for that zip and shows the monthly cash flow. It also reports the maximum purchase price at which the property breaks even, which answers the question of what you should be willing to pay.

## How it works

The Zillow CSV files arrive in wide format, with one column per month. A Python script loads them into pandas, reshapes them to long format with `melt`, converts the month column to dates, and drops missing values. The cleaned data is then split into two tables and written to a SQLite database. The `zip_codes` table stores each zip once with its city, county, and state, and the `rent` table stores the monthly rent for each zip, linked by a foreign key. The Streamlit app queries the database with SQL, and pandas handles the analysis.

## Setup

Install the dependencies:

```
pip install pandas streamlit
```

## Data

Download the rent and home value CSV files from Zillow's research data page at https://www.zillow.com/research/data/ and place them in the project folder. The database and CSV files are not stored in this repository, so you need to build `housing.db` yourself before running the app.

```
python your_build_script.py
```

## Run

```
streamlit run app.py
```

The app opens in your browser at http://localhost:8501.

## Tools

Python, pandas, SQLite, SQL, Streamlit.
