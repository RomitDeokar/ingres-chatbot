import pandas as pd
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine, and_, or_
from config.database import GroundwaterAssessment, HistoricalData, init_database
from config.settings import DATABASE_URL
from typing import Optional, List, Dict

class DatabaseManager:
    def __init__(self):
        self.engine = init_database()
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
    def get_state_data(self, state: str, start_year: Optional[int] = None, end_year: Optional[int] = None) -> pd.DataFrame:
        """Get groundwater data for a specific state"""
        query = self.session.query(GroundwaterAssessment).filter(
            GroundwaterAssessment.state.ilike(f'%{state}%')
        )
        
        if start_year:
            query = query.filter(GroundwaterAssessment.assessment_year >= start_year)
        if end_year:
            query = query.filter(GroundwaterAssessment.assessment_year <= end_year)
        
        results = query.all()
        return self._convert_to_dataframe(results)
    
    def get_district_data(self, district: str, start_year: Optional[int] = None, end_year: Optional[int] = None) -> pd.DataFrame:
        """Get groundwater data for a specific district"""
        query = self.session.query(GroundwaterAssessment).filter(
            GroundwaterAssessment.district.ilike(f'%{district}%')
        )
        
        if start_year:
            query = query.filter(GroundwaterAssessment.assessment_year >= start_year)
        if end_year:
            query = query.filter(GroundwaterAssessment.assessment_year <= end_year)
        
        results = query.all()
        return self._convert_to_dataframe(results)
    
    def get_block_data(self, block: str, start_year: Optional[int] = None, end_year: Optional[int] = None) -> pd.DataFrame:
        """Get groundwater data for a specific block"""
        query = self.session.query(GroundwaterAssessment).filter(
            GroundwaterAssessment.block.ilike(f'%{block}%')
        )
        
        if start_year:
            query = query.filter(GroundwaterAssessment.assessment_year >= start_year)
        if end_year:
            query = query.filter(GroundwaterAssessment.assessment_year <= end_year)
        
        results = query.all()
        return self._convert_to_dataframe(results)
    
    def get_category_data(self, category: str, year: Optional[int] = None) -> pd.DataFrame:
        """Get data for a specific groundwater category"""
        query = self.session.query(GroundwaterAssessment).filter(
            GroundwaterAssessment.category == category
        )
        
        if year:
            query = query.filter(GroundwaterAssessment.assessment_year == year)
        
        results = query.all()
        return self._convert_to_dataframe(results)
    
    def get_summary_data(self, year: Optional[int] = None) -> pd.DataFrame:
        """Get summary data for all states"""
        query = self.session.query(GroundwaterAssessment)
        
        if year:
            query = query.filter(GroundwaterAssessment.assessment_year == year)
        else:
            # Get latest year data
            latest_year = self.session.query(GroundwaterAssessment.assessment_year).order_by(
                GroundwaterAssessment.assessment_year.desc()
            ).first()
            if latest_year:
                query = query.filter(GroundwaterAssessment.assessment_year == latest_year[0])
        
        results = query.all()
        return self._convert_to_dataframe(results)
    
    def get_comparison_data(self, locations: List[str], location_type: str = 'state') -> pd.DataFrame:
        """Get comparison data for multiple locations"""
        if location_type == 'state':
            query = self.session.query(GroundwaterAssessment).filter(
                GroundwaterAssessment.state.in_(locations)
            )
        elif location_type == 'district':
            query = self.session.query(GroundwaterAssessment).filter(
                GroundwaterAssessment.district.in_(locations)
            )
        else:
            query = self.session.query(GroundwaterAssessment).filter(
                GroundwaterAssessment.block.in_(locations)
            )
        
        results = query.all()
        return self._convert_to_dataframe(results)
    
    def get_historical_trends(self, location_id: str, years: int = 5) -> pd.DataFrame:
        """Get historical trends for a location"""
        query = self.session.query(HistoricalData).filter(
            HistoricalData.location_id == location_id
        ).order_by(HistoricalData.year.desc(), HistoricalData.month.desc()).limit(years * 12)
        
        results = query.all()
        return self._convert_historical_to_dataframe(results)
    
    def search_locations(self, search_term: str) -> Dict[str, List[str]]:
        """Search for locations by name"""
        results = {
            'states': [],
            'districts': [],
            'blocks': []
        }
        
        # Search states
        state_query = self.session.query(GroundwaterAssessment.state.distinct()).filter(
            GroundwaterAssessment.state.ilike(f'%{search_term}%')
        )
        results['states'] = [row[0] for row in state_query.all()]
        
        # Search districts
        district_query = self.session.query(GroundwaterAssessment.district.distinct()).filter(
            GroundwaterAssessment.district.ilike(f'%{search_term}%')
        )
        results['districts'] = [row[0] for row in district_query.all()]
        
        # Search blocks
        block_query = self.session.query(GroundwaterAssessment.block.distinct()).filter(
            GroundwaterAssessment.block.ilike(f'%{search_term}%')
        )
        results['blocks'] = [row[0] for row in block_query.all()]
        
        return results
    
    def get_statistics(self) -> Dict:
        """Get overall statistics"""
        total_assessments = self.session.query(GroundwaterAssessment).count()
        
        # Category distribution
        category_stats = {}
        categories = self.session.query(GroundwaterAssessment.category.distinct()).all()
        for category in categories:
            if category[0]:
                count = self.session.query(GroundwaterAssessment).filter(
                    GroundwaterAssessment.category == category[0]
                ).count()
                category_stats[category[0]] = count
        
        # State coverage
        state_count = self.session.query(GroundwaterAssessment.state.distinct()).count()
        
        # Year range
        year_range = self.session.query(
            GroundwaterAssessment.assessment_year
        ).order_by(GroundwaterAssessment.assessment_year).all()
        
        min_year = year_range[0][0] if year_range else None
        max_year = year_range[-1][0] if year_range else None
        
        return {
            'total_assessments': total_assessments,
            'category_distribution': category_stats,
            'states_covered': state_count,
            'year_range': (min_year, max_year),
            'latest_data_year': max_year
        }
    
    def _convert_to_dataframe(self, results: List[GroundwaterAssessment]) -> pd.DataFrame:
        """Convert SQLAlchemy results to pandas DataFrame"""
        data = []
        for result in results:
            data.append({
                'id': result.id,
                'state': result.state,
                'district': result.district,
                'block': result.block,
                'assessment_year': result.assessment_year,
                'annual_recharge': result.annual_recharge,
                'extractable_resource': result.extractable_resource,
                'total_extraction': result.total_extraction,
                'stage_of_extraction': result.stage_of_extraction,
                'category': result.category,
                'latitude': result.latitude,
                'longitude': result.longitude,
                'created_at': result.created_at
            })
        return pd.DataFrame(data)
    
    def _convert_historical_to_dataframe(self, results: List[HistoricalData]) -> pd.DataFrame:
        """Convert historical data to pandas DataFrame"""
        data = []
        for result in results:
            data.append({
                'location_id': result.location_id,
                'year': result.year,
                'month': result.month,
                'groundwater_level': result.groundwater_level,
                'rainfall': result.rainfall,
                'temperature': result.temperature,
                'extraction_rate': result.extraction_rate
            })
        return pd.DataFrame(data)
    
    def close(self):
        """Close database session"""
        self.session.close()
