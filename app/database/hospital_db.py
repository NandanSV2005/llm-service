from sqlalchemy import Column, Integer, String, DateTime, Enum, Text
from sqlalchemy.orm import declarative_base
from app.models.database_models import Department, AppointmentStatus

# --- NEW ASYNC IMPORTS ---
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

# Use SQLite for local development (simpler setup)
DATABASE_URL = "sqlite+aiosqlite:///./hospital.db"

# --- NEW ASYNC ENGINE ---
engine = create_async_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# --- NEW ASYNC SESSION ---
async_session = async_sessionmaker(
    engine, 
    expire_on_commit=False, 
    class_=AsyncSession
)

Base = declarative_base()

# --- SQLAlchemy Table Definitions (These are unchanged) ---

class DoctorDB(Base):
    __tablename__ = "doctors"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    specialty = Column(Enum(Department))
    available_slots = Column(Text) 

class DepartmentInfoDB(Base):
    __tablename__ = "departments"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(Enum(Department), unique=True, index=True)
    services = Column(Text) 
    hours = Column(String)
    contact_number = Column(String, nullable=True)

class AppointmentDB(Base):
    __tablename__ = "appointments"
    id = Column(Integer, primary_key=True, index=True)
    patient_name = Column(String)
    patient_phone = Column(String)
    doctor_id = Column(Integer, index=True)
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    status = Column(Enum(AppointmentStatus), default=AppointmentStatus.SCHEDULED)

# NOTE: We deleted create_db_and_tables() as it's not needed by the server
# Our seed_db.py script already creates the tables.

# --- NEW ASYNC get_db DEPENDENCY ---
async def get_db():
    """Dependency function to get an async database session."""
    async with async_session() as session:
        yield session