from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import date
from .. import schemas, models, crud
from ..dependencies import get_db, get_current_user, get_current_admin_user

router = APIRouter(prefix="/time-entries", tags=["time-entries"])

@router.get("/", response_model=List[schemas.TimeEntry])
async def read_time_entries(
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.get_time_entries(db, user_id=current_user.id, start_date=start_date, end_date=end_date)

@router.post("/", response_model=schemas.TimeEntry)
async def create_time_entry(
    entry: schemas.TimeEntryCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # 1. Fetch existing entries for the day
    existing_entries = crud.get_time_entries(db, user_id=current_user.id, start_date=entry.date, end_date=entry.date)
    
    # 2. Calculate total hours
    total_hours_today = sum(e.hours for e in existing_entries)
    
    if total_hours_today + entry.hours > current_user.max_working_hours:
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot log more than {current_user.max_working_hours} hours per day. You have already logged {total_hours_today} hours."
        )

    return crud.create_time_entry(db=db, entry=entry, user_id=current_user.id)

@router.put("/{entry_id}", response_model=schemas.TimeEntry)
async def update_time_entry(
    entry_id: int,
    entry: schemas.TimeEntryUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_entry = db.query(models.TimeEntry).filter(models.TimeEntry.id == entry_id).first()
    if not db_entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    
    if db_entry.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    if db_entry.status != "draft":
        raise HTTPException(status_code=400, detail="Only draft entries can be updated")
    
    # Check max hours constraint if hours are being updated
    if entry.hours is not None:
        # Fetch other entries for the day (excluding this one is hard without direct SQL or filtering)
        # We can fetch all for the day and subtract current
        day_entries = crud.get_time_entries(db, user_id=current_user.id, start_date=db_entry.date, end_date=db_entry.date)
        other_hours = sum(e.hours for e in day_entries if e.id != entry_id)
        
        if other_hours + entry.hours > current_user.max_working_hours:
             raise HTTPException(
                status_code=400, 
                detail=f"Cannot log more than {current_user.max_working_hours} hours. You have {other_hours} hours logged in other entries."
            )

    return crud.update_time_entry(db, entry_id, entry)

@router.post("/{entry_id}/unlock")
async def unlock_time_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    entry = db.query(models.TimeEntry).filter(models.TimeEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    
    entry.status = "draft"
    db.commit()
    return {"message": "Entry unlocked"}

@router.post("/submit")
async def submit_time_entries(
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    entries = crud.get_time_entries(db, user_id=current_user.id, start_date=start_date, end_date=end_date)
    for entry in entries:
        if entry.status == "draft":
            entry.status = "submitted"
    db.commit()
    return {"message": f"Submitted {len(entries)} entries"}

@router.post("/{entry_id}/recall")
async def recall_time_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    entry = db.query(models.TimeEntry).filter(models.TimeEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    
    # Check ownership
    if entry.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to recall this entry")

    if entry.status != "submitted":
        raise HTTPException(status_code=400, detail="Only submitted entries can be recalled")
    
    entry.status = "draft"
    db.commit()
    return {"message": "Entry recalled"}
