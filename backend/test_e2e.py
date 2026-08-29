import httpx
import asyncio
import json

async def test():
    async with httpx.AsyncClient(timeout=30) as client:
        # Test 1: Chest pain (emergency)
        resp = await client.post("http://localhost:8000/api/triage/analyze", json={
            "symptom_description": "Chest pain and shortness of breath",
            "medical_history": "Hypertension",
            "age": 55,
            "name": "John D."
        })
        data = resp.json()
        print("=== TEST 1: Chest Pain (Emergency) ===")
        print(f"Success: {data['success']}")
        if data['success']:
            cp = data['care_plan']
            print(f"Emergency: {cp['is_emergency']}")
            print(f"Severity: {cp['severity_score']}/10")
            print(f"Specialist: {cp['recommended_specialist']}")
            print(f"Trace stages: {[t['agent'] for t in cp['agent_trace']]}")
            print(f"Summary: {cp['triage_summary'][:120]}...")
        else:
            print(f"Error: {data.get('error')}")
        print()

        # Test 2: Fever (general)
        resp = await client.post("http://localhost:8000/api/triage/analyze", json={
            "symptom_description": "Fever and headache for 3 days",
            "age": 28,
            "name": "Sarah M."
        })
        data = resp.json()
        print("=== TEST 2: Fever & Headache (General) ===")
        print(f"Success: {data['success']}")
        if data['success']:
            cp = data['care_plan']
            print(f"Emergency: {cp['is_emergency']}")
            print(f"Severity: {cp['severity_score']}/10")
            print(f"Specialist: {cp['recommended_specialist']}")
            print(f"Trace stages: {[t['agent'] for t in cp['agent_trace']]}")
        else:
            print(f"Error: {data.get('error')}")
        print()

        # Test 3: Drug reaction (pharmacy)
        resp = await client.post("http://localhost:8000/api/triage/analyze", json={
            "symptom_description": "Mild skin rash after starting medication",
            "current_medications": "Amoxicillin 500mg",
            "age": 35,
            "name": "Alex R."
        })
        data = resp.json()
        print("=== TEST 3: Drug Reaction (Pharmacy) ===")
        print(f"Success: {data['success']}")
        if data['success']:
            cp = data['care_plan']
            print(f"Emergency: {cp['is_emergency']}")
            print(f"Severity: {cp['severity_score']}/10")
            print(f"Specialist: {cp['recommended_specialist']}")
        else:
            print(f"Error: {data.get('error')}")
        print()

        # Test 4: Neurological
        resp = await client.post("http://localhost:8000/api/triage/analyze", json={
            "symptom_description": "Sudden dizziness and blurred vision",
            "medical_history": "Diabetes Type 2",
            "age": 62,
            "name": "Maria L."
        })
        data = resp.json()
        print("=== TEST 4: Neurological ===")
        print(f"Success: {data['success']}")
        if data['success']:
            cp = data['care_plan']
            print(f"Emergency: {cp['is_emergency']}")
            print(f"Severity: {cp['severity_score']}/10")
            print(f"Specialist: {cp['recommended_specialist']}")
        else:
            print(f"Error: {data.get('error')}")

asyncio.run(test())
