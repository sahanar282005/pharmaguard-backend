# main.py
from dotenv import load_dotenv
import os

load_dotenv()

from rules.risk_engine import (
    DRUG_GENE_MAP,
    map_phenotype_to_risk,
    get_clinical_recommendation
)
from utils.llm_service import generate_llm_summary

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone
import uuid

from models.schema import PharmaGuardResponse
from parser.vcf_parser import parse_vcf, InvalidVCFFormat, MissingHeaderError
from rules.phenotype_engine import (
    infer_diplotype,
    determine_phenotype,
    RSID_TO_STAR
)
from rules.risk_engine import DRUG_GENE_MAP, map_phenotype_to_risk
# main.py
from dotenv import load_dotenv
import os

load_dotenv()

from rules.risk_engine import (
    DRUG_GENE_MAP,
    map_phenotype_to_risk,
    get_clinical_recommendation
)
from utils.llm_service import generate_llm_summary

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from datetime import datetime, timezone
import uuid

from models.schema import PharmaGuardResponse
from parser.vcf_parser import parse_vcf, InvalidVCFFormat, MissingHeaderError
from rules.phenotype_engine import (
    infer_diplotype,
    determine_phenotype,
    RSID_TO_STAR
)
from rules.risk_engine import DRUG_GENE_MAP, map_phenotype_to_risk

app = FastAPI(title="PharmaGuard Backend")

# Development CORS - allow frontend to call backend locally
app.add_middleware(
    CORSMiddleware,
    # During local development allow all origins to avoid CORS issues. Restrict in production.
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB


@app.post("/analyze")
async def analyze_vcf(
    file: UploadFile = File(...),
    drug: str = Form(...)
):
    try:
        # --------------------------------
        # 1️⃣ File Validation
        # --------------------------------
        contents = await file.read()

        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File exceeds 5MB limit.")

        file_content = contents.decode("utf-8")

        # --------------------------------
        # 2️⃣ Parse VCF
        # --------------------------------
        variants = parse_vcf(file_content)

        drug = drug.upper()

        if drug not in DRUG_GENE_MAP:
            raise HTTPException(status_code=400, detail="Unsupported drug.")

        target_gene = DRUG_GENE_MAP[drug]

        # --------------------------------
        # 3️⃣ STAR Extraction Logic
        # --------------------------------
        star_list = []
        has_any_star_tag = False
        rsid_fallback_used = False

        for v in variants:
            if v.get("gene") == target_gene:

                # Priority 1 → STAR tag
                if v.get("star"):
                    star_list.append(v["star"])
                    has_any_star_tag = True

                # Priority 2 → RSID fallback
                elif v.get("rsid") in RSID_TO_STAR:
                    mapped_star = RSID_TO_STAR[v["rsid"]]
                    star_list.append(mapped_star)
                    # Update the variant record to reflect the STAR allele derived from rsid
                    v["star"] = mapped_star
                    rsid_fallback_used = True

        # --------------------------------
        # --------------------------------
        # 4️⃣ Phenotype + Risk Determination
        # --------------------------------

        if not star_list:
            diplotype = "Unknown"
            phenotype = "Unknown"
            risk_label = "Unknown"
            severity = "low"
            confidence_score = 0.4
        else:
            diplotype = infer_diplotype(star_list)
            phenotype = determine_phenotype(target_gene, diplotype)

            if phenotype == "Unknown":
                risk_label = "Unknown"
                severity = "low"
                confidence_score = 0.4
            else:
                risk_label, severity = map_phenotype_to_risk(drug, phenotype)
                confidence_score = 0.9

        # Always derive clinical recommendation and LLM explanation via your Python logic
        clinical_note = get_clinical_recommendation(drug, phenotype)
        llm_text = generate_llm_summary(
            drug,
            target_gene,
            phenotype,
            risk_label,
            severity
        )

        # --------------------------------
        # 5️⃣ Final JSON Response
        # --------------------------------
        response = {
            "patient_id": f"PATIENT_{uuid.uuid4().hex[:8].upper()}",
            "drug": drug,
            "timestamp": datetime.now(timezone.utc).isoformat(),

            "risk_assessment": {
                "risk_label": risk_label,
                "confidence_score": confidence_score,
                "severity": severity
            },

            "pharmacogenomic_profile": {
                "primary_gene": target_gene,
                "diplotype": diplotype,
                "phenotype": phenotype,
                "detected_variants": variants
            },

            "clinical_recommendation": {
                "note": clinical_note
            },

            "llm_generated_explanation": llm_text,

            "quality_metrics": {
                "vcf_parsing_success": True,
                "recognized_gene": any(v.get("gene") == target_gene for v in variants),
                # Consider STAR support true if we have any STAR alleles (including RSID fallback)
                "star_allele_supported": bool(star_list),
                "cpic_rule_applied": risk_label != "Unknown",
                "rsid_fallback_used": (not has_any_star_tag and bool(star_list))
            }
        }

        return PharmaGuardResponse(**response)

    except InvalidVCFFormat as e:
        raise HTTPException(status_code=400, detail=str(e))

    except MissingHeaderError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")
