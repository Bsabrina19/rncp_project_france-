import pandas as pd

def align_datasets():
    # Load cleaned CSVs
    df_mortality = pd.read_csv("csv_clean/mortality.csv")
    df_pop = pd.read_csv("csv_clean/population.csv")
    df_expenditure = pd.read_csv("csv_clean/HealthExpenditure.csv")
    df_hdi = pd.read_csv("csv_clean/HDI.csv")

    # Find common countries
    common_countries = set(df_mortality["Country"]) \
        & set(df_pop["Country"]) \
        & set(df_expenditure["Country"]) \
        & set(df_hdi["Country"])

    # Filter mortality + population
    df_mortality_aligned = df_mortality[df_mortality["Country"].isin(common_countries)]
    df_pop_aligned = df_pop[df_pop["Country"].isin(common_countries)]
    df_mortality_aligned.to_csv("csv_clean/mortality_aligned.csv", index=False)
    df_pop_aligned.to_csv("csv_clean/population_aligned.csv", index=False)
    print(" Population aligned and saved")

    # Filter HDI + expenditure
    df_hdi_aligned = df_hdi[df_hdi["Country"].isin(common_countries)]
    df_expenditure_aligned = df_expenditure[df_expenditure["Country"].isin(common_countries)]
    df_hdi_aligned.to_csv("csv_clean/hdi_aligned.csv", index=False)
    df_expenditure_aligned.to_csv("csv_clean/health_exp_aligned.csv", index=False)
    print(" Health expenditure aligned and saved")

