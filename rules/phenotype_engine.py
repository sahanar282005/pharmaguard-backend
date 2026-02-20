RSID_TO_STAR = {
    # CYP2C19
    "rs4244285": "*2",
    "rs4986893": "*3",
    "rs12248560": "*17",

    # CYP2C9
    "rs1799853": "*2",
    "rs1057910": "*3",

    # CYP2D6
    "rs3892097": "*4",

    # SLCO1B1
    "rs4149056": "*5",

    # TPMT
    "rs1142345": "*3A",

    # DPYD
    "rs3918290": "*2A",
}


# Supported Genes
SUPPORTED_GENES = {
    "CYP2D6",
    "CYP2C19",
    "CYP2C9",
    "SLCO1B1",
    "TPMT",
    "DPYD"
}

# Minimal Diplotype → Phenotype Tables
PHENOTYPE_TABLE = {

    "CYP2D6": {
        "*1/*1": "NM",
        "*1/*4": "IM",
        "*4/*4": "PM",
        "*1/*2": "NM",
        "*2/*2": "NM"
    },

    "CYP2C19": {
        "*1/*1": "NM",
        "*1/*2": "IM",
        "*2/*2": "PM",
        "*1/*17": "RM",
        "*17/*17": "URM"
    },

    "CYP2C9": {
        "*1/*1": "NM",
        "*1/*2": "IM",
        "*1/*3": "IM",
        "*2/*2": "IM",
        "*2/*3": "IM",
        "*3/*3": "PM"
    },

    "SLCO1B1": {
        "*1/*1": "NM",
        "*1/*5": "IM",
        "*5/*5": "PM"
    },

    "TPMT": {
        "*1/*1": "NM",
        "*1/*3A": "IM",
        "*3A/*3A": "PM"
    },

    "DPYD": {
        "*1/*1": "NM",
        "*1/*2A": "IM",
        "*2A/*2A": "PM"
    }
}
from typing import List


def infer_diplotype(star_list: List[str]) -> str:
    """
    Converts STAR allele list into diplotype string.
    Deterministic. Conservative. Minimal.
    """

    # Missing or empty
    if not star_list:
        return "Unknown"

    # Remove None or empty strings
    star_list = [s for s in star_list if s]

    if len(star_list) == 0:
        return "Unknown"

    # Only one STAR → assume homozygous
    if len(star_list) == 1:
        return f"{star_list[0]}/{star_list[0]}"

    # Two or more STAR alleles
    # Sort alphabetically
    sorted_stars = sorted(star_list)

    # Take first two
    return f"{sorted_stars[0]}/{sorted_stars[1]}"
def determine_phenotype(gene: str, diplotype: str) -> str:
    """
    Returns phenotype for given gene + diplotype.
    Deterministic. No guessing.
    """

    # Unsupported gene
    if gene not in SUPPORTED_GENES:
        return "Unknown"

    # Unknown diplotype
    if diplotype == "Unknown":
        return "Unknown"

    gene_table = PHENOTYPE_TABLE.get(gene, {})
    # 1) Exact match
    if diplotype in gene_table:
        return gene_table[diplotype]

    # 2) Try swapped allele order (a/b vs b/a)
    if "/" in diplotype:
        a, b = diplotype.split("/")
        swapped = f"{b}/{a}"
        if swapped in gene_table:
            return gene_table[swapped]

    # 3) Common heuristic fallbacks for heterozygotes
    alleles = set(diplotype.split("/"))

    if gene == "CYP2C19":
        # *17 paired with a loss-of-function (*2 or *3) is commonly considered IM
        if ("*17" in alleles) and ("*2" in alleles or "*3" in alleles):
            return "IM"

    if gene == "CYP2C9":
        # combinations of *2 and *3 often result in intermediate metabolism
        if ("*2" in alleles and "*3" in alleles) or ("*1" in alleles and ("*2" in alleles or "*3" in alleles)):
            return "IM"

    if gene == "SLCO1B1":
        # heterozygous *1/*5 -> IM
        if ("*1" in alleles and "*5" in alleles):
            return "IM"

    # 4) If nothing matches, return Unknown
    return "Unknown"

