# routers/report.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.report import Report
from app.schemas.report import ReportResponse
from fastapi.responses import FileResponse
import os

from app.schemas.report import BacterialData
from app.models.lab_test import LabTest
from app.models.prediction import Prediction

# ReportLab PDF tools
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

router = APIRouter(prefix="/api/lab", tags=["Lab Reports"])


@router.post("/reports/generate", response_model=ReportResponse)
def generate_report(data: BacterialData, test_id: str = None, db: Session = Depends(get_db)):

    static_sample = {
        "taxon_id": "106654",
        "genome_id": "106654.148",
        "collection_year": "2016",
        "isolation_country": "USA",
        "host_name": "Human, Homo sapiens",
        "gc_content": "38.74158",
        "isolation_source": "blood",
        "antibiotics": [ab.dict() for ab in data.antibiotics]
    }

    new_report = Report(
        bacterial_data=static_sample,
        test_id=test_id
    )

    db.add(new_report)
    db.commit()
    db.refresh(new_report)

    # ✅ CREATE PDF
    os.makedirs("reports", exist_ok=True)

    file_path = f"reports/report_{new_report.id}.pdf"

    styles = getSampleStyleSheet()
    elements = []

    # Title
    elements.append(Paragraph("AMR Prediction Report", styles["Title"]))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("Antimicrobial Susceptibility Analysis", styles["Normal"]))
    elements.append(Spacer(1, 20))

    # Report Info
    report_info = [
        ["Report ID", f"AMR-{new_report.id}"],
        ["Test ID", test_id if test_id else "-"]
    ]

    info_table = Table(report_info, colWidths=[200, 300])
    info_table.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 1, colors.grey),
        ("BACKGROUND", (0,0), (0,-1), colors.lightgrey)
    ]))

    elements.append(info_table)
    elements.append(Spacer(1, 20))

    # Sample Details
    sample_data = [
        ["Taxon ID", static_sample["taxon_id"]],
        ["Genome ID", static_sample["genome_id"]],
        ["Collection Year", static_sample["collection_year"]],
        ["Isolation Country", static_sample["isolation_country"]],
        ["Host Name", static_sample["host_name"]],
        ["GC Content", static_sample["gc_content"]],
        ["Isolation Source", static_sample["isolation_source"]],
    ]

    elements.append(Paragraph("Sample Details", styles["Heading2"]))

    sample_table = Table(sample_data, colWidths=[200, 300])
    sample_table.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 1, colors.grey),
        ("BACKGROUND", (0,0), (0,-1), colors.lightgrey)
    ]))

    elements.append(sample_table)
    elements.append(Spacer(1, 20))

    # Antibiotic Table
    antibiotic_rows = [["Antibiotic", "Result", "Probability"]]

    for ab in static_sample["antibiotics"]:
        antibiotic_rows.append([
            ab["name"],
            ab["result"],
            f"{ab['probability']}%"
        ])

    elements.append(Paragraph("Antibiotic Analysis", styles["Heading2"]))

    antibiotic_table = Table(antibiotic_rows, colWidths=[200,150,150])
    antibiotic_table.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 1, colors.grey),
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey)
    ]))

    elements.append(antibiotic_table)
    elements.append(Spacer(1, 20))

    # Interpretation
    elements.append(Paragraph("Interpretation", styles["Heading2"]))
    elements.append(Paragraph(
        "The analyzed bacterial isolate shows resistance profile based on computational analysis. "
        "Susceptible antibiotics are more likely to be effective. Intermediate results may require "
        "dosage adjustment. Laboratory confirmation is recommended.",
        styles["Normal"]
    ))
    elements.append(Spacer(1, 20))

    # Disclaimer
    elements.append(Paragraph("Disclaimer", styles["Heading2"]))
    elements.append(Paragraph(
        "This report is generated using computational AMR prediction models. "
        "Results are intended for research and surveillance purposes only. "
        "Laboratory confirmation is recommended before therapeutic decisions.",
        styles["Normal"]
    ))

    doc = SimpleDocTemplate(file_path, pagesize=A4)
    doc.build(elements)

    return new_report


@router.get("/reports/{report_id}", response_model=ReportResponse)
def get_report(report_id: int, db: Session = Depends(get_db)):

    report = db.query(Report).filter(Report.id == report_id).first()

    if not report:
        return {"error": "Report not found"}

    return report


@router.get("/reports/{report_id}/download")
def download_report(report_id: int):

    file_path = f"reports/report_{report_id}.pdf"

    if not os.path.exists(file_path):
        return {"error": "PDF not found"}

    return FileResponse(
        path=file_path,
        filename=f"AMR_Report_{report_id}.pdf",
        media_type="application/pdf"
    )


@router.get("/reports/", response_model=list[ReportResponse])
def get_all_reports(db: Session = Depends(get_db)):
    reports = db.query(Report).order_by(Report.created_at.desc()).all()
    return reports