from fastapi import FastAPI, Depends, HTTPException, APIRouter
from typing import List, Optional
import json

# --- NEW ASYNC IMPORT ---
from sqlalchemy.ext.asyncio import AsyncSession 
from sqlalchemy import select

from app.models.database_models import (
    VAPIWebhookRequest, LLMResponse, Doctor, DepartmentInfo, Department
)
from app.database import hospital_db 
from app.llm.processor import llm_processor

router = APIRouter()

# Note: The on_startup event was removed, as it caused the async error.
# The database is already created by seed_db.py.

@router.post("/llm", response_model=LLMResponse)
async def handle_llm_webhook(
    webhook_data: VAPIWebhookRequest,
    # --- Use new AsyncSession type ---
    db: AsyncSession = Depends(hospital_db.get_db)
):
    """
    Main webhook to process incoming VAPI messages.
    """
    return await llm_processor.process_llm_request(webhook_data, db)


@router.get("/departments", response_model=List[DepartmentInfo])
async def get_departments(
    # --- Use new AsyncSession type ---
    db: AsyncSession = Depends(hospital_db.get_db)
):
    """
    API endpoint to get info for all departments from the database.
    """
    query = select(hospital_db.DepartmentInfoDB)
    # --- Use the async execute method ---
    result = await db.execute(query)
    db_depts = result.scalars().all()
    
    response_depts = []
    for dept in db_depts:
        response_depts.append(
            DepartmentInfo(
                name=dept.name,
                services=json.loads(dept.services),
                hours=dept.hours,
                contact_number=dept.contact_number
            )
        )
    return response_depts


@router.get("/doctors", response_model=List[Doctor])
async def get_doctors_by_specialty(
    specialty: Department,
    # --- Use new AsyncSession type ---
    db: AsyncSession = Depends(hospital_db.get_db)
):
    """
    API endpoint to find doctors by their specialty from the database.
    """
    query = select(hospital_db.DoctorDB).where(hospital_db.DoctorDB.specialty == specialty)
    # --- Use the async execute method ---
    result = await db.execute(query)
    db_docs = result.scalars().all()
    
    response_docs = []
    for doc in db_docs:
        response_docs.append(
            Doctor(
                id=doc.id,
                name=doc.name,
                specialty=doc.specialty,
                available_slots=json.loads(doc.available_slots)
            )
        )
    return response_docs