"""Medical tools for RAG agent."""

from typing import Any, Optional
from pydantic import BaseModel, Field
from src.db import db_manager


class MedicalQueryRequest(BaseModel):
    """Request model for medical queries."""
    query: str = Field(..., description="Medical query")
    limit: int = Field(5, description="Number of results to return")


class DiseaseLookupRequest(BaseModel):
    """Request model for disease lookup."""
    disease_name: str = Field(..., description="Name of the disease")


class MedicationCheckRequest(BaseModel):
    """Request model for medication checking."""
    medication_name: str = Field(..., description="Name of the medication")


class SymptomAnalyzerRequest(BaseModel):
    """Request model for symptom analysis."""
    symptoms: list[str] = Field(..., description="List of symptoms")


class MedicalTools:
    """Collection of medical tools for the RAG agent."""
    
    @staticmethod
    def search_diseases(query: str, limit: int = 5) -> list[dict]:
        """Search for diseases by name or description."""
        with db_manager.get_session() as session:
            from src.db.models import Disease
            from sqlalchemy import or_
            
            results = session.query(Disease).filter(
                or_(
                    Disease.name.ilike('%' + query + '%'),
                    Disease.description.ilike('%' + query + '%')
                )
            ).limit(limit).all()
            
            return [
                {
                    'name': d.name,
                    'description': d.description,
                    'icd_code': d.icd_code,
                    'severity': d.severity,
                    'prevalence': d.prevalence
                }
                for d in results
            ]
    
    @staticmethod
    def get_disease_details(disease_name: str) -> Optional[dict]:
        """Get complete details of a disease including symptoms, treatments, medications."""
        with db_manager.get_session() as session:
            from src.db.models import Disease
            
            disease = session.query(Disease).filter(
                Disease.name.ilike('%' + disease_name + '%')
            ).first()
            
            if not disease:
                return None
            
            return {
                'name': disease.name,
                'description': disease.description,
                'icd_code': disease.icd_code,
                'severity': disease.severity,
                'prevalence': disease.prevalence,
                'symptoms': [s.name for s in disease.symptoms],
                'treatments': [t.name for t in disease.treatments],
                'medications': [m.name for m in disease.medications],
                'complications': [c.name for c in disease.complications]
            }
    
    @staticmethod
    def search_symptoms(query: str, limit: int = 5) -> list[dict]:
        """Search for symptoms and associated diseases."""
        with db_manager.get_session() as session:
            from src.db.models import Symptom
            
            results = session.query(Symptom).filter(
                Symptom.name.ilike('%' + query + '%')
            ).limit(limit).all()
            
            return [
                {
                    'name': s.name,
                    'description': s.description,
                    'severity': s.severity,
                    'body_system': s.body_system,
                    'associated_diseases': [d.name for d in s.diseases]
                }
                for s in results
            ]
    
    @staticmethod
    def analyze_symptoms(symptoms: list[str]) -> list[dict]:
        """Analyze symptoms and find associated diseases."""
        with db_manager.get_session() as session:
            from src.db.models import Symptom, Disease
            
            disease_matches = {}
            
            for symptom_name in symptoms:
                # Safe: use ilike with string concatenation (auto-escaped by SQLAlchemy)
                symptom = session.query(Symptom).filter(
                    Symptom.name.ilike('%' + symptom_name + '%')
                ).first()
                
                if symptom:
                    for disease in symptom.diseases:
                        if disease.id not in disease_matches:
                            disease_matches[disease.id] = {
                                'name': disease.name,
                                'severity': disease.severity,
                                'matching_symptoms': [],
                                'all_symptoms': [s.name for s in disease.symptoms]
                            }
                        disease_matches[disease.id]['matching_symptoms'].append(symptom_name)
            
            # Sort by number of matching symptoms
            results = sorted(
                disease_matches.values(),
                key=lambda x: len(x['matching_symptoms']),
                reverse=True
            )
            
            return results
    
    @staticmethod
    def search_medications(query: str, limit: int = 5) -> list[dict]:
        """Search for medications."""
        with db_manager.get_session() as session:
            from src.db.models import Medication
            from sqlalchemy import or_
            
            results = session.query(Medication).filter(
                or_(
                    Medication.name.ilike('%' + query + '%'),
                    Medication.generic_name.ilike('%' + query + '%')
                )
            ).limit(limit).all()
            
            return [
                {
                    'name': m.name,
                    'generic_name': m.generic_name,
                    'dosage': m.dosage,
                    'side_effects': m.side_effects,
                    'contraindications': m.contraindications,
                    'used_for_diseases': [d.name for d in m.diseases]
                }
                for m in results
            ]
    
    @staticmethod
    def check_medication_safety(medication_name: str, conditions: list[str] = None) -> dict:
        """Check medication safety and contraindications."""
        with db_manager.get_session() as session:
            from src.db.models import Medication
            
            med = session.query(Medication).filter(
                Medication.name.ilike('%' + medication_name + '%')
            ).first()
            
            if not med:
                return {'error': f'Medication {medication_name} not found'}
            
            warnings = []
            if med.contraindications:
                warnings.append(f"Contraindications: {med.contraindications}")
            if med.side_effects:
                warnings.append(f"Side effects: {med.side_effects}")
            
            return {
                'medication': med.name,
                'dosage': med.dosage,
                'warnings': warnings,
                'used_for': [d.name for d in med.diseases],
                'safe': len(warnings) == 0
            }


# Initialize tools
medical_tools = MedicalTools()
