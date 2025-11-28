import requests
import pandas as pd
import os

def fetch_indicator_list(api_url="https://ghoapi.azureedge.net/api/Indicator", output_path="csv_files/gho_indicators.csv"):
    """
    Fetches the complete list of WHO indicators and saves it to a CSV file.
    """
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        data = response.json()
        df = pd.json_normalize(data["value"])
        df_subset = df[["IndicatorCode", "IndicatorName"]]
    except Exception as e:
        print(f" Failed to fetch indicator list: {e}")
        return

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df_subset.to_csv(output_path, index=False)
    print(f"✅ Indicator list saved to: {output_path}")

def fetch_health_expenditure_per_capita(indicator_code="WHS2_131", output_path="csv_files/HealthExpenditurePerCapita_2000_2021.csv"):
    """
    Fetches Health Expenditure Per Capita data from the WHO API and saves filtered results to a CSV file.
    """
    url = f"https://ghoapi.azureedge.net/api/{indicator_code}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        df = pd.json_normalize(data["value"])
    except Exception as e:
        print(f" Failed to fetch health expenditure data: {e}")
        return

    # Select and rename relevant columns
    df = df[["SpatialDim", "TimeDim", "NumericValue"]]
    df.columns = ["Country", "Year", "HealthExpenditurePerCapita"]

    # Filter for years between 2000 and 2021
    df = df[df["Year"].between(2000, 2021)]

    # Convert to numeric and drop invalid rows
    df["HealthExpenditurePerCapita"] = pd.to_numeric(df["HealthExpenditurePerCapita"], errors="coerce")
    df.dropna(subset=["HealthExpenditurePerCapita"], inplace=True)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"✅ Health expenditure data saved to: {output_path}")