import pandas as pd

# Load the Excel file, skipping the header lines
df = pd.read_excel('/filesystem/Studies/ALN-214_AMI_Interval_Load_Export.xlsx', header=3)
# 'Feeder Load (kW)' is the second column
min_load = df['Feeder Load (kW)'].min()
print(f"Minimum load: {min_load} kW")
