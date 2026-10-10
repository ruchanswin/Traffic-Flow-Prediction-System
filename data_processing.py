import pandas as pd
from datetime import datetime
import os
import re

filename = os.path.join('data/Data_2006/scats_data', 'Scats Data October 2006.csv')
window_size=5

# Read the CSV file with header
raw_data = pd.read_csv(filename, header=0)

# Extract the list of time columns (V00, V01, ...)
time_list = [col for col in raw_data.columns if re.match(r'^V\d{2}$', col)]

# Initialize lists for each parameter
timestamps = []
scats_numbers = []
locations = []
traffic_flows = []

# Loop through all data rows
for row in range(len(raw_data)):
    scat_no = raw_data.iloc[row, 0]
    location = raw_data.iloc[row, 1]
    date = pd.to_datetime(str(raw_data.iloc[row, 9]), format='%d/%m/%Y').date()  # Date only with specified format

    # Loop through all time intervals and collect data
    for time in time_list:
        # Extract hour/minute from Vxx
        interval_idx = int(time[1:])
        # Each interval is 15 minutes, starting from 00:00
        hour = (interval_idx * 15) // 60
        minute = (interval_idx * 15) % 60
        timestamp = datetime.combine(date, datetime.min.time()).replace(hour=hour, minute=minute)
        timestamps.append(timestamp)
        scats_numbers.append(scat_no)
        locations.append(location)
        traffic_flows.append(raw_data.at[row, time])

# Create the final processed DataFrame
processed_data = pd.DataFrame({
    'Timestamp': timestamps,
    'Flow': traffic_flows,
    'location': locations
})
processed_data.to_csv('./data/Data_2006/final_data/processed_data.csv', index=False)