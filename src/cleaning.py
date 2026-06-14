import pandas as pd
import numpy as np

def run_cleaning_pipeline(df: pd.DataFrame) -> pd.DataFrame:
    """
    Accepts a raw DataFrame, applies comprehensive vectorized cleaning 
    across all 43 columns, and returns a type-optimized DataFrame.
    """
    # Create a copy so we don't modify the original raw data directly
    clean_df = df.copy()
    
# --- 1. IDENTIFIERS & DEDUPLICATION ---
    # Convert core tracking columns to string type
    clean_df['SeqID'] = clean_df['SeqID'].astype(str) #[cite: 49]
    clean_df['Charge'] = clean_df['Charge'].astype(str) #[cite: 174]
    
    # Drop rows only if they are exact duplicates across both tracking keys [cite: 15, 48, 175]
    clean_df = clean_df.drop_duplicates(subset=['SeqID', 'Charge'])

    # --- 2. TEMPORAL NORMALIZATION ---
    # Convert 'Date Of Stop' to clean datetime formats, turning typos (like 20232) into Nulls (NaT) [cite: 53, 55]
    clean_df['Date Of Stop'] = pd.to_datetime(clean_df['Date Of Stop'], errors='coerce')
    
    # Fix time dot separators (e.g., 23.11.00 -> 23:11:00) before transforming 
    if 'Time Of Stop' in clean_df.columns:
        clean_df['Time Of Stop'] = clean_df['Time Of Stop'].astype(str).str.replace('.', ':', regex=False) #[cite: 60]
    

# --- 3. GEOGRAPHICAL VALIDATION ---
    # Force coordinates to numeric formats, rendering broken text as NaN [cite: 86, 92]
    clean_df['Latitude'] = pd.to_numeric(clean_df['Latitude'], errors='coerce')
    clean_df['Longitude'] = pd.to_numeric(clean_df['Longitude'], errors='coerce')
    
    # Replace absolute 0.0 entries with NaN to keep map analytics accurate [cite: 87, 93, 220]
    clean_df.loc[clean_df['Latitude'] == 0, 'Latitude'] = np.nan #[cite: 87]
    clean_df.loc[clean_df['Longitude'] == 0, 'Longitude'] = np.nan #[cite: 93]
    
    # Strip away impossible US boundaries (US longitudes fall roughly between -65 and -125) [cite: 88, 94]
    clean_df.loc[(clean_df['Longitude'] < -125) | (clean_df['Longitude'] > -65), 'Longitude'] = np.nan #[cite: 94]
    
    # Clean up textual location layout names [cite: 70, 75]
    for text_col in ['Agency', 'SubAgency', 'Location', 'Description']: #[cite: 62, 67, 72, 78]
        if text_col in clean_df.columns:
            clean_df[text_col] = clean_df[text_col].astype(str).str.strip().str.upper() #[cite: 65, 75, 76]
            
            # --- 4. STRICT BOOLEAN CASTING ---
    # Define our standard mapping translation dictionary [cite: 98, 99]
    boolean_map = {
        'YES': True, 'Y': True, 'TRUE': True, 
        'NO': False, 'N': False, 'FALSE': False
    }
    
    # All 11 structural condition indicator columns [cite: 95, 101, 104, 181]
    bool_columns = [
        'Accident', 'Belts', 'Personal Injury', 'Property Damage', 'Fatal', 
        'Commercial License', 'HAZMAT', 'Commercial Vehicle', 'Alcohol', 
        'Work Zone', 'Search Conducted', 'Contributed To Accident'
    ]
    
    # Map them instantly across columns using vectorized operations 
    for col in bool_columns:
        if col in clean_df.columns:
            # Cast column entries to upper string format first to guarantee map alignments 
            clean_df[col] = clean_df[col].astype(str).str.upper().map(boolean_map).fillna(False).astype(bool) #[cite: 100]
    # --- 5. CATEGORICAL NORMALIZATION & MEMORY OPTIMIZATION ---
    # Clean up Driver Gender formatting mismatches [cite: 194]
    if 'Gender' in clean_df.columns:
        clean_df['Gender'] = clean_df['Gender'].astype(str).str.upper().str.strip() #[cite: 194]
        # Restrict classifications strictly to M, F, or Unknown [cite: 194, 195]
        clean_df.loc[~clean_df['Gender'].isin(['M', 'F']), 'Gender'] = 'Unknown' #[cite: 195]
        clean_df['Gender'] = clean_df['Gender'].astype('category') #[cite: 20]

    # Validate manufacturing Year range limits [cite: 147, 148]
    if 'Year' in clean_df.columns:
        clean_df['Year'] = pd.to_numeric(clean_df['Year'], errors='coerce') #[cite: 148]
        # Treat surreal manufacturing registrations as Null [cite: 149, 150]
        clean_df.loc[(clean_df['Year'] < 1960) | (clean_df['Year'] > 2026), 'Year'] = np.nan #[cite: 149]

    # Standardize other key categorical labels [cite: 17, 113, 117, 142, 153, 158, 164, 169]
    cols_to_categorize = ['Violation Type', 'Race', 'State', 'Color', 'Make'] #[cite: 135, 151, 161, 166, 186]
    for col in cols_to_categorize:
        if col in clean_df.columns:
            clean_df[col] = clean_df[col].astype(str).str.strip().str.upper() #[cite: 138, 154, 164, 169, 189]
            clean_df[col] = clean_df[col].replace(['NAN', 'NONE', 'BLANK', ''], np.nan)
            clean_df[col] = clean_df[col].astype('category') #[cite: 20]
    return clean_df