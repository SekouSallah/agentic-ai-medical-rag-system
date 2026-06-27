"""Database initialization and connection management."""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager

from src.db.models import Base


class DatabaseManager:
    """Manages database connections and operations."""
    
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = os.getenv('DB_PATH', 'data/medical_knowledge.db')
        
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        self.engine = create_engine(f'sqlite:///{db_path}', echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
    
    def init_db(self):
        """Initialize database with all tables."""
        Base.metadata.create_all(self.engine)
        print(f"Database initialized at {self.db_path}")
    
    def drop_db(self):
        """Drop all tables (useful for testing)."""
        Base.metadata.drop_all(self.engine)
    
    @contextmanager
    def get_session(self) -> Session:
        """Get database session with context manager."""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def add_medical_data(self, session: Session):
        """Add initial medical data to database."""
        from src.db.models import Disease, Symptom, Treatment, Medication, Complication
        
        # Check if data already exists
        if session.query(Disease).first():
            print("Medical data already exists in database")
            return
        
        # Create symptoms
        fever = Symptom(name="Fever", description="Elevated body temperature above 37°C", severity="moderate")
        cough = Symptom(name="Cough", description="Involuntary expulsion of air from lungs", severity="mild")
        chest_pain = Symptom(name="Chest Pain", description="Discomfort in the chest area", severity="high")
        shortness_breath = Symptom(name="Shortness of Breath", description="Difficulty breathing or dyspnea", severity="high")
        headache = Symptom(name="Headache", description="Pain in the head", severity="mild")
        fatigue = Symptom(name="Fatigue", description="Extreme tiredness or lack of energy", severity="moderate")
        
        # Create medications
        amoxicillin = Medication(
            name="Amoxicillin",
            generic_name="amoxicillin",
            description="Beta-lactam antibiotic for bacterial infections",
            dosage="500mg-1g every 8 hours",
            side_effects="Rash, nausea, vomiting",
            contraindications="Penicillin allergy"
        )
        aspirin = Medication(
            name="Aspirin",
            generic_name="acetylsalicylic acid",
            description="NSAID for pain, fever, and inflammation",
            dosage="500mg-1g every 4-6 hours",
            side_effects="Stomach upset, bleeding",
            contraindications="Bleeding disorders"
        )
        metformin = Medication(
            name="Metformin",
            generic_name="metformin",
            description="First-line medication for type 2 diabetes",
            dosage="500-2550mg daily in divided doses",
            side_effects="GI upset, metallic taste",
            contraindications="Renal impairment"
        )
        
        # Create treatments
        rest = Treatment(
            name="Rest",
            description="Adequate sleep and physical rest",
            type="lifestyle",
            duration="Until symptoms resolve",
            effectiveness=0.7
        )
        antibiotics = Treatment(
            name="Antibiotic Therapy",
            description="Treatment with antibiotics for bacterial infections",
            type="pharmacological",
            effectiveness=0.85
        )
        physical_therapy = Treatment(
            name="Physical Therapy",
            description="Structured physical exercises and rehabilitation",
            type="therapy",
            effectiveness=0.75
        )
        
        # Create diseases
        common_cold = Disease(
            name="Common Cold",
            description="Viral infection of the upper respiratory tract",
            icd_code="J00",
            severity="mild",
            prevalence="Very common, peaks in winter"
        )
        common_cold.symptoms = [fever, cough, headache, fatigue]
        common_cold.treatments = [rest]
        common_cold.medications = [aspirin]
        
        pneumonia = Disease(
            name="Pneumonia",
            description="Infection causing inflammation of air sacs in lungs",
            icd_code="J12-J18",
            severity="high",
            prevalence="300 million cases annually worldwide"
        )
        pneumonia.symptoms = [fever, cough, shortness_breath, chest_pain, fatigue]
        pneumonia.treatments = [antibiotics, rest]
        pneumonia.medications = [amoxicillin]
        
        diabetes = Disease(
            name="Type 2 Diabetes",
            description="Metabolic disorder characterized by high blood glucose",
            icd_code="E11",
            severity="moderate",
            prevalence="422 million people globally"
        )
        diabetes.treatments = [rest]
        diabetes.medications = [metformin]
        
        # Add complications
        pneumonia_sepsis = Complication(
            disease_id=None,
            name="Sepsis",
            description="Life-threatening condition from infection spread",
            severity="critical"
        )
        
        # Add to session
        session.add_all([
            fever, cough, chest_pain, shortness_breath, headache, fatigue,
            amoxicillin, aspirin, metformin,
            rest, antibiotics, physical_therapy,
            common_cold, pneumonia, diabetes
        ])
        session.flush()
        
        # Set foreign key for complication
        pneumonia_sepsis.disease_id = pneumonia.id
        session.add(pneumonia_sepsis)
        
        session.commit()
        print("Medical data successfully added to database")


# Global database manager instance
db_manager = DatabaseManager()
