import pandas as pd
import os
import glob

# List of SCATS sites to keep
VALID_SCATS_SITES = [
    970, 2000, 2200, 2820, 2825, 2827, 2846, 3001, 3002, 3120, 3122, 3126, 3127,
    3180, 3662, 3682, 3685, 3804, 3812, 4030, 4032, 4034, 4035, 4040, 4043, 4051,
    4057, 4063, 4262, 4263, 4264, 4266, 4270, 4272, 4273, 4321, 4324, 4335, 4812, 4821
]

def convert_v_columns_to_timestamps(df):
    # Identify flow columns (V00 to V95)
    value_vars = [col for col in df.columns if col.startswith("V")]
    
    # Melt the dataframe to long format
    melted_df = pd.melt(
        df,
        id_vars=['NB_SCATS_SITE', 'QT_INTERVAL_COUNT'],
        value_vars=value_vars,
        var_name="Interval",
        value_name="Value"
    )
    
    # Extract interval number from 'Vxx' format and convert to integer
    melted_df["Interval_Number"] = pd.to_numeric(
        melted_df["Interval"].str.extract(r"V(\d+)")[0]
    )
    
    # Convert QT_INTERVAL_COUNT to datetime if it's not already
    melted_df["QT_INTERVAL_COUNT"] = pd.to_datetime(melted_df["QT_INTERVAL_COUNT"])
    
    # Compute the correct time offset for each interval (V00 = 00:00)
    melted_df["Time"] = pd.to_timedelta(melted_df["Interval_Number"] * 15, unit='min')
    
    # Add the time to the date to form full datetime
    melted_df["Timestamp"] = melted_df["QT_INTERVAL_COUNT"] + melted_df["Time"]
    
    # Drop the now redundant columns
    melted_df = melted_df.drop(columns=["Interval_Number", "Interval", "Time"])
    
    # Group by SCATS site and timestamp, then sum the values
    melted_df = melted_df.groupby(['NB_SCATS_SITE', 'Timestamp'])['Value'].sum().reset_index()
    
    # Sort by SCATS site and timestamp
    melted_df = melted_df.sort_values(['NB_SCATS_SITE', 'Timestamp'])
    
    return melted_df

def process_scats_data(input_file, output_file=None):
    # Read the CSV file
    df = pd.read_csv(input_file)
    
    # Filter for valid SCATS sites
    df = df[df['NB_SCATS_SITE'].isin(VALID_SCATS_SITES)]
    
    if len(df) == 0:
        print("Warning: No data found for the specified SCATS sites!")
        return None
    
    # Convert V columns to timestamps
    processed_df = convert_v_columns_to_timestamps(df)
    
    return processed_df

def process_and_combine_files(base_dir="./data/Data_2024/traffic_data"):
    all_processed_data = []
    
    # Process each month
    for month in range(1, 13):
        month_dir = os.path.join(base_dir, str(month))
        if not os.path.exists(month_dir):
            print(f"Warning: Directory {month_dir} does not exist!")
            continue
        
        # Get all VSDATA files for the month
        pattern = os.path.join(month_dir, "VSDATA_*.csv")
        files = glob.glob(pattern)
        
        if not files:
            print(f"Warning: No files found in {month_dir}!")
            continue
        
        print(f"\nProcessing {len(files)} files in month {month}...")
        
        # Process each file
        for file in files:
            print(f"Processing {os.path.basename(file)}...")
            processed_df = process_scats_data(file)
            if processed_df is not None:
                all_processed_data.append(processed_df)
    
    if not all_processed_data:
        print("Error: No data was processed!")
        return None
    
    # Combine all processed data
    print("\nCombining all processed data...")
    combined_df = pd.concat(all_processed_data, ignore_index=True)
    
    # Sort by SCATS site and timestamp
    combined_df = combined_df.sort_values(['NB_SCATS_SITE', 'Timestamp'])
    
    # Save combined data
    output_file = os.path.join("data/Data_2024/final_data_research", "combined_processed_data.csv")
    combined_df.to_csv(output_file, index=False)
    print(f"Combined data saved to {output_file}")
    
    return combined_df

def merge_scats_with_metadata(scats_cleaned_path, site_metadata_path, output_path):
    # Load the cleaned SCATS data
    scats_cleaned = pd.read_csv(scats_cleaned_path)

    # Load the SCATS site metadata
    site_metadata_csv = pd.read_csv(site_metadata_path)

    # Merge the two datasets on Site ID
    merged_df = pd.merge(
        left=scats_cleaned,
        right=site_metadata_csv,
        how="left",  # Use left join to retain all traffic data
        left_on="NB_SCATS_SITE",  # Column in the cleaned SCATS data
        right_on="Site Number",  # Column in the metadata file
    )

    # Select and rename columns
    merged_df = merged_df[["Timestamp", "NB_SCATS_SITE", "Location Description", "Value"]]
    merged_df = merged_df.rename(columns={
        "Location Description": "location",
        "Timestamp": "timestamp",
        "Value": "traffic_flow",
        "NB_SCATS_SITE": "scats_number"
    })

    # Export the merged dataset
    merged_df.to_csv(output_path, index=False)
    return merged_df

if __name__ == "__main__":
    # Process and combine all files
    combined_df = process_and_combine_files()
    if combined_df is not None:
        print("\nData processing completed!")
        print(f"Total processed data shape: {combined_df.shape}")
        print("\nFirst few rows of processed data:")
        print(combined_df.head())
        print("\nDate range in processed data:")
        print(f"From: {combined_df['Timestamp'].min()}")
        print(f"To: {combined_df['Timestamp'].max()}")
        
        # Merge with site metadata
        print("\nMerging with site metadata...")
        merged_df = merge_scats_with_metadata(
            scats_cleaned_path="./data/Data_2024/final_data_research/combined_processed_data.csv",
            site_metadata_path="./data/Data_2006/scats_data/SCATSSiteListingSpreadsheet_VicRoads.csv",
            output_path="./data/Data_2024/final_data_research/merged_scats_data_2024.csv"
        )
        print("Merged data saved successfully!")
