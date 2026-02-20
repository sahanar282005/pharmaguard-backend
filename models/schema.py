from pydantic import BaseModel
from pydantic import BaseModel
from typing import List, Optional


class Variant(BaseModel):
    chrom: str
    position: str
    rsid: str
    gene: Optional[str]
    star: Optional[str]


class RiskAssessment(BaseModel):
    risk_label: str
    confidence_score: float
    severity: str


class PharmacogenomicProfile(BaseModel):
    primary_gene: str
    diplotype: str
    phenotype: str
    detected_variants: List[Variant]


class ClinicalRecommendation(BaseModel):
    note: str



class LLMExplanation(BaseModel):
    clinical_summary: str
    layman_summary: str



class QualityMetrics(BaseModel):
    vcf_parsing_success: bool
    recognized_gene: bool
    star_allele_supported: bool
    cpic_rule_applied: bool
    rsid_fallback_used: bool


class PharmaGuardResponse(BaseModel):
    patient_id: str
    drug: str
    timestamp: str
    risk_assessment: RiskAssessment
    pharmacogenomic_profile: PharmacogenomicProfile
    clinical_recommendation: ClinicalRecommendation
    llm_generated_explanation: LLMExplanation
    quality_metrics: QualityMetrics
