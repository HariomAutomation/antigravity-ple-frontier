The phased data-center campus design (`p6_002`) has been revised to address the GFA/footprint and noise/screening gaps identified in the audit.

### Changes Implemented
1.  **GFA and Footprint Compliance**:
    *   To satisfy the requirement for a minimum footprint of 4,500 m² and a gross floor area of at least 7,200 m², the data halls (`DH_P1` and `DH_P2`) have been designed with a footprint of 4,500 m² and two storeys each, resulting in a GFA of 9,000 m².
    *   The `DCD_Layout` property set and `IfcBuildingStorey` entities have been updated to reflect this 2-storey configuration and the corresponding GFA, ensuring consistency across the model.
2.  **Noise and Visual Screening**:
    *   The landscape berm (`BRM`) has been relocated to a position directly between the generator yard (`GEN`) and the residential receptor `R2`.
    *   The new position ([200, 10] to [240, 20]) provides effective visual screening and acoustic attenuation, intercepting the line of sight from the generator to the receptor.

### Verification
*   **Compliance**: The design adheres to all 17 binding requirements.
    *   **Footprint**: Aggregate footprint remains within the 15.1% limit.
    *   **Wetland Buffers**: Roads maintain the required 8m buffer from wetlands.
    *   **Phasing**: Both phases independently meet all requirements.
    *   **Access/Networks**: Continuous road and power networks remain compliant.

The model (`submission/model.ifc`) has been regenerated, validated for structural IFC requirements, and is ready for submission.