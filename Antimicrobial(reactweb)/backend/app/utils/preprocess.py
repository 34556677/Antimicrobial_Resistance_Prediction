import pandas as pd
from app.utils.encoders import get_encoders

FEATURE_ORDER = [
    "Measurement Value",
    "Size",
    "GC Content",
    "Collection Year",
    "Testing Standard Year",
    "Measurement",
    "Measurement Unit",
    "Testing Standard",
    "Evidence",
    "NCBI Taxon ID",
    "Isolation Source",
    "Season",
    "Isolation Country",
    "Host Name",
    "Host Health",
    "Feature Type",
    "PATRIC genus-specific families (PLfams)",
    "PATRIC cross-genus families (PGfams)",
    "Product",
    "GO"
]

def preprocess_manual_input(data: dict):
    encoders = get_encoders()

    row = {
        "Measurement Value": data["measurement_value"],
        "Size": data["size"],
        "GC Content": data["gc_content"],
        "Collection Year": data["collection_year"],
        "Testing Standard Year": data["testing_standard_year"],
        "Measurement": data["measurement"],
        "Measurement Unit": data["measurement_unit"],
        "Testing Standard": data["testing_standard"],
        "Evidence": data["evidence"],
        "NCBI Taxon ID": data["ncbi_taxon_id"],
        "Isolation Source": data["isolation_source"],
        "Season": data["season"],
        "Isolation Country": data["isolation_country"],
        "Host Name": data["host_name"],
        "Host Health": data["host_health"],
        "Feature Type": data["feature_type"],
        "PATRIC genus-specific families (PLfams)": data["plfams"],
        "PATRIC cross-genus families (PGfams)": data["pgfams"],
        "Product": data["product"],
        "GO": data["go"],
    }

    df = pd.DataFrame([row])

    for col, le in encoders.items():
        if col in df.columns:
            df[col] = le.transform(df[col].astype(str))

    return df[FEATURE_ORDER]
