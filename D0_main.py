from A_API import fetch_health_expenditure_per_capita
from B_cleaning import run_cleaning_pipeline
from C_CSV_filtered import align_datasets

def main():
    print("🚀 Starting data pipeline...")

   # Step 1: Fetch WHO Health Expenditure (2000–2021)
   
    fetch_health_expenditure_per_capita()
    # Step 2: Clean and harmonize all datasets
    run_cleaning_pipeline()

    # Step 3: align datasets 
    align_datasets()
    
    print("✅ All steps completed successfully.")

if __name__ == "__main__":
    main()