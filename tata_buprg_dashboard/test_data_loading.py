#!/usr/bin/env python
"""Debug script to test data loading"""
import pandas as pd
import sys

try:
    print("=" * 60)
    print("TESTING DATA LOADING")
    print("=" * 60)
    
    # Load Excel
    print("\n1. Loading Excel file...")
    df = pd.read_excel("2303_CEP_FY27-Mastersheet.xlsx", sheet_name="Master Sheet", header=1)
    print(f"   ✓ Loaded {len(df)} rows")
    
    # Filter by Status
    print("\n2. Filtering by Status (removing NaN)...")
    df = df.dropna(subset=["Status"])
    print(f"   ✓ After filter: {len(df)} rows")
    
    # Rename columns
    print("\n3. Renaming columns...")
    num_cols = {
        "Capex \n(Rs. Cr)": "Capex",
        "FY-27 ": "FY27",
        "FY-28": "FY28",
        "FY-29": "FY29",
        "FY-30 Beyond": "FY30"
    }
    df = df.rename(columns=num_cols)
    print(f"   ✓ Renamed columns: {list(num_cols.values())}")
    
    # Convert numeric columns
    print("\n4. Converting numeric columns...")
    for c in ["Capex", "FY27", "FY28", "FY29", "FY30"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    print(f"   ✓ Converted: {['Capex', 'FY27', 'FY28', 'FY29', 'FY30']}")
    
    # Clean category and BUPRG names
    print("\n5. Cleaning Category and BUPRG names...")
    df["Category_clean"] = df["Category"].str.replace(r"^\d+\.\s*", "", regex=True)
    df["BUPRG_clean"] = df["BUPRG"].str.replace(r"^\d+\.\s*", "", regex=True)
    print(f"   ✓ Created Category_clean and BUPRG_clean")
    
    # Show summary
    print("\n" + "=" * 60)
    print("DATA SUMMARY")
    print("=" * 60)
    print(f"Total Proposals: {len(df)}")
    print(f"Total Capex: ₹{df['Capex'].sum():,.0f} Cr")
    print(f"\nStatus Distribution:")
    print(df["Status"].value_counts())
    print(f"\nCEP Values: {df['CEP'].unique()}")
    print(f"Priority Values: {df['Priority 1'].unique()}")
    print(f"\nCategories: {df['Category_clean'].unique()[:10]}")  # First 10
    print(f"\nBUPRG Units: {df['BUPRG_clean'].unique()[:10]}")  # First 10
    
    print("\n✅ Data loading test PASSED!")
    sys.exit(0)
    
except Exception as e:
    print(f"\n❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
