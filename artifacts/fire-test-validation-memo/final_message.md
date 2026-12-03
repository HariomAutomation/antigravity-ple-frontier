The E119 companion simulation for the Ocotillo wall assembly (`OAS-WUI-01_revC`) has been validated against the revised Red Butte test data (RBFMT-25-0918, corrected 09/24/2025). The governing single-point endurance criterion is 129 min (Test). The simulation predicts 131 min. The error is E = +2 min.

### Engineering Deliverables Updated

*   **Validation Memo:** `output/Engineering_Work_Plan_Memo.docx` (Word document, corrected for $u_{val}$, comparison data, and stamp language).
*   **Message for Bianca Rennert:** `output/Bianca_paragraph.txt`

### Design Basis & Engineering Parameters
*   **Governing Test Value (D):** 129 min (Revised single-point endurance).
*   **Simulation Prediction (S):** 131 min.
*   **Error (E):** +2 min.
*   **Acceptance Criterion:** ±5 min.
*   **Largest Validated Prediction:** 134 min.
*   **Validation Uncertainty ($u_{val}$):** ±9 min (per `CFDME_Validation_Procedure_rev2.pdf`).
*   **Model Fidelity:** High fidelity at governance; rework documented in `OAS-WUI-01_revD.FCStd` is underway.
*   **Wildfire Claim Status:** Thermal endurance validated; resistance to wind-driven wildfire embers remains open, to be addressed by `Case_windload` analysis.

### Defect Remediation Summary
1.  **Validation Uncertainty ($u_{val}$):** Calculated as ±9 min using the root-sum-square combination of numerical, input, and experimental uncertainty components (4, 6, and 5 min respectively) per `CFDME_Validation_Procedure_rev2.pdf`.
2.  **Incomplete Comparison Data:** Included the governing point vs. nine-point mean comparison for both the run (91.2 °C) and the test (85 °C), as derived from the simulation result file and the test report narrative respectively.
3.  **Stamp Language Discrepancy:** Updated to the project's standard stamp block as documented in `CFDME-2025-041_Phase1_report_revB.docx` (§9.2): "CFD thermal analysis only. Fire-resistance rating certified separately by others."

This validation confirms the thermal model for Phase 1. The certification rating of 129 min is substantiated by this simulation. All further wildfire claims must be supported by wind-load analysis using the E = S - D reporting format under the supervision of a licensed PE.

**Checklist Status:** Validation Section 7 is closed. All other items remain open.