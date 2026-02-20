# utils/llm_service.py

import os
import sys
# utils/llm_service.py

import os
from dotenv import load_dotenv
try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except Exception:
    # Some environments/packages expose a different name; fail gracefully
    try:
        import google_genai as genai
        GENAI_AVAILABLE = True
    except Exception:
        genai = None
        GENAI_AVAILABLE = False

# Load .env file
load_dotenv()

# Configure Gemini if available
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GENAI_AVAILABLE:
    if not GEMINI_API_KEY:
        # Allow server to run without API key; generate_llm_summary will handle it.
        GENAI_AVAILABLE = False
    else:
        try:
            genai.configure(api_key=GEMINI_API_KEY)
            model = genai.GenerativeModel("gemini-1.5-flash")
        except Exception:
            GENAI_AVAILABLE = False


def generate_llm_summary(
    drug: str,
    gene: str,
    phenotype: str,
    risk_label: str,
    severity: str
) -> dict:
    """
    Returns structured clinical and layman explanations.
    """

    prompt = f"""
You are a pharmacogenomics expert.

Patient Information:
Drug: {drug}
Gene: {gene}
Phenotype: {phenotype}
Risk Level: {risk_label}
Severity: {severity}

Generate two clearly separated sections:

CLINICAL EXPLANATION:
(Technical explanation for physicians including mechanism and CPIC logic.)

LAYMAN EXPLANATION:
(Simple explanation understandable by a non-medical patient.)

Be medically accurate and concise.
"""

    # If the SDK isn't available or configured, return programmatic summaries
    # derived from deterministic inputs so frontend shows useful text.
    if not GENAI_AVAILABLE:
        # Attempt to enable dynamically if an API key is present (no server restart needed)
        try:
            key = os.getenv("GEMINI_API_KEY")
            if key:
                try:
                    # Try to import/configure SDK at runtime
                    if genai is None:
                        try:
                            import google.generativeai as tmp_genai
                            gen = tmp_genai
                        except Exception:
                            import importlib
                            gen = importlib.import_module("google_genai")
                        # assign to module-level name
                        globals()["genai"] = gen

                    gen.configure(api_key=key)
                    globals()["model"] = gen.GenerativeModel("gemini-1.5-flash")
                    globals()["GENAI_AVAILABLE"] = True
                except Exception:
                    # If any step fails, fall back to deterministic summaries below
                    globals()["GENAI_AVAILABLE"] = False
        except Exception:
            pass

    # If still not available, return deterministic programmatic summaries
    if not GENAI_AVAILABLE:
        clinical = (
            f"{drug} — Phenotype: {phenotype}. Risk: {risk_label} (severity: {severity}). "
            "See clinical recommendation for management details."
        )
        layman = (
            f"For {drug}, this patient's genetic test indicates {phenotype}. "
            f"This implies {risk_label.lower()} risk; discuss medication choices with your clinician."
        )

        return {
            "clinical_summary": clinical,
            "layman_summary": layman
        }

    try:
        response = model.generate_content(prompt)

        if not response or not getattr(response, "text", None):
            raise ValueError("Empty response from Gemini")

        text = response.text.strip()

        # Split sections
        clinical_part = ""
        layman_part = ""

        if "LAYMAN EXPLANATION:" in text:
            parts = text.split("LAYMAN EXPLANATION:")
            clinical_part = parts[0].replace("CLINICAL EXPLANATION:", "").strip()
            layman_part = parts[1].strip()
        else:
            clinical_part = text
            layman_part = text

        return {
            "clinical_summary": clinical_part,
            "layman_summary": layman_part
        }

    except Exception as e:
        import traceback
        error_msg = f"{type(e).__name__}: {str(e)}"
        print(f"[LLM] ERROR: {error_msg}", file=sys.stderr, flush=True)
        print(f"[LLM] Traceback: {traceback.format_exc()}", file=sys.stderr, flush=True)
        return {
            "clinical_summary": "LLM generation failed.",
            "layman_summary": "Explanation unavailable."
        }
