"""Unit tests for medical RAG system."""

import unittest
from src.tools.medical_tools import MedicalTools
from src.db import db_manager


class TestMedicalTools(unittest.TestCase):
    """Test medical tools."""
    
    @classmethod
    def setUpClass(cls):
        """Initialize test database."""
        db_manager.init_db()
        with db_manager.get_session() as session:
            db_manager.add_medical_data(session)
    
    def test_search_diseases(self):
        """Test disease search."""
        results = MedicalTools.search_diseases("pneumonia")
        self.assertTrue(len(results) > 0)
        self.assertEqual(results[0]["name"], "Pneumonia")
    
    def test_get_disease_details(self):
        """Test disease details lookup."""
        result = MedicalTools.get_disease_details("Pneumonia")
        self.assertIsNotNone(result)
        self.assertEqual(result["name"], "Pneumonia")
        self.assertTrue(len(result["symptoms"]) > 0)
    
    def test_search_medications(self):
        """Test medication search."""
        results = MedicalTools.search_medications("amoxicillin")
        self.assertTrue(len(results) > 0)
        self.assertEqual(results[0]["name"], "Amoxicillin")
    
    def test_analyze_symptoms(self):
        """Test symptom analysis."""
        results = MedicalTools.analyze_symptoms(["Fever", "Cough"])
        self.assertTrue(len(results) > 0)


if __name__ == "__main__":
    unittest.main()
