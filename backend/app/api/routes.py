from fastapi import APIRouter
from app.models.schemas import TriageRequest, TriageResponse, PatientIntake
from app.agents.workflow_graph import TriageWorkflow
from app.core.config import get_settings

router = APIRouter()
workflow = TriageWorkflow()

@router.post("/triage/analyze", response_model=TriageResponse)
async def analyze_triage(request: TriageRequest):
    try:
        intake = PatientIntake(
            name=request.name,
            age=request.age,
            symptom_description=request.symptom_description,
            medical_history=request.medical_history,
            current_medications=request.current_medications
        )
        care_plan = await workflow.run(intake)
        return TriageResponse(success=True, care_plan=care_plan)
    except Exception as e:
        return TriageResponse(success=False, error=str(e))

@router.get("/health")
def health_check():
    settings = get_settings()
    return {"status": "ok", "provider": settings.LLM_PROVIDER, "model": settings.MODEL_NAME}

@router.get("/triage/test-cases")
def test_cases():
    return [
        {"name": "Cardiology", "symptoms": "severe chest pain and shortness of breath"},
        {"name": "General", "symptoms": "fever and headache for 2 days"},
        {"name": "Pharmacy", "symptoms": "developed a rash after starting new medication"},
        {"name": "Neurology", "symptoms": "sudden dizziness and blurred vision"}
    ]
