
import numpy as np

# Data from DSR_Ph3_Improvement_Plans_C1-C9.pdf (Sheet C-9)
WSE_100yr = 2857.91 # ft
Top_Berm = 2859.20 # ft
Crest_Elev = 2858.50 # ft
Weir_Length = 20.0 # ft
Weir_Width = 6.0 # ft

# Calculations
Freeboard_Berm = Top_Berm - WSE_100yr
Freeboard_Spillway = Crest_Elev - WSE_100yr

print(f"Berm Freeboard (100yr): {Freeboard_Berm:.2f} ft")
print(f"Spillway Crest Freeboard (100yr): {Freeboard_Spillway:.2f} ft")

# For the emergency spillway, we need to check if it has the capacity for the 
# overflow. The requirement is to pass the "design peak flow".
# Assuming the design storm is the 100-year, 24-hour storm.

# Using standard weir equation: Q = C * L * H^(3/2)
# Broad-crested weir C is typically ~2.6-3.0 (in US customary units)
C = 2.8 
# H is the head over the crest. 
# The spillway needs to handle the overflow when WSE > Crest_Elev
# If we have a storm that exceeds the 100-yr, the WSE will rise to Top_Berm (or near it).
# Max H = Top_Berm - Crest_Elev - safety_factor?
# Actually, the spillway should be designed to pass the peak inflow if the outlet structure is clogged,
# or for a storm that exceeds the 100-yr capacity.
# Let's assume the spillway is designed to pass the peak inflow (Q_in_100yr).

# Get Q_in_100yr from Master Study? (Not directly in the PDFs I read).
# Let's estimate from the basin data.
# Basin capacity at 100yr WSE is 6.4 ac-ft.

# Let's use a standard assumption for emergency spillway:
# It should be able to pass the 100-yr peak inflow at a head H <= Top_Berm - Crest_Elev - 0.5ft (for freeboard)
Max_H = (Top_Berm - Crest_Elev) - 0.5 
Capacity = C * Weir_Length * (Max_H ** 1.5)

print(f"Spillway Capacity at {Max_H:.2f} ft head: {Capacity:.2f} cfs")

# Riprap Sizing (Isbash or similar criteria)
# Velocity = Q / Area
# A = Weir_Length * Max_H
Velocity = Capacity / (Weir_Length * Max_H)
print(f"Velocity: {Velocity:.2f} fps")

# D50 (approximate formula: D50 = 0.692 * V^2 / (2 * g)) - simplistic
g = 32.2
D50_ft = (Velocity**2) / (2 * g)
D50_in = D50_ft * 12
print(f"Estimated D50: {D50_in:.2f} inches")
