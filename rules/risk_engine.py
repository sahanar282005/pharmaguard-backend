DRUG_GENE_MAP = {
    "CODEINE": "CYP2D6",
    "CLOPIDOGREL": "CYP2C19",
    "WARFARIN": "CYP2C9",
    "SIMVASTATIN": "SLCO1B1",
    "AZATHIOPRINE": "TPMT",
    "FLUOROURACIL": "DPYD"
}


def map_phenotype_to_risk(drug: str, phenotype: str):
    drug = drug.upper()

    if phenotype == "Unknown":
        return "Unknown", "low"

    if drug == "CODEINE":
        if phenotype == "PM":
            return "Ineffective", "moderate"
        if phenotype == "URM":
            return "Toxic", "high"
        return "Safe", "none"

    if drug == "CLOPIDOGREL":
        if phenotype == "PM":
            return "Ineffective", "high"
        if phenotype == "IM":
            return "Adjust Dosage", "moderate"
        return "Safe", "none"

    if drug == "WARFARIN":
        if phenotype in ["IM", "PM"]:
            return "Adjust Dosage", "moderate"
        return "Safe", "none"

    if drug == "SIMVASTATIN":
        if phenotype in ["IM", "PM"]:
            return "Toxic", "moderate"
        return "Safe", "none"

    if drug == "AZATHIOPRINE":
        if phenotype == "PM":
            return "Toxic", "high"
        if phenotype == "IM":
            return "Adjust Dosage", "moderate"
        return "Safe", "none"

    if drug == "FLUOROURACIL":
        if phenotype == "PM":
            return "Toxic", "critical"
        if phenotype == "IM":
            return "Adjust Dosage", "high"
        return "Safe", "none"

    return "Unknown", "low"
# Clinical recommendation mapping (deterministic, CPIC-aligned style)
CLINICAL_RECOMMENDATIONS = {

    "CLOPIDOGREL": {
        "PM": "Use alternative antiplatelet therapy (e.g., prasugrel or ticagrelor).",
        "IM": "Consider alternative therapy or monitor clinical response.",
        "NM": "Standard dosing recommended.",
        "RM": "Standard dosing recommended.",
        "URM": "Standard dosing recommended."
    },

    "WARFARIN": {
        "PM": "Reduce starting dose and monitor INR closely.",
        "IM": "Consider lower initial dose and monitor INR.",
        "NM": "Standard dosing with INR monitoring.",
    },

    "CODEINE": {
        "PM": "Avoid codeine due to reduced analgesic efficacy.",
        "IM": "Use caution; reduced effect possible.",
        "NM": "Standard dosing recommended.",
        "URM": "Avoid due to risk of toxicity.",
    }
}
def get_clinical_recommendation(drug: str, phenotype: str) -> str:
    drug = drug.upper()

    if drug not in CLINICAL_RECOMMENDATIONS:
        return "No specific recommendation available."

    return CLINICAL_RECOMMENDATIONS[drug].get(
        phenotype,
        "No specific recommendation available."
    )
