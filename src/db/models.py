"""Database models and initialization for medical knowledge base."""

from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, Table, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

# Association table for many-to-many relationships
disease_symptom = Table(
    'disease_symptom',
    Base.metadata,
    Column('disease_id', Integer, ForeignKey('diseases.id')),
    Column('symptom_id', Integer, ForeignKey('symptoms.id'))
)

disease_treatment = Table(
    'disease_treatment',
    Base.metadata,
    Column('disease_id', Integer, ForeignKey('diseases.id')),
    Column('treatment_id', Integer, ForeignKey('treatments.id'))
)

disease_medication = Table(
    'disease_medication',
    Base.metadata,
    Column('disease_id', Integer, ForeignKey('diseases.id')),
    Column('medication_id', Integer, ForeignKey('medications.id'))
)


class Disease(Base):
    """Medical disease entity."""
    __tablename__ = 'diseases'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=False)
    icd_code = Column(String(20), unique=True, nullable=True)
    severity = Column(String(50), default='moderate')
    prevalence = Column(String(100), nullable=True)
    
    # Relationships
    symptoms = relationship("Symptom", secondary=disease_symptom, back_populates="diseases")
    treatments = relationship("Treatment", secondary=disease_treatment, back_populates="diseases")
    medications = relationship("Medication", secondary=disease_medication, back_populates="diseases")
    complications = relationship("Complication", back_populates="disease")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Symptom(Base):
    """Medical symptom entity."""
    __tablename__ = 'symptoms'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=False)
    severity = Column(String(50), default='mild')
    body_system = Column(String(100), nullable=True)
    
    # Relationships
    diseases = relationship("Disease", secondary=disease_symptom, back_populates="symptoms")
    
    created_at = Column(DateTime, default=datetime.utcnow)


class Treatment(Base):
    """Medical treatment entity."""
    __tablename__ = 'treatments'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=False)
    type = Column(String(100), nullable=True)  # e.g., "surgical", "therapy", "lifestyle"
    duration = Column(String(100), nullable=True)
    effectiveness = Column(Float, nullable=True)
    
    # Relationships
    diseases = relationship("Disease", secondary=disease_treatment, back_populates="treatments")
    
    created_at = Column(DateTime, default=datetime.utcnow)


class Medication(Base):
    """Medication entity."""
    __tablename__ = 'medications'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    generic_name = Column(String(255), nullable=True)
    description = Column(Text, nullable=False)
    dosage = Column(String(100), nullable=True)
    side_effects = Column(Text, nullable=True)
    contraindications = Column(Text, nullable=True)
    
    # Relationships
    diseases = relationship("Disease", secondary=disease_medication, back_populates="medications")
    
    created_at = Column(DateTime, default=datetime.utcnow)


class Complication(Base):
    """Complications of diseases."""
    __tablename__ = 'complications'
    
    id = Column(Integer, primary_key=True)
    disease_id = Column(Integer, ForeignKey('diseases.id'), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(String(50), default='moderate')
    
    # Relationships
    disease = relationship("Disease", back_populates="complications")
    
    created_at = Column(DateTime, default=datetime.utcnow)


class MedicalArticle(Base):
    """Medical research articles and documents."""
    __tablename__ = 'medical_articles'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(500), nullable=False, index=True)
    content = Column(Text, nullable=False)
    author = Column(String(255), nullable=True)
    source = Column(String(255), nullable=True)
    publication_date = Column(DateTime, nullable=True)
    relevance_score = Column(Float, default=0.0)
    embedded = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
