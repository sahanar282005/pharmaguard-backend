# parser/vcf_parser.py

class InvalidVCFFormat(Exception):
    pass


class MissingHeaderError(Exception):
    pass


def parse_vcf(file_content: str) -> list:
    """
    Parses a VCF v4.2 file content and extracts variant information.
    Returns a list of variant dictionaries.
    """

    if not file_content:
        raise InvalidVCFFormat("Empty VCF file.")

    lines = file_content.strip().split("\n")

    # ------------------------------------
    # 1️⃣ Validate fileformat header
    # ------------------------------------
    if not any(line.startswith("##fileformat=VCFv4.2") for line in lines):
        raise InvalidVCFFormat("VCF fileformat header missing or invalid.")

    # ------------------------------------
    # 2️⃣ Validate #CHROM header
    # ------------------------------------
    if not any(line.startswith("#CHROM") for line in lines):
        raise MissingHeaderError("#CHROM header line missing.")

    variants = []

    # ------------------------------------
    # 3️⃣ Parse variant lines
    # ------------------------------------
    for line in lines:

        # Skip metadata
        if line.startswith("##"):
            continue

        # Skip column header
        if line.startswith("#CHROM"):
            continue

        columns = line.strip().split("\t")

        # Must have at least 8 columns (VCF spec)
        if len(columns) < 8:
            continue

        chrom = columns[0].strip()
        position = columns[1].strip()

        # Normalize rsID
        raw_rsid = columns[2].strip()
        rsid = raw_rsid.lower() if raw_rsid and raw_rsid != "." else None

        info_field = columns[7].strip()

        gene = None
        star = None

        # ------------------------------------
        # 4️⃣ Parse INFO field
        # ------------------------------------
        info_parts = info_field.split(";")

        for part in info_parts:
            if "=" in part:
                key, value = part.split("=", 1)
                key = key.strip()
                value = value.strip()

                if key == "GENE":
                    gene = value

                elif key == "STAR":
                    star = value

        variants.append({
            "chrom": chrom,
            "position": position,
            "rsid": rsid,   # normalized lowercase
            "gene": gene,
            "star": star
        })

    return variants
