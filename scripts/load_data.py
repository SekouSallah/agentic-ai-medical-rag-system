"""Enhanced medical data loader."""

from src.db import db_manager
from src.db.models import Disease, Symptom, Treatment, Medication, Complication


def load_enhanced_medical_data():
    """Load comprehensive medical data."""
    with db_manager.get_session() as session:
        # Check if data already exists
        if session.query(Disease).count() > 5:
            print("Enhanced data already loaded")
            return
        
        # Additional symptoms
        additional_symptoms = [
            Symptom(name="Sore Throat", description="Throat pain and discomfort", severity="mild", body_system="ENT"),
            Symptom(name="Nausea", description="Feeling of sickness", severity="mild", body_system="GI"),
            Symptom(name="Dizziness", description="Spinning sensation and vertigo", severity="moderate", body_system="Neuro"),
            Symptom(name="Joint Pain", description="Pain in joints", severity="moderate", body_system="Musculoskeletal"),
            Symptom(name="Rash", description="Skin irritation", severity="mild", body_system="Dermatology"),
            Symptom(name="Abdominal Pain", description="Stomach pain", severity="moderate", body_system="GI"),
            Symptom(name="Muscle Pain", description="Muscle soreness", severity="mild", body_system="Musculoskeletal"),
            Symptom(name="Loss of Appetite", description="No appetite", severity="mild", body_system="GI"),
        ]
        
        # Additional medications
        additional_medications = [
            Medication(
                name="Ibuprofen",
                generic_name="ibuprofen",
                description="NSAID for pain and inflammation",
                dosage="200-400mg every 4-6 hours",
                side_effects="GI upset, heartburn",
                contraindications="GI bleeding, kidney disease"
            ),
            Medication(
                name="Paracetamol",
                generic_name="acetaminophen",
                description="Analgesic and antipyretic",
                dosage="500-1000mg every 4-6 hours",
                side_effects="Rare, liver toxicity at high doses",
                contraindications="Liver disease"
            ),
            Medication(
                name="Lisinopril",
                generic_name="lisinopril",
                description="ACE inhibitor for hypertension",
                dosage="10-40mg once daily",
                side_effects="Dry cough, dizziness",
                contraindications="Pregnancy, kidney disease"
            ),
            Medication(
                name="Atorvastatin",
                generic_name="atorvastatin",
                description="Statin for cholesterol reduction",
                dosage="10-80mg once daily",
                side_effects="Muscle pain, liver damage",
                contraindications="Liver disease, pregnancy"
            ),
        ]
        
        # Additional treatments
        additional_treatments = [
            Treatment(
                name="Antibiotic Course",
                description="Full course of antibiotics for 7-10 days",
                type="pharmacological",
                duration="7-10 days",
                effectiveness=0.85
            ),
            Treatment(
                name="Hydration",
                description="Increase fluid intake",
                type="lifestyle",
                effectiveness=0.7
            ),
            Treatment(
                name="Heat Therapy",
                description="Apply heat to affected area",
                type="therapy",
                effectiveness=0.6
            ),
        ]
        
        # Additional diseases
        flu = Disease(
            name="Influenza (Flu)",
            description="Viral infection of respiratory tract",
            icd_code="J09-J11",
            severity="moderate",
            prevalence="Common during winter, millions worldwide"
        )
        
        asthma = Disease(
            name="Asthma",
            description="Chronic inflammatory disease of airways",
            icd_code="J45",
            severity="moderate",
            prevalence="300 million people affected globally"
        )
        
        hypertension = Disease(
            name="Hypertension",
            description="High blood pressure",
            icd_code="I10",
            severity="moderate",
            prevalence="1.3 billion people worldwide"
        )
        
        # Add all to session
        session.add_all(additional_symptoms)
        session.add_all(additional_medications)
        session.add_all(additional_treatments)
        session.flush()
        
        # Set up relationships
        flu.symptoms = [s for s in additional_symptoms if s.name in ["Fever", "Cough", "Sore Throat", "Muscle Pain"]]
        flu.treatments = [additional_treatments[0]]
        
        asthma.symptoms = [s for s in additional_symptoms if s.name in ["Shortness of Breath", "Cough"]]
        asthma.treatments = [additional_treatments[2]]
        
        hypertension.medications = [additional_medications[2]]
        hypertension.treatments = [additional_treatments[1]]
        
        session.add_all([flu, asthma, hypertension])
        session.commit()
        
        print(f"✓ Loaded {len(additional_symptoms)} symptoms")
        print(f"✓ Loaded {len(additional_medications)} medications")
        print(f"✓ Loaded {len(additional_treatments)} treatments")
        print(f"✓ Loaded {3} additional diseases")


if __name__ == "__main__":
    db_manager.init_db()
    
    # Load initial data
    with db_manager.get_session() as session:
        db_manager.add_medical_data(session)
    
    # Load enhanced data
    load_enhanced_medical_data()
    
    print("\n✓ Database successfully populated with medical data")
