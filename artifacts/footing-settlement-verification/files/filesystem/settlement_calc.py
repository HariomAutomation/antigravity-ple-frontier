import numpy as np

# Given Parameters
H_ft = 18.0
H_in = H_ft * 12.0
e0 = 0.92
sigma_prime_0 = 1850.0  # psf
sigma_prime_p = 1900.0  # psf
delta_sigma = 900.0     # psf
Cc = 0.28
Cr = 0.045

# Formula:
# S_c = (Cr / (1 + e0)) * H * log10(sigma_prime_p / sigma_prime_0) + 
#       (Cc / (1 + e0)) * H * log10((sigma_prime_0 + delta_sigma) / sigma_prime_p)

# Part 1: Recompression (OCR range)
# Assuming log10 for base-10
S_c_recomp = (Cr / (1 + e0)) * H_in * np.log10(sigma_prime_p / sigma_prime_0)

# Part 2: Virgin Compression
sigma_final = sigma_prime_0 + delta_sigma
S_c_virgin = (Cc / (1 + e0)) * H_in * np.log10(sigma_final / sigma_prime_p)

S_c_total_in = S_c_recomp + S_c_virgin

print(f"Settlement (Recomp): {S_c_recomp:.4f} inches")
print(f"Settlement (Virgin): {S_c_virgin:.4f} inches")
print(f"Total Consolidation Settlement: {S_c_total_in:.4f} inches")
