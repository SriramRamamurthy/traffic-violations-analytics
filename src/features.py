import pandas as pd
import numpy as np

def extract_time_bucket(time_str):
    """
    Helper function to sort a HH:MM:SS time string into an analytical bucket.
    """
    try:
        if pd.isna(time_str) or time_str == 'nan':
            return 'UNKNOWN'
        
        # Extract just the hour number from the time string
        hour = int(str(time_str).split(':')[0])
        
        if 6 <= hour < 10:
            return 'MORNING RUSH (6AM-10AM)'
        elif 10 <= hour < 15:
            return 'MIDDAY (10AM-3PM)'
        elif 15 <= hour < 19:
            return 'AFTERNOON RUSH (3PM-7PM)'
        elif 19 <= hour < 23:
            return 'EVENING (7PM-11PM)'
        else:
            return 'NIGHT/EARLY MORNING (11PM-6AM)'
    except:
        return 'UNKNOWN'

def build_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enriches the cleaned DataFrame with engineered features 
    tailored for analytical dashboard cross-filtering.
    """
    feat_df = df.copy()
    
    # --- 1. TIME OF DAY BUCKETS ---
    if 'Time Of Stop' in feat_df.columns:
        # Apply our time bucketing helper function row-by-row
        feat_df['Time_Of_Day_Bucket'] = feat_df['Time Of Stop'].apply(extract_time_bucket)
        feat_df['Time_Of_Day_Bucket'] = feat_df['Time_Of_Day_Bucket'].astype('category')

    # --- 2. VIOLATION CATEGORIZATION ---
    if 'Description' in feat_df.columns:
        desc_col = feat_df['Description'].astype(str)
        
        # Default category allocation
        feat_df['Violation_Group'] = 'OTHER VIOLATIONS'
        
        # Vectorized keyword grouping matching rules
        feat_df.loc[desc_col.str.contains('SPEED|EXCEED', case=False, na=False), 'Violation_Group'] = 'SPEEDING'
        feat_df.loc[desc_col.str.contains('LICENSE|DRIVE OUT|SUSPEND|REVOKE', case=False, na=False), 'Violation_Group'] = 'LICENSE ISSUES'
        feat_df.loc[desc_col.str.contains('REGISTRATION|PLATE|TAG', case=False, na=False), 'Violation_Group'] = 'REGISTRATION & PAPERS'
        feat_df.loc[desc_col.str.contains('ALCOHOL|DUI|DWI|DRUNK|LIQUOR', case=False, na=False), 'Violation_Group'] = 'IMPAIRED DRIVING'
        feat_df.loc[desc_col.str.contains('LIGHT|SEATBELT|BELT|BRAKE|WINDOW', case=False, na=False), 'Violation_Group'] = 'EQUIPMENT DEFECTS'
        
        feat_df['Violation_Group'] = feat_df['Violation_Group'].astype('category')

    # --- 3. SEVERE INCIDENT FLAGS ---
    # Combine individual safety vectors into a single logical metric flag
    critical_indicators = ['Personal Injury', 'Property Damage', 'Fatal', 'Accident']
    existing_indicators = [col for col in critical_indicators if col in feat_df.columns]
    
    if existing_indicators:
        # If ANY of these columns are True, mark it as a severe high-risk record
        feat_df['Is_Severe_Incident'] = feat_df[existing_indicators].any(axis=1)
    else:
        feat_df['Is_Severe_Incident'] = False
        
    return feat_df