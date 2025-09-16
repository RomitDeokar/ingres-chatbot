import sqlite3
import pandas as pd
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config.settings import DATABASE_URL
import os

Base = declarative_base()

class GroundwaterAssessment(Base):
    __tablename__ = 'groundwater_assessments'
    
    id = Column(Integer, primary_key=True)
    state = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)
    block = Column(String(100), nullable=False)
    assessment_year = Column(Integer, nullable=False)
    annual_recharge = Column(Float)
    extractable_resource = Column(Float)
    total_extraction = Column(Float)
    stage_of_extraction = Column(Float)
    category = Column(String(50))
    latitude = Column(Float)
    longitude = Column(Float)
    created_at = Column(DateTime)

class HistoricalData(Base):
    __tablename__ = 'historical_data'
    
    id = Column(Integer, primary_key=True)
    location_id = Column(String(100), nullable=False)
    year = Column(Integer, nullable=False)
    month = Column(Integer)
    groundwater_level = Column(Float)
    rainfall = Column(Float)
    temperature = Column(Float)
    extraction_rate = Column(Float)

def init_database():
    """Initialize the database and create tables"""
    # Ensure directory exists
    db_dir = os.path.dirname(DATABASE_URL.replace('sqlite:///', ''))
    os.makedirs(db_dir, exist_ok=True)
    
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(engine)
    return engine

def get_session():
    """Get database session"""
    engine = init_database()
    Session = sessionmaker(bind=engine)
    return Session()

def create_sample_data():
    """Create sample data for demonstration"""
    import random
    from datetime import datetime, timedelta
    
    session = get_session()
    
    # Check if data already exists
    if session.query(GroundwaterAssessment).count() > 0:
        session.close()
        return
    
    # Sample data for different states
    states_data = [
        {'state': 'Maharashtra', 'districts': ['Mumbai', 'Pune', 'Nagpur', 'Nashik', 'Aurangabad']},
        {'state': 'Karnataka', 'districts': ['Bangalore', 'Mysore', 'Hubli', 'Belgaum', 'Mangalore']},
        {'state': 'Tamil Nadu', 'districts': ['Chennai', 'Coimbatore', 'Madurai', 'Salem', 'Tiruchirappalli']},
        {'state': 'Gujarat', 'districts': ['Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Bhavnagar']},
        {'state': 'Rajasthan', 'districts': ['Jaipur', 'Jodhpur', 'Udaipur', 'Kota', 'Bikaner']},
        {'state': 'Punjab', 'districts': ['Amritsar', 'Ludhiana', 'Jalandhar', 'Patiala', 'Bathinda']},
        {'state': 'Haryana', 'districts': ['Gurgaon', 'Faridabad', 'Panipat', 'Ambala', 'Karnal']},
        {'state': 'Uttar Pradesh', 'districts': ['Lucknow', 'Kanpur', 'Ghaziabad', 'Agra', 'Meerut']}
    ]
    
    categories = ['safe', 'semi_critical', 'critical', 'over_exploited']
    
    for state_info in states_data:
        state = state_info['state']
        for district in state_info['districts']:
            for block_num in range(1, 4):  # 3 blocks per district
                block = f"{district}_Block_{block_num}"
                
                for year in range(2020, 2025):
                    # Generate realistic groundwater data
                    annual_recharge = random.uniform(50, 200)  # mm
                    extractable_resource = random.uniform(100, 500)  # MCM
                    total_extraction = random.uniform(50, 600)  # MCM
                    stage_of_extraction = (total_extraction / extractable_resource) * 100
                    
                    # Determine category based on stage of extraction
                    if stage_of_extraction < 70:
                        category = 'safe'
                    elif stage_of_extraction < 90:
                        category = 'semi_critical'
                    elif stage_of_extraction < 100:
                        category = 'critical'
                    else:
                        category = 'over_exploited'
                    
                    # Random coordinates (rough estimates for Indian states)
                    base_coords = {
                        'Maharashtra': (19.7515, 75.7139),
                        'Karnataka': (15.3173, 75.7139),
                        'Tamil Nadu': (11.1271, 78.6569),
                        'Gujarat': (23.0225, 72.5714),
                        'Rajasthan': (27.0238, 74.2179),
                        'Punjab': (31.1471, 75.3412),
                        'Haryana': (29.0588, 76.0856),
                        'Uttar Pradesh': (26.8467, 80.9462)
                    }
                    
                    base_lat, base_lon = base_coords.get(state, (20.0, 77.0))
                    latitude = base_lat + random.uniform(-2, 2)
                    longitude = base_lon + random.uniform(-2, 2)
                    
                    assessment = GroundwaterAssessment(
                        state=state,
                        district=district,
                        block=block,
                        assessment_year=year,
                        annual_recharge=annual_recharge,
                        extractable_resource=extractable_resource,
                        total_extraction=total_extraction,
                        stage_of_extraction=stage_of_extraction,
                        category=category,
                        latitude=latitude,
                        longitude=longitude,
                        created_at=datetime.now()
                    )
                    session.add(assessment)
    
    # Create historical data
    for i in range(1000):  # 1000 historical records
        location_id = f"LOC_{random.randint(1, 100)}"
        year = random.randint(2015, 2024)
        month = random.randint(1, 12)
        
        historical = HistoricalData(
            location_id=location_id,
            year=year,
            month=month,
            groundwater_level=random.uniform(1, 50),  # meters below ground level
            rainfall=random.uniform(0, 300),  # mm
            temperature=random.uniform(15, 45),  # Celsius
            extraction_rate=random.uniform(10, 100)  # liters per second
        )
        session.add(historical)
    
    session.commit()
    session.close()
    print("Sample data created successfully!")

if __name__ == "__main__":
    create_sample_data()
