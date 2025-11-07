import json
import logging
from datetime import datetime, time

# We must import from our existing database setup
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
# Import the tables and Base from the original file
from app.database.hospital_db import Base, DoctorDB, DepartmentInfoDB
from app.models.database_models import Department # Make sure this is still here
from app.models.database_models import Department

# --- Synchronous Database Setup for Seeding ---
# We use a *different* (non-async) engine for this script
SYNC_DATABASE_URL = "sqlite:///./hospital.db" # Notice: no "+aiosqlite"

sync_engine = create_engine(SYNC_DATABASE_URL)
SyncSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=sync_engine)
# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Sample Data ---

DEPARTMENTS_DATA = [
    {
        "name": Department.EMERGENCY,
        "services": json.dumps(["Trauma care", "Emergency surgery", "24/7 critical care"]),
        "hours": "24/7",
        "contact_number": "911"
    },
    {
        "name": Department.CARDIOLOGY,
        "services": json.dumps(["ECG", "Echocardiogram", "Angioplasty"]),
        "hours": "9 AM - 5 PM, Mon-Fri",
        "contact_number": "123-456-7890"
    },
    {
        "name": Department.PEDIATRICS,
        "services": json.dumps(["Vaccinations", "Wellness check", "Childhood illness"]),
        "hours": "8 AM - 6 PM, Mon-Sat",
        "contact_number": "123-456-7891"
    },
    {
        "name": Department.ORTHOPEDICS,
        "services": json.dumps(["Fracture care", "Joint replacement", "Sports medicine"]),
        "hours": "9 AM - 5 PM, Mon-Fri",
        "contact_number": "123-456-7892"
    },
    {
        "name": Department.GENERAL_MEDICINE,
        "services": json.dumps(["General checkup", "Fever treatment", "Chronic illness management"]),
        "hours": "8 AM - 8 PM, Mon-Sat",
        "contact_number": "123-456-7893"
    },
    {
        "name": Department.DERMATOLOGY,
        "services": json.dumps(["Skin rash", "Acne treatment", "Mole check"]),
        "hours": "10 AM - 4 PM, Mon-Fri",
        "contact_number": "123-456-7894"
    },
    {
        "name": Department.NEUROLOGY,
        "services": json.dumps(["Migraine treatment", "Stroke care", "Epilepsy management"]),
        "hours": "9 AM - 4 PM, Tue-Thu",
        "contact_number": "123-456-7895"
    }
]

DOCTORS_DATA = [
    {
        "name": "Dr. Sarah Connor",
        "specialty": Department.CARDIOLOGY,
        "available_slots": json.dumps([
            datetime(2025, 11, 5, 10, 0).isoformat(),
            datetime(2025, 11, 5, 11, 0).isoformat(),
            datetime(2025, 11, 6, 14, 0).isoformat(),
        ])
    },
    {
        "name": "Dr. John Carter",
        "specialty": Department.EMERGENCY,
        "available_slots": json.dumps([]) # Emergency doctors don't take appts
    },
    {
        "name": "Dr. Abby Lockhart",
        "specialty": Department.PEDIATRICS,
        "available_slots": json.dumps([
            datetime(2025, 11, 5, 9, 0).isoformat(),
            datetime(2025, 11, 5, 9, 30).isoformat(),
            datetime(2025, 11, 7, 10, 0).isoformat(),
        ])
    },
    {
        "name": "Dr. Peter Benton",
        "specialty": Department.ORTHOPEDICS,
        "available_slots": json.dumps([
            datetime(2025, 11, 6, 11, 0).isoformat(),
            datetime(2025, 11, 6, 12, 0).isoformat(),
        ])
    },
    {
        "name": "Dr. Susan Lewis",
        "specialty": Department.GENERAL_MEDICINE,
        "available_slots": json.dumps([
            datetime(2025, 11, 5, 10, 0).isoformat(),
            datetime(2025, 11, 5, 10, 30).isoformat(),
        ])
    }
]

def seed_database():
    """Wipes and populates the database with sample data."""
    # Create all tables (in case they don't exist)
    Base.metadata.create_all(bind=sync_engine)
    
    db = SyncSessionLocal()
    try:
        logger.info("Starting database seed...")

        # Wipe existing data
        db.query(DoctorDB).delete()
        db.query(DepartmentInfoDB).delete()
        
        # Add Departments
        dept_objects = [DepartmentInfoDB(**data) for data in DEPARTMENTS_DATA]
        db.add_all(dept_objects)
        
        # Add Doctors
        doc_objects = [DoctorDB(**data) for data in DOCTORS_DATA]
        db.add_all(doc_objects)
        
        db.commit()
        logger.info("Database seeded successfully!")
        
    except Exception as e:
        logger.error(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()