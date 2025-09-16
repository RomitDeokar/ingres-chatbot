import re
import pandas as pd
from typing import Dict, List, Tuple, Optional
from config.settings import INDIAN_STATES, GROUNDWATER_CATEGORIES
from src.data.database_manager import DatabaseManager

class QueryProcessor:
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.location_patterns = self._build_location_patterns()
        self.query_types = {
            'status': ['status', 'condition', 'category', 'stage', 'extraction'],
            'historical': ['historical', 'history', 'trend', 'past', 'previous'],
            'comparison': ['compare', 'versus', 'vs', 'difference', 'between'],
            'data': ['data', 'information', 'details', 'report', 'statistics'],
            'visualization': ['show', 'plot', 'chart', 'graph', 'visualize', 'map'],
            'export': ['export', 'download', 'save', 'generate report']
        }
    
    def _build_location_patterns(self):
        """Build regex patterns for location extraction"""
        patterns = {}
        # State patterns
        state_pattern = '|'.join([state.lower() for state in INDIAN_STATES])
        patterns['state'] = rf'\b({state_pattern})\b'
        
        # Common district/block keywords
        patterns['district'] = r'\b(\w+)\s+district\b|\bdistrict\s+(\w+)\b'
        patterns['block'] = r'\b(\w+)\s+block\b|\bblock\s+(\w+)\b'
        patterns['mandal'] = r'\b(\w+)\s+mandal\b|\bmandal\s+(\w+)\b'
        patterns['taluk'] = r'\b(\w+)\s+taluk\b|\btaluk\s+(\w+)\b'
        
        return patterns
    
    def process_query(self, query: str) -> Dict:
        """Process natural language query and extract structured information"""
        query_lower = query.lower()
        
        result = {
            'original_query': query,
            'intent': self._detect_intent(query_lower),
            'locations': self._extract_locations(query_lower),
            'time_range': self._extract_time_range(query_lower),
            'parameters': self._extract_parameters(query_lower),
            'data_context': None,
            'suggested_actions': []
        }
        
        # Get relevant data based on extracted information
        result['data_context'] = self._get_relevant_data(result)
        result['suggested_actions'] = self._suggest_actions(result)
        
        return result
    
    def _detect_intent(self, query: str) -> str:
        """Detect the main intent of the query"""
        for intent, keywords in self.query_types.items():
            if any(keyword in query for keyword in keywords):
                return intent
        return 'general'
    
    def _extract_locations(self, query: str) -> Dict[str, List[str]]:
        """Extract location information from query"""
        locations = {
            'states': [],
            'districts': [],
            'blocks': [],
            'mandals': [],
            'taluks': []
        }
        
        # Extract states
        state_match = re.search(self.location_patterns['state'], query)
        if state_match:
            state = state_match.group(1).title()
            # Find exact match from INDIAN_STATES
            for s in INDIAN_STATES:
                if s.lower() == state.lower():
                    locations['states'].append(s)
                    break
        
        # Extract districts
        district_matches = re.findall(self.location_patterns['district'], query)
        for match in district_matches:
            district = (match[0] or match[1]).title()
            if district:
                locations['districts'].append(district)
        
        # Extract blocks
        block_matches = re.findall(self.location_patterns['block'], query)
        for match in block_matches:
            block = (match[0] or match[1]).title()
            if block:
                locations['blocks'].append(block)
        
        return locations
    
    def _extract_time_range(self, query: str) -> Dict[str, Optional[int]]:
        """Extract time range from query"""
        time_range = {'start_year': None, 'end_year': None}
        
        # Look for year patterns
        year_pattern = r'\b(20[0-9]{2})\b'
        years = re.findall(year_pattern, query)
        
        if years:
            years = [int(year) for year in years]
            years.sort()
            time_range['start_year'] = years[0]
            if len(years) > 1:
                time_range['end_year'] = years[-1]
            else:
                time_range['end_year'] = years[0]
        
        # Look for relative time expressions
        if 'last year' in query or 'previous year' in query:
            import datetime
            current_year = datetime.datetime.now().year
            time_range['start_year'] = current_year - 1
            time_range['end_year'] = current_year - 1
        elif 'last 5 years' in query or 'past 5 years' in query:
            import datetime
            current_year = datetime.datetime.now().year
            time_range['start_year'] = current_year - 5
            time_range['end_year'] = current_year - 1
        
        return time_range
    
    def _extract_parameters(self, query: str) -> List[str]:
        """Extract specific parameters mentioned in query"""
        parameters = []
        
        parameter_keywords = {
            'recharge': ['recharge', 'recharging', 'replenishment'],
            'extraction': ['extraction', 'withdrawl', 'pumping', 'usage'],
            'stage': ['stage', 'percentage', 'level'],
            'category': ['category', 'classification', 'status'],
            'resource': ['resource', 'availability', 'reserve'],
            'rainfall': ['rainfall', 'precipitation', 'monsoon'],
            'temperature': ['temperature', 'climate'],
            'depth': ['depth', 'level', 'water table']
        }
        
        for param, keywords in parameter_keywords.items():
            if any(keyword in query for keyword in keywords):
                parameters.append(param)
        
        return parameters
    
    def _get_relevant_data(self, query_info: Dict) -> Optional[str]:
        """Get relevant data based on query information"""
        try:
            locations = query_info['locations']
            time_range = query_info['time_range']
            intent = query_info['intent']
            
            if locations['states']:
                # Get data for specific state
                state = locations['states'][0]
                data = self.db_manager.get_state_data(
                    state=state,
                    start_year=time_range.get('start_year'),
                    end_year=time_range.get('end_year')
                )
                return self._format_data_context(data, intent)
            elif locations['districts']:
                # Get data for specific district
                district = locations['districts'][0]
                data = self.db_manager.get_district_data(
                    district=district,
                    start_year=time_range.get('start_year'),
                    end_year=time_range.get('end_year')
                )
                return self._format_data_context(data, intent)
            else:
                # Get general summary data
                data = self.db_manager.get_summary_data()
                return self._format_data_context(data, intent)
                
        except Exception as e:
            return f"Error retrieving data: {str(e)}"
    
    def _format_data_context(self, data: pd.DataFrame, intent: str) -> str:
        """Format data into context string for AI model"""
        if data.empty:
            return "No data found for the specified criteria."
        
        if intent == 'status':
            # Format status information
            safe_count = len(data[data['category'] == 'safe'])
            critical_count = len(data[data['category'] == 'critical'])
            over_exploited_count = len(data[data['category'] == 'over_exploited'])
            
            context = f"""
            Groundwater Status Summary:
            - Safe units: {safe_count}
            - Critical units: {critical_count}
            - Over-exploited units: {over_exploited_count}
            - Average stage of extraction: {data['stage_of_extraction'].mean():.1f}%
            """
        
        elif intent == 'historical':
            # Format historical trend information
            if 'assessment_year' in data.columns:
                yearly_avg = data.groupby('assessment_year')['stage_of_extraction'].mean()
                context = f"""
                Historical Trend:
                Recent years average stage of extraction:
                {yearly_avg.to_string()}
                """
            else:
                context = "Historical data available for analysis."
        
        elif intent == 'comparison':
            # Format comparison data
            if 'state' in data.columns:
                state_summary = data.groupby('state').agg({
                    'stage_of_extraction': 'mean',
                    'category': lambda x: x.mode().iloc[0] if not x.empty else 'unknown'
                })
                context = f"""
                Comparison Summary:
                {state_summary.to_string()}
                """
            else:
                context = "Comparison data available."
        
        else:
            # General data summary
            context = f"""
            Data Summary:
            - Total records: {len(data)}
            - Average annual recharge: {data['annual_recharge'].mean():.1f} mm
            - Average extraction stage: {data['stage_of_extraction'].mean():.1f}%
            - Location coverage: {data['state'].nunique() if 'state' in data.columns else 'Multiple'} states
            """
        
        return context.strip()
    
    def _suggest_actions(self, query_info: Dict) -> List[str]:
        """Suggest relevant actions based on query"""
        actions = []
        intent = query_info['intent']
        
        if intent == 'visualization':
            actions.append("Show interactive charts and maps")
            actions.append("Generate trend analysis graphs")
        
        if intent == 'export':
            actions.append("Export data to CSV format")
            actions.append("Generate PDF report")
        
        if intent == 'comparison':
            actions.append("Create comparative charts")
            actions.append("Show side-by-side analysis")
        
        if query_info['locations']['states']:
            actions.append("Drill down to district level")
            actions.append("Show state-wise detailed map")
        
        return actions
