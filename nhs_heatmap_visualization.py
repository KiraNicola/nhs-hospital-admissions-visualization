"""
NHS Hospital Admissions Heatmap Visualization
Research Methods Coursework 2 - University of Nottingham

This script processes NHS Hospital Episode Statistics (HES) data from 2019-2023
and generates a heatmap visualization showing the impact of COVID-19 lockdown
on hospital admissions across different diagnosis categories.

Author: Zixin LI
Date: April 2026
Course: COMP4037 Research Methods
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# ==================== CONFIGURATION ====================
# Path to NHS Hospital Admissions data directory
DATA_DIR = r"D:\RMCW2\NHS Hospital Admissions"

# Years of interest (pre-COVID, lockdown, recovery)
YEARS = {
    '2019-20': 'hosp-epis-stat-admi-diag-2019-20-tab supp.xlsx',
    '2020-21': 'hosp-epis-stat-admi-diag-2020-21-tab.xlsx',
    '2021-22': 'hosp-epis-stat-admi-diag-2021-22-tab.xlsx',
    '2022-23': 'hosp-epis-stat-admi-diag-2022-23-tab_V2.xlsx'
}

# Number of top diagnosis categories to display
TOP_N = 20

# ==================== DATA LOADING ====================

def load_year_data(filepath, year_label):
    """
    Load NHS data for a single year.
    
    NHS Excel file structure:
    - Rows 1-9: Metadata and explanatory text
    - Row 10: Column headers
    - Row 12: Total summary row
    - Row 13+: Actual diagnosis data
    
    Args:
        filepath: Path to the Excel file
        year_label: Year label (e.g., '2019-20')
    
    Returns:
        DataFrame with cleaned data for the year
    """
    print(f"Loading {year_label}...")
    
    try:
        # Read Primary Diagnosis Summary sheet
        # header=9 means row 10 is used as column names (0-indexed)
        df = pd.read_excel(
            filepath, 
            sheet_name='Primary Diagnosis Summary',
            header=9
        )
        
        print(f"  Initial load: {len(df)} rows, {len(df.columns)} columns")
        
        # Remove Total row (first row after header)
        df = df.iloc[1:].copy()
        
        # Remove rows where all values are NaN
        df = df.dropna(how='all')
        
        # Remove columns that are entirely NaN
        df = df.dropna(axis=1, how='all')
        
        # Reset index
        df = df.reset_index(drop=True)
        
        # Add year label for tracking
        df['Year'] = year_label
        
        print(f"  After cleaning: {len(df)} rows")
        
        return df
    
    except Exception as e:
        print(f"  Error loading {year_label}: {e}")
        return None

# ==================== DATA PROCESSING ====================

def clean_and_merge_data(data_dict):
    """
    Clean and merge data from multiple years.
    
    Standardizes column names across years and extracts relevant fields:
    - Diagnosis description
    - Number of admissions (FAE)
    
    Args:
        data_dict: Dictionary mapping year labels to DataFrames
    
    Returns:
        Merged DataFrame with standardized columns
    """
    print("\nCleaning and merging data...")
    
    all_data = []
    
    for year, df in data_dict.items():
        if df is not None and len(df) > 0:
            cols = list(df.columns)
            
            # Find description column (usually second column)
            description_col = None
            for i, col in enumerate(cols):
                col_str = str(col).lower()
                if 'diagnosis' in col_str and 'code' not in col_str:
                    description_col = col
                    break
            
            if description_col is None and len(cols) >= 2:
                description_col = cols[1]
            
            # Find admissions column (FAE)
            admissions_col = None
            for col in cols:
                col_str = str(col).lower()
                if 'admission' in col_str or 'fae' in col_str:
                    if 'male' not in col_str and 'female' not in col_str:
                        admissions_col = col
                        break
            
            if admissions_col is None and len(cols) >= 4:
                admissions_col = cols[3]
            
            # Create standardized DataFrame
            if description_col is not None and admissions_col is not None:
                df_clean = pd.DataFrame({
                    'Description': df[description_col],
                    'Admissions': df[admissions_col],
                    'Year': year
                })
                
                # Convert admissions to numeric
                df_clean['Admissions'] = pd.to_numeric(
                    df_clean['Admissions'], 
                    errors='coerce'
                )
                
                # Remove invalid entries
                df_clean = df_clean.dropna(subset=['Admissions', 'Description'])
                df_clean = df_clean[df_clean['Admissions'] > 0]
                df_clean['Description'] = df_clean['Description'].str.strip()
                
                all_data.append(df_clean)
                print(f"  ✓ {year}: {len(df_clean)} valid records")
    
    if not all_data:
        raise ValueError("No valid data could be extracted!")
    
    # Merge all years
    merged_df = pd.concat(all_data, ignore_index=True)
    print(f"\n✓ Total records: {len(merged_df)}")
    
    return merged_df

def select_top_categories(df, top_n=20):
    """
    Select top N diagnosis categories by total admission volume.
    
    Args:
        df: DataFrame with merged data
        top_n: Number of top categories to select
    
    Returns:
        Filtered DataFrame and list of top category names
    """
    print(f"\nSelecting top {top_n} categories...")
    
    # Calculate total admissions per category
    category_totals = df.groupby('Description')['Admissions'].sum()
    category_totals = category_totals.sort_values(ascending=False)
    
    # Select top N
    top_categories = category_totals.head(top_n).index.tolist()
    
    print(f"\nTop {top_n} categories:")
    for i, cat in enumerate(top_categories[:5], 1):
        print(f"  {i}. {cat}: {category_totals[cat]:,.0f} admissions")
    
    # Filter data
    df_top = df[df['Description'].isin(top_categories)].copy()
    
    return df_top, top_categories

# ==================== VISUALIZATION ====================

def create_heatmap(df, top_categories, output_path='nhs_heatmap_final.png'):
    """
    Create heatmap visualization of hospital admissions.
    
    Args:
        df: DataFrame with filtered data
        top_categories: List of category names to display
        output_path: Path to save output image
    
    Returns:
        Pivot table used for visualization
    """
    print("\nCreating heatmap...")
    
    # Create pivot table
    pivot_data = df.pivot_table(
        values='Admissions',
        index='Description',
        columns='Year',
        aggfunc='sum',
        fill_value=0
    )
    
    # Sort by first year's values
    pivot_data = pivot_data.sort_values(pivot_data.columns[0], ascending=False)
    pivot_data = pivot_data.loc[top_categories]
    
    # Create figure
    fig, ax = plt.subplots(figsize=(16, 12))
    
    # Generate heatmap
    sns.heatmap(
        pivot_data,
        annot=False,
        fmt='.0f',
        cmap='YlOrRd',
        cbar_kws={'label': 'Number of Admissions'},
        linewidths=0.8,
        linecolor='white',
        ax=ax,
        robust=True
    )
    
    # Set titles and labels
    ax.set_title(
        'NHS Hospital Admissions: Impact of COVID-19 Lockdown (2019-2023)\n'
        'Top 20 Diagnosis Categories',
        fontsize=16,
        fontweight='bold',
        pad=20
    )
    ax.set_xlabel('Year', fontsize=13, fontweight='bold')
    ax.set_ylabel('Diagnosis Category', fontsize=13, fontweight='bold')
    
    # Format y-axis labels
    yticklabels = []
    for label in ax.get_yticklabels():
        text = label.get_text()
        if len(text) > 75:
            text = text[:72] + '...'
        yticklabels.append(text)
    
    ax.set_yticklabels(yticklabels, fontsize=10)
    ax.set_xticklabels(ax.get_xticklabels(), fontsize=11, rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    
    print(f"\n✓ Heatmap saved to: {output_path}")
    plt.show()
    
    return pivot_data

# ==================== MAIN EXECUTION ====================

def main():
    """
    Main execution function.
    """
    print("="*70)
    print("NHS Hospital Admissions Heatmap Visualization")
    print("Research Methods CW2")
    print("="*70)
    
    # Load data
    data_dict = {}
    data_dir = Path(DATA_DIR)
    
    for year_label, filename in YEARS.items():
        filepath = data_dir / filename
        if filepath.exists():
            df = load_year_data(filepath, year_label)
            if df is not None:
                data_dict[year_label] = df
        else:
            print(f" Warning: {filename} not found")
    
    if not data_dict:
        print("\n ERROR: No data files found!")
        return
    
    print(f"\n✓ Loaded {len(data_dict)} year(s) of data")
    
    # Process data
    merged_df = clean_and_merge_data(data_dict)
    df_top, top_categories = select_top_categories(merged_df, TOP_N)
    
    # Create visualization
    pivot_data = create_heatmap(df_top, top_categories)
    
    print("\n Visualization complete!")
    print("="*70)

if __name__ == "__main__":
    main()
