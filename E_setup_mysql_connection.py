# connect to Mysql and create database 

import mysql.connector
from mysql.connector import Error


try:
    conn = mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="Sabrina1995@"
    )
    if conn.is_connected():
        cursor = conn.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS rncp_project;")
        print(" Database 'rncp_project' created or already exists.")
        cursor.close()
except Error as e:
    print(f" Error while creating the database: {e}")
finally:
    if conn.is_connected():
        conn.close()



# reconnect to the new database 

conn = mysql.connector.connect(
    host="127.0.0.1",
    user="root",
    password="Sabrina1995@",
    database="rncp_project"
)
cursor = conn.cursor()

# Central table: Demographics
try:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS CountryYear (
            cy_id INT AUTO_INCREMENT PRIMARY KEY,
            Country VARCHAR(100) NOT NULL,
            Year INT NOT NULL,
            UNIQUE (Country, Year)
        );
    """)
    print("✅ Table 'Demographics' created.")
except Error as e:
    print(f"❌ Error creating Demographics table: {e}")


# create the Mortality table 

try:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Mortality (
            id INT AUTO_INCREMENT PRIMARY KEY,
            cy_id INT,
            Sex VARCHAR(10),
            cause VARCHAR(255),
            all_ages INT,
            age_0 INT,
            age_1 INT,
            age_2 INT,
            age_3 INT,
            age_4 INT,
            age_5_9 INT,
            age_10_14 INT,
            age_15_19 INT,
            age_20_24 INT,
            age_25_29 INT,
            age_30_34 INT,
            age_35_39 INT,
            age_40_44 INT,
            age_45_49 INT,
            age_50_54 INT,
            age_55_59 INT,
            age_60_64 INT,
            age_65_69 INT,
            age_70_74 INT,
            age_75_79 INT,
            age_80_84 INT,
            age_85_89 INT,
            age_90_94 INT,
            age_95_over INT,
            age_unspecified INT,
            FOREIGN KEY (cy_id) REFERENCES CountryYear(cy_id)
        );
    """)
    print(" Table 'Mortality' created or already exists.")
except Error as e:
    print(f" Error while creating the table: {e}")

# create the population table 

try:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Population (
            id INT AUTO_INCREMENT PRIMARY KEY,
            cy_id INT,
            Sex VARCHAR(10),
            pall_ages INT,
            p0 INT,
            p1 INT,
            p2 INT,
            p3 INT,
            p4 INT,
            p5_9 INT,
            p10_14 INT,
            p15_19 INT,
            p20_24 INT,
            p25_29 INT,
            p30_34 INT,
            p35_39 INT,
            p40_44 INT,
            p45_49 INT,
            p50_54 INT,
            p55_59 INT,
            p60_64 INT,
            p65_69 INT,
            p70_74 INT,
            p75_79 INT,
            p80_84 INT,
            p85_89 INT,
            p90_94 INT,
            p95_over INT,
            punspecified INT,
            FOREIGN KEY (cy_id) REFERENCES CountryYear(cy_id)
        );
    """)
    print(" Table 'Population' created or already exists.")
except Error as e:
    print(f" Error while creating the table: {e}")


# create HDI table 

try:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS HDI (
            id INT AUTO_INCREMENT PRIMARY KEY,
            cy_id INT,
            HDI FLOAT,
            FOREIGN KEY (cy_id) REFERENCES CountryYear(cy_id)
        );
    """)
    print(" Table 'HDI' created or already exists.")
except Error as e:
    print(f" Error while creating the table: {e}")


# create Health_expenditure table

try:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Health_expenditure (
            id INT AUTO_INCREMENT PRIMARY KEY,
            cy_id INT,
            HealthExpenditurePerCapita FLOAT,
            FOREIGN KEY (cy_id) REFERENCES CountryYear(cy_id)
        );
    """)
    print(" Table 'Health_expenditure' created or already exists.")
except Error as e:
    print(f" Error while creating the table: {e}")

cursor.close()
conn.close()

