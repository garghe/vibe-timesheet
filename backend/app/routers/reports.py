from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from datetime import date
import pandas as pd
import io
from .. import models, crud
from ..dependencies import get_db, get_current_admin_user

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("/export")
async def export_report(
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    # Fetch all entries within range
    # Note: crud.get_time_entries filters by user_id, we need a general one or just query here
    entries = db.query(models.TimeEntry).filter(
        models.TimeEntry.date >= start_date,
        models.TimeEntry.date <= end_date
    ).all()

    data = []
    for entry in entries:
        data.append({
            "Date": entry.date,
            "User": entry.user.email,
            "Project": entry.project.title,
            "Hours": entry.hours,
            "Description": entry.description,
            "Status": entry.status
        })
    
    df = pd.DataFrame(data)
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Sheet1')
    output.seek(0)
    
    headers = {
        'Content-Disposition': f'attachment; filename="report_{start_date}_{end_date}.xlsx"'
    }
    return StreamingResponse(output, headers=headers, media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
