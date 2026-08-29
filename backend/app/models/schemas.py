from pydantic import BaseModel, Field
from typing import Any, List, Optional
from enum import Enum
import uuid


class SpecialistRoute(str, Enum):
    EMERGENCY = "EMERGENCY"
    GENERAL_PHYSICIAN = "GENERAL_PHYSICIAN"
    PHARMACY = "PHARMACY"
    NEUROLOGY = "NEUROLOGY"
    CARDIOLOGY = "CARDIOLOGY"


class PatientIntake(BaseModel):
    patient_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "Patient"
    age: int = 30
    symptom_description: str
    medical_history: str = ""
    current_medications: str = ""


class SymptomUnderstanding(BaseModel):
    extracted_symptoms: List[str]
    severity_score: int = Field(ge=1, le=10)
    is_emergency: bool
    red_flags: List[str]
    distress_level: str
    reasoning: str


class KnowledgeRetrievalResult(BaseModel):
    clinical_guidelines: List[str]
    drug_interactions: List[str]
    specialist_recommendations: List[str]
    similar_cases: List[str]


class RoutingDecision(BaseModel):
    target_agent: SpecialistRoute
    reasoning: str
    confidence: float = Field(ge=0.0, le=1.0)


class SpecialistAnalysis(BaseModel):
    specialist_type: str
    findings: List[str]
    recommended_tests: List[str]
    treatment_suggestions: List[str]
    urgency_notes: str


class CarePlanOutput(BaseModel):
    patient_id: str
    triage_summary: str
    severity_score: int
    is_emergency: bool
    recommended_specialist: str
    follow_up_instructions: List[str]
    diagnostic_tests: List[str]
    treatment_plan: List[str]
    emergency_alert_triggered: bool
    agent_trace: List[dict] = Field(default_factory=list)


class TriageRequest(BaseModel):
    name: str = "Patient"
    age: int = 30
    symptom_description: str
    medical_history: str = ""
    current_medications: str = ""


class TriageResponse(BaseModel):
    success: bool
    care_plan: Optional[CarePlanOutput] = None
    error: Optional[str] = None
