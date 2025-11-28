import pandas as pd
import os

def run_cleaning_pipeline():
    """
    Cleans and harmonizes all datasets:
    - Mortality (ICD-10 parts 1–6)
    - Population
    - Health Expenditure (WHO API + complementary file)
    - Human Development Index (HDI)
    Saves cleaned outputs to csv_clean/
    """
    # Load country code mapping
    country_path = "csv_files/country_codes"
    if not os.path.exists(country_path):
        print(f" Missing country code file: {country_path}")
        return
    country_map = pd.read_csv(country_path)
    country_dict = dict(zip(country_map["country"], country_map["name"]))

    # Clean mortality files
    mortality_parts = []
    for i in range(1, 7):
        path = f"csv_files/mortalityICD10_part{i}"
        if not os.path.exists(path):
            continue
        df = pd.read_csv(path, low_memory=False)
        df.drop(columns=df.columns[df.isnull().mean() > 0.9], inplace=True)
        df.drop(columns=["IM_Deaths1", "IM_Deaths2", "IM_Deaths3", "IM_Deaths4"], inplace=True, errors='ignore')
        for col in df.select_dtypes(include=["float64", "int64"]).columns:
            df[col] = df.groupby(["Sex", "Year"])[col].transform(lambda x: x.fillna(x.median()))
            df[col] = df[col].fillna(df[col].median())
        mortality_parts.append(df)

    df_mortality = pd.concat(mortality_parts, ignore_index=True)
    df_mortality = df_mortality[df_mortality["Year"].between(2000, 2023)]
    df_mortality.drop(columns=['List', 'Frmat', 'IM_Frmat'], inplace=True, errors='ignore')
    df_mortality['Sex'] = df_mortality['Sex'].replace({1: 'Male', 2: 'Female'})
    df_mortality = df_mortality[df_mortality['Sex'].isin(['Male', 'Female'])]

    death_cols = {f"Deaths{i}": age for i, age in enumerate([
        "all_ages", "age_0", "age_1", "age_2", "age_3", "age_4", "age_5_9", "age_10_14", "age_15_19", "age_20_24",
        "age_25_29", "age_30_34", "age_35_39", "age_40_44", "age_45_49", "age_50_54", "age_55_59", "age_60_64",
        "age_65_69", "age_70_74", "age_75_79", "age_80_84", "age_85_89", "age_90_94", "age_95_over", "age_unspecified"
    ], start=1)}
    df_mortality.rename(columns=death_cols, inplace=True)
    df_mortality["Country"] = df_mortality["Country"].replace(country_dict)
    os.makedirs("csv_clean", exist_ok=True)
    df_mortality.to_csv("csv_clean/mortality.csv", index=False)
    print(" Mortality cleaned")

    # Clean population
    pop_path = "csv_files/population"
    if os.path.exists(pop_path):
        df_pop = pd.read_csv(pop_path, low_memory=False)
        df_pop = df_pop[df_pop["Year"].between(2000, 2023)]
        df_pop.drop(columns=df_pop.columns[df_pop.isnull().mean() > 0.9], inplace=True)
        for col in df_pop.columns:
            if col.startswith("Pop"):
                df_pop[col] = df_pop.groupby(["Sex", "Year"])[col].transform(lambda x: x.fillna(x.median()))
                df_pop[col] = df_pop[col].fillna(df_pop[col].median())
        df_pop['Sex'] = df_pop['Sex'].replace({1: 'Male', 2: 'Female'})
        df_pop = df_pop[df_pop['Sex'].isin(['Male', 'Female'])]
        df_pop["Country"] = df_pop["Country"].replace(country_dict)
        df_pop.drop(columns=['Frmat', 'Lb'], inplace=True, errors='ignore')
        pop_cols = {f"Pop{i}": f"p{age}" for i, age in enumerate([
            "all_ages", "0", "1", "2", "3", "4", "5_9", "10_14", "15_19", "20_24",
            "25_29", "30_34", "35_39", "40_44", "45_49", "50_54", "55_59", "60_64",
            "65_69", "70_74", "75_79", "80_84", "85_89", "90_94", "95_over", "unspecified"
        ], start=1)}
        df_pop.rename(columns=pop_cols, inplace=True)
        df_pop.to_csv("csv_clean/population.csv", index=False)
        print(" Population cleaned")
        

    # Clean health expenditure (WHO + complementary)
api_path = "csv_files/HealthExpenditurePerCapita_2000_2021.csv"
extra_path = "csv_files/healthexpenditurepercapita2022_2023.csv"
mapping_path = "csv_files/code_to_country.csv"

if os.path.exists(api_path) and os.path.exists(extra_path) and os.path.exists(mapping_path):
    # Load WHO code-to-country mapping
    code_map_df = pd.read_csv(mapping_path)
    code_to_country = dict(zip(code_map_df["Code"], code_map_df["Country"]))

    # Load WHO API data and map codes
    df_api = pd.read_csv(api_path)
    df_api["HealthExpenditurePerCapita"] = pd.to_numeric(df_api["HealthExpenditurePerCapita"], errors="coerce")
    df_api["Country"] = df_api["Country"].map(code_to_country)

    # Load complementary file for 2022–2023
    df_extra = pd.read_csv(extra_path)
    df_extra = df_extra[["Country Name", "2022 [YR2022]", "2023 [YR2023]"]]
    df_extra = df_extra.melt(
        id_vars="Country Name",
        var_name="Year",
        value_name="HealthExpenditurePerCapita"
    )
    df_extra.rename(columns={"Country Name": "Country"}, inplace=True)
    df_extra["Year"] = df_extra["Year"].str.extract(r"(\d{4})").astype(int)

    # Filter out non-country rows
    exclude = [
        "World", "Upper middle income", "Indicator Name",
        "Current health expenditure per capita, PPP (current international $)"
    ]
    df_extra = df_extra[~df_extra["Country"].isin(exclude)].dropna()

    # Combine both sources
    df_expenditure = pd.concat([df_api, df_extra], ignore_index=True)
    df_expenditure["HealthExpenditurePerCapita"] = pd.to_numeric(df_expenditure["HealthExpenditurePerCapita"], errors="coerce")
    df_expenditure.dropna(axis=1, how='all', inplace=True)
    df_expenditure.dropna(inplace=True)

    df_expenditure.columns = df_expenditure.columns.astype(str).str.strip()
    df_expenditure.to_csv("csv_clean/HealthExpenditure.csv", index=False)
    print(" Health Expenditure cleaned")

    # Clean HDI
    hdi_path = "csv_files/human-development-index.csv"
    if os.path.exists(hdi_path):
        df_hdi = pd.read_csv(hdi_path)
        df_hdi = df_hdi[df_hdi["Year"].between(2000, 2023)][["Entity", "Year", "Human Development Index"]]
        df_hdi.rename(columns={"Entity": "Country","Human Development Index":"HDI"}, inplace=True)
        df_hdi.dropna(axis=1, how='all', inplace=True)
        df_hdi.dropna(inplace=True)
        df_hdi.columns = df_hdi.columns.astype(str).str.strip()
        df_hdi.to_csv("csv_clean/HDI.csv", index=False)
        print(" HDI cleaned")