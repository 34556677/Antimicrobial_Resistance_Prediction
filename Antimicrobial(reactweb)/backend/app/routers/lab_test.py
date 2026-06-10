from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi import UploadFile, File, HTTPException
import csv
import io
from app.database.session import get_db
from app.models.lab_test import LabTest
from app.schemas.lab_test import ManualTestCreate, LabTestOut
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/lab/tests", tags=["Lab Tests"])

@router.post("/manual", response_model=LabTestOut)
def create_manual_test(
    data: ManualTestCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    test = LabTest(
        technician_id=current_user.id,
        **data.dict(),
        source_type="manual"
    )
    db.add(test)
    db.commit()
    db.refresh(test)
    return test


@router.get("/{test_id}", response_model=LabTestOut)
def get_test(test_id: int, db: Session = Depends(get_db)):
    return db.query(LabTest).filter(LabTest.id == test_id).first()

@router.post("/upload")
def upload_lab_test_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV allowed")

    content = file.file.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(content))

    rows = list(reader)
    if len(rows) != 1:
        raise HTTPException(
            status_code=400,
            detail="Upload exactly ONE row per test"
        )

    row = rows[0]

    test = LabTest(
    technician_id=current_user.id,

    # Numeric
    measurement_value=float(row["Measurement Value"]),
    size=int(row["Size"]),
    gc_content=float(row["GC Content"]),
    collection_year=int(row["Collection Year"]),
    testing_standard_year=int(row["Testing Standard Year"])
    if row["Testing Standard Year"] else None,

    # Categorical
    taxon_id=row["Taxon ID"],
    genome_id=row["Genome ID"],
    measurement=row["Measurement"],
    measurement_unit=row["Measurement Unit"],
    testing_standard=row["Testing Standard"],
    evidence=row["Evidence"],
    ncbi_taxon_id=row["NCBI Taxon ID"],
    isolation_source=row["Isolation Source"],
    season=row.get("Season"),
    isolation_country=row["Isolation Country"],
    host_name=row["Host Name"],
    host_health=row.get("Host Health"),
    feature_type=row["Feature Type"],
    plfams=row["PATRIC genus-specific families (PLfams)"],
    pgfams=row["PATRIC cross-genus families (PGfams)"],
    product=row["Product"],
    go_term=row.get("GO"),

    source_type="upload"
)


    db.add(test)
    db.commit()
    db.refresh(test)

    return {"test_id": test.id}