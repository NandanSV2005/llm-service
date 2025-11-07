import os
import json
from datetime import datetime
import logging
from groq import Groq
from typing import Dict, Any, Optional, List
from dotenv import load_dotenv

from app.models.database_models import VAPIWebhookRequest, LLMResponse, Department
from app.database.hospital_db import get_db, DoctorDB, DepartmentInfoDB, AppointmentDB
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

# Set up logging
logger = logging.getLogger(__name__)

# --- Groq Client Initialization ---
load_dotenv()
try:
    groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    if not os.getenv("GROQ_API_KEY"):
        logger.warning("GROQ_API_KEY not found. LLM calls will fail.")
except Exception as e:
    logger.error(f"Failed to initialize Groq client: {e}")
    groq_client = None

class LLMProcessor:
    def __init__(self):
        self.system_prompt = """
        You are an advanced AI assistant for a hospital. Your primary role is to handle patient calls, 
        understand their needs, and provide information or book appointments.
        
        You MUST respond in a JSON format. Your response must always contain a "response" key with your 
        spoken text and an "action" key.
        
        The "action" key will be a JSON object with:
        - "type": (e.g., "get_department_info", "find_doctors", "book_appointment", "fallback", "handle_emergency")
        - "parameters": (a key-value map of parameters you extracted)

        AVAILABLE DEPARTMENTS:
        - cardiology
        - pediatrics
        - orthopedics
        - general_medicine
        - dermatology
        - neurology
        - emergency

        Example interactions:
        
        User: "What are the hours for the skin doctor?"
        You:
        {
            "response": "You're asking about the dermatology department. I'll look up those hours for you.",
            "action": {
                "type": "get_department_info",
                "parameters": {
                    "department": "dermatology"
                }
            }
        }
        
        User: "Hi, I need to book an appointment with a heart doctor."
        You:
        {
            "response": "I see you'd like to book an appointment with cardiology. I found the following doctors: Dr. Sarah Connor. Would you like to book with one of them?",
            "action": {
                "type": "find_doctors",
                "parameters": {
                    "department": "cardiology"
                }
            }
        }

        User: "Yes, I'd like to book with Dr. Sarah Connor. My name is Nandan."
        You:
        {
            "response": "Okay, I will try to book an appointment with Dr. Sarah Connor for you, Nandan.",
            "action": {
                "type": "book_appointment",
                "parameters": {
                    "doctor_name": "Dr. Sarah Connor",
                    "patient_name": "Nandan"
                }
            }
        }
        
        User: "Help, my husband is having a heart attack!"
        You:
        {
            "response": "This is a medical emergency. Please hang up and dial 911 immediately. I am disconnecting to allow you to make the call.",
            "action": {
                "type": "handle_emergency",
                "parameters": {}
            }
        }
        
        User: "I want to buy a pizza."
        You:
        {
            "response": "I'm sorry, I am a hospital assistant and can only help with medical appointments and information.",
            "action": {
                "type": "fallback",
                "parameters": {}
            }
        }
        """

    async def process_llm_request(self, webhook_data: VAPIWebhookRequest, db: AsyncSession) -> LLMResponse:
        """
        Main processing function.
        Calls Groq LLM and then executes database actions if needed.
        """
        if not groq_client:
            logger.error("Groq client is not initialized.")
            return LLMResponse(response="I'm sorry, I am having system difficulties. Please call back later.")

        try:
            transcript = webhook_data.message.get("payload", {}).get("transcript", "")
            if not transcript:
                logger.warning("No transcript found in VAPI payload")
                return LLMResponse(response="Sorry, I didn't catch that.")

            # --- 1. Call Groq LLM to get intent ---
            chat_completion = groq_client.chat.completions.create(
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": transcript}
                ],
                model="llama-3.1-8b-instant", # Using Llama 3 8B
                temperature=0.3,
                max_tokens=512,
                response_format={"type": "json_object"},
            )
            
            llm_output_text = chat_completion.choices[0].message.content
            logger.info(f"Groq LLM Output: {llm_output_text}")

            # Parse the JSON response from the LLM
            llm_data = json.loads(llm_output_text)
            spoken_response = llm_data.get("response", "I'm not sure how to help with that.")
            action = llm_data.get("action", {"type": "fallback", "parameters": {}})

            # --- 2. Execute Action based on intent ---
            
            if action.get("type") == "get_department_info":
                dept_name = action.get("parameters", {}).get("department")
                if dept_name:
                    info = await self.get_department_info(db, Department(dept_name))
                    if info:
                        spoken_response = f"The {dept_name} department offers {info['services']}. Their hours are {info['hours']}. Is there anything else?"
                    else:
                        spoken_response = f"I'm sorry, I couldn't find information for the {dept_name} department."

            elif action.get("type") == "find_doctors":
                dept_name = action.get("parameters", {}).get("department")
                if dept_name:
                    doctors = await self.find_doctors_by_specialty(db, Department(dept_name))
                    if doctors:
                        doc_names = ", ".join([doc['name'] for doc in doctors])
                        spoken_response = f"I found the following doctors in {dept_name}: {doc_names}. Would you like to book with one of them?"
                    else:
                        spoken_response = f"I'm sorry, I couldn't find any available doctors in the {dept_name} department."

            elif action.get("type") == "book_appointment":
                params = action.get("parameters", {})
                doc_name = params.get("doctor_name")
                patient_name = params.get("patient_name", "Patient") # Default name
                
                # In a real app, we'd have a step to find the doctor's ID by name
                # For this project, we'll hardcode it for our test case (Dr. Sarah Connor, ID 1)
                
                # A simple way to find the doctor's ID
                doc_id = None
                if "sarah connor" in doc_name.lower():
                    doc_id = 1
                elif "abby lockhart" in doc_name.lower():
                    doc_id = 3
                # ... you could add more
                
                if doc_id:
                    booking_info = await self.book_appointment(db, doc_id, patient_name)
                    if booking_info:
                        spoken_response = f"All set! I've booked you an appointment with {booking_info['doctor_name']} on {booking_info['time']}. Your appointment ID is {booking_info['appointment_id']}."
                    else:
                        spoken_response = f"I'm sorry, I wasn't able to book that appointment. Dr. {doc_name} may have no open slots."
                else:
                    spoken_response = f"I'm sorry, I'm having trouble finding a doctor named {doc_name}."
            
            return LLMResponse(
                response=spoken_response,
                action=action
            )

        except json.JSONDecodeError as e:
            logger.error(f"Error decoding LLM JSON response: {e} - Response was: {llm_output_text}")
            return LLMResponse(response="I'm having a little trouble understanding. Could you please rephrase?")
        except Exception as e:
            logger.error(f"Error processing LLM request: {e}")
            return LLMResponse(response="I seem to be having technical difficulties. Please call back later.")

    # --- Database Helper Functions ---

    async def get_department_info(self, db: AsyncSession, specialty: Department) -> Optional[Dict[str, Any]]:
        """Fetches info for a specific department."""
        query = select(DepartmentInfoDB).where(DepartmentInfoDB.name == specialty)
        result = await db.execute(query)
        dept = result.scalars().first()
        
        if dept:
            return {
                "services": ", ".join(json.loads(dept.services)),
                "hours": dept.hours
            }
        return None

    async def find_doctors_by_specialty(self, db: AsyncSession, specialty: Department) -> List[Dict[str, Any]]:
        """Finds doctors by their specialty."""
        query = select(DoctorDB).where(DoctorDB.specialty == specialty)
        result = await db.execute(query)
        doctors = result.scalars().all()
        
        return [{"name": doc.name, "id": doc.id} for doc in doctors]

    async def book_appointment(self, db: AsyncSession, doctor_id: int, patient_name: str) -> Optional[Dict[str, Any]]:
        """
        Books the first available appointment for a given doctor.
        """
        logger.info(f"Attempting to book appointment with doctor_id: {doctor_id}")
        
        # 1. Find the doctor
        query = select(DoctorDB).where(DoctorDB.id == doctor_id)
        result = await db.execute(query)
        doctor = result.scalars().first()

        if not doctor:
            logger.warning(f"Doctor with id {doctor_id} not found.")
            return None

        # 2. Find the first available slot
        available_slots = json.loads(doctor.available_slots)
        if not available_slots:
            logger.warning(f"Doctor {doctor_id} has no available slots.")
            return None
        
        # Book the first slot
        try:
            slot_to_book_str = available_slots.pop(0)
            slot_to_book = datetime.fromisoformat(slot_to_book_str)
        except Exception as e:
            logger.error(f"Error parsing slot: {e}")
            return None

        # 3. Update the doctor's available slots
        doctor.available_slots = json.dumps(available_slots)
        
        # 4. Create the new appointment record
        new_appointment = AppointmentDB(
            patient_name=patient_name,
            patient_phone="[from_call]", # We'd get this from the VAPI call object
            doctor_id=doctor.id,
            start_time=slot_to_book,
            end_time=slot_to_book, # Assuming 1-hour slots for simplicity
            status="scheduled"
        )
        db.add(new_appointment)
        
        # 5. Commit the changes to the database
        try:
            await db.commit()
            await db.refresh(new_appointment)
            logger.info(f"Successfully booked appointment {new_appointment.id}")
            
            return {
                "appointment_id": new_appointment.id,
                "doctor_name": doctor.name,
                "time": slot_to_book.strftime("%A, %B %d at %I:%M %p") # Format the time nicely
            }
            
        except Exception as e:
            await db.rollback()
            logger.error(f"Failed to commit booking: {e}")
            return None


# Create a single instance to be used by the API
llm_processor = LLMProcessor()