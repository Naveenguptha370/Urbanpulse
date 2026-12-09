"""Reporting & CSV/PDF Export REST API endpoints (/api/v1/reports)."""

import csv
import io

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User
from app.models.complaint import Complaint
from app.permissions.rbac import MUNICIPAL_ROLES, require_roles

router = APIRouter(prefix="/reports", tags=["Reports"])


def _fetch_complaint_rows(db: Session, department_id: int | None = None) -> list[dict]:
    q = (
        select(Complaint)
        .where(Complaint.deleted_at.is_(None))
        .order_by(desc(Complaint.created_at))
    )
    if department_id:
        q = q.where(Complaint.department_id == department_id)
    items = db.scalars(q.limit(200)).all()
    return [
        {
            "complaint_code": c.complaint_code,
            "title": c.title,
            "category": c.category.name if c.category else "General",
            "department": c.department.name if c.department else "Unassigned",
            "priority": c.priority,
            "status": c.status,
            "created_at": c.created_at.strftime("%Y-%m-%d %H:%M"),
        }
        for c in items
    ]


@router.get("/generate")
def generate_report(
    report_type: str = Query(default="complaints"),
    department_id: int | None = Query(default=None),
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> dict:
    """Generate a structured JSON report preview from live database records."""
    rows = _fetch_complaint_rows(db, department_id=department_id)
    return {
        "report_type": report_type,
        "row_count": len(rows),
        "rows": rows,
    }


@router.get("/export")
def export_report(
    format_type: str = Query(default="csv", pattern="^(csv|pdf)$"),
    department_id: int | None = Query(default=None),
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    """Export report rows as downloadable CSV or PDF."""
    rows = _fetch_complaint_rows(db, department_id=department_id)

    if format_type == "csv":
        buf = io.StringIO()
        writer = csv.DictWriter(
            buf,
            fieldnames=[
                "complaint_code",
                "title",
                "category",
                "department",
                "priority",
                "status",
                "created_at",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)
        buf.seek(0)
        return StreamingResponse(
            iter([buf.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="urbanpulse_report.csv"'},
        )

    # Local PDF generation with ReportLab
    pdf_buf = io.BytesIO()
    c = canvas.Canvas(pdf_buf, pagesize=letter)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, 750, "UrbanPulse — Municipal Operations Report")
    c.setFont("Helvetica", 10)
    c.drawString(40, 732, f"Total Records: {len(rows)}")

    y = 705
    for r in rows[:35]:
        line = (
            f"{r['complaint_code']} | {r['priority'].upper()} | "
            f"{r['status']} | {r['title'][:45]}"
        )
        c.drawString(40, y, line)
        y -= 18
        if y < 50:
            c.showPage()
            c.setFont("Helvetica", 10)
            y = 750

    c.save()
    pdf_buf.seek(0)
    return StreamingResponse(
        pdf_buf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="urbanpulse_report.pdf"'},
    )
