from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, time
from enum import Enum

# --- Enums (Controlled vocabularies) ---

class Department(str, Enum):
    """Enumeration for hospital departments."""
    EMERGENCY = "emergency"
    CARDIOLOGY = "cardiology"
    PEDIATRICS = "pediatrics"
    ORTHOPEDICS = "orthopedics"
    GENERAL_MEDICINE = "general_medicine"
    DERMATOLOGY = "dermatology"
    NEUROLOGY = "neurology"

class AppointmentStatus(str, Enum):
    """Enumeration for appointment statuses."""
    SCHEDULED = "scheduled"
    CANCELLED = "cancelled"
    COMPLETED = "completed"

# --- Database Models (What we store in the DB) ---

class Doctor(BaseModel):
    """Pydantic model for a Doctor."""
    id: int = Field(..., description="Unique identifier for the doctor")
    name: str = Field(..., description="Doctor's full name")
    specialty: Department = Field(..., description="Medical specialty of the doctor")
    available_slots: List[datetime] = Field(default_factory=list, description="List of available appointment slots")

    class Config:
        orm_mode = True

class DepartmentInfo(BaseModel):
    """Pydantic model for department information."""
    name: Department = Field(..., description="Name of the department")
    services: List[str] = Field(..., description="List of services offered")
    hours: str = Field(..., description="Operating hours (e.g., '9 AM - 5 PM, Mon-Fri')")
    contact_number: Optional[str] = Field(None, description="Contact phone number for the department")

    class Config:
        orm_mode = True

class Appointment(BaseModel):
    """Pydantic model for a Patient Appointment."""
    id: int = Field(..., description="Unique identifier for the appointment")
    patient_name: str = Field(..., description="Full name of the patient")
    patient_phone: str = Field(..., description="Contact phone number for the patient")
    doctor_id: int = Field(..., description="ID of the doctor for the appointment")
    start_time: datetime = Field(..., description="Appointment start date and time")
    end_time: datetime = Field(..., description="Appointment end date and time")
    status: AppointmentStatus = Field(default=AppointmentStatus.SCHEDULED, description="Status of the appointment")

    class Config:
        orm_mode = True

# --- API Request/Response Models (What we send/receive) ---

class AppointmentRequest(BaseModel):
    """Model for a new appointment request."""
    patient_name: str
    patient_phone: str
    department: Department
    preferred_time: Optional[datetime] = None

class DepartmentRequest(BaseModel):
    """Model for a department info request."""
    department: Department

class VAPIWebhookRequest(BaseModel):
    """Defines the structure of the incoming data from VAPI."""
    call: Dict[str, Any]
    message: Dict[str, Any]

class LLMResponse(BaseModel):
    """Standard response from the LLM service."""
    response: str
    action: Optional[Dict[str, Any]] = None