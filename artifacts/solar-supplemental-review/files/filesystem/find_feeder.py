import pandas as pd

# Load the Excel file
df = pd.read_excel('/filesystem/Queue/2025-07-14_Active_Queue_Report.xlsx', sheet_name='Active Queue')

# Find all unique feeders
feeders = df['Feeder'].unique()
print(feeders)

# Check if ALN-214 is there
if 'ALN-214' in feeders:
    print("ALN-214 found!")
else:
    print("ALN-214 not found.")
