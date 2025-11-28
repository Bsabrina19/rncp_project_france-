import pandas as pd
import mysql.connector
from mysql.connector import Error

# Connect to the database
def connect_to_db():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="Sabrina1995@",
        database="rncp_project"
    )

# Helper: get or insert cy_id from CountryYear
def get_or_create_cy_id(cursor, country, year):
    cursor.execute("SELECT cy_id FROM CountryYear WHERE Country=%s AND Year=%s", (country, year))
    result = cursor.fetchone()
    if result:
        return result[0]
    else:
        cursor.execute("INSERT INTO CountryYear (Country, Year) VALUES (%s, %s)", (country, year))
        return cursor.lastrowid

# Import function adapted to tables with cy_id
def import_csv_to_table(csv_path, table_name, drop_cols=['Country','Year']):
    try:
        conn = connect_to_db()
        cursor = conn.cursor()

        df = pd.read_csv(csv_path)
        

        for _, row in df.iterrows():
            country = row['Country']
            year = int(row['Year'])
            cy_id = get_or_create_cy_id(cursor, country, year)

            # keep all columns except Country/Year
            table_columns = [col for col in df.columns if col not in drop_cols]
            placeholders = ', '.join(['%s'] * (len(table_columns) + 1))  # +1 for cy_id
            columns = 'cy_id, ' + ', '.join(table_columns)
            values = [cy_id] + [row[col] for col in table_columns]

            sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
            cursor.execute(sql, values)

        conn.commit()
        print(f"✅ Data imported into '{table_name}' from {csv_path}")

    except Error as e:
        print(f"❌ Error importing into '{table_name}': {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

# === Import each CSV ===
import_csv_to_table("csv_clean/mortality_aligned.csv", "Mortality")
import_csv_to_table("csv_clean/population_aligned.csv", "Population")
import_csv_to_table("csv_clean/hdi_aligned.csv", "HDI")
import_csv_to_table("csv_clean/health_exp_aligned.csv", "Health_expenditure")