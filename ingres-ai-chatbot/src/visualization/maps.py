import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium
from config.settings import GROUNDWATER_CATEGORIES
import json

class MapGenerator:
    def __init__(self):
        self.color_map = {
            'safe': 'green',
            'semi_critical': 'orange',
            'critical': 'red',
            'over_exploited': 'darkred'
        }
        
        # India center coordinates
        self.india_center = [20.5937, 78.9629]
        
    def create_groundwater_map(self, data: pd.DataFrame, zoom_level: int = 5) -> folium.Map:
        """Create interactive map showing groundwater status"""
        # Create base map
        m = folium.Map(
            location=self.india_center,
            zoom_start=zoom_level,
            tiles='OpenStreetMap'
        )
        
        if data.empty:
            return m
        
        # Filter data with valid coordinates
        valid_data = data.dropna(subset=['latitude', 'longitude'])
        
        if valid_data.empty:
            return m
        
        # Add markers for each assessment unit
        for idx, row in valid_data.iterrows():
            color = self.color_map.get(row.get('category', 'safe'), 'blue')
            
            popup_text = f"""
            <b>{row.get('state', 'Unknown')}</b><br>
            District: {row.get('district', 'Unknown')}<br>
            Block: {row.get('block', 'Unknown')}<br>
            Category: {row.get('category', 'Unknown').title()}<br>
            Extraction Stage: {row.get('stage_of_extraction', 0):.1f}%<br>
            Annual Recharge: {row.get('annual_recharge', 0):.1f} mm<br>
            Year: {row.get('assessment_year', 'Unknown')}
            """
            
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=8,
                popup=folium.Popup(popup_text, max_width=300),
                color='black',
                weight=1,
                fillColor=color,
                fillOpacity=0.7
            ).add_to(m)
        
        # Add legend
        self._add_legend(m)
        
        return m
    
    def create_choropleth_map(self, data: pd.DataFrame) -> folium.Map:
        """Create choropleth map for state-wise data"""
        # Create base map
        m = folium.Map(
            location=self.india_center,
            zoom_start=5,
            tiles='OpenStreetMap'
        )
        
        if data.empty:
            return m
        
        # Aggregate data by state
        state_data = data.groupby('state').agg({
            'stage_of_extraction': 'mean',
            'category': lambda x: x.mode().iloc[0] if not x.empty else 'safe'
        }).reset_index()
        
        # Note: For a full implementation, you would need actual GeoJSON data for Indian states
        # For now, we'll create a simpler point-based visualization
        
        for idx, row in state_data.iterrows():
            # Get approximate state center (this would ideally come from a geolocation service)
            state_coords = self._get_state_coordinates(row['state'])
            if state_coords:
                color = self._get_color_by_extraction_stage(row['stage_of_extraction'])
                
                folium.Marker(
                    location=state_coords,
                    popup=f"""
                    <b>{row['state']}</b><br>
                    Avg. Extraction: {row['stage_of_extraction']:.1f}%<br>
                    Category: {row['category'].title()}
                    """,
                    icon=folium.Icon(color=color, icon='tint')
                ).add_to(m)
        
        return m
    
    def create_cluster_map(self, data: pd.DataFrame) -> folium.Map:
        """Create map with marker clustering"""
        from folium.plugins import MarkerCluster
        
        # Create base map
        m = folium.Map(
            location=self.india_center,
            zoom_start=5,
            tiles='OpenStreetMap'
        )
        
        if data.empty:
            return m
        
        # Filter data with valid coordinates
        valid_data = data.dropna(subset=['latitude', 'longitude'])
        
        if valid_data.empty:
            return m
        
        # Create marker cluster
        marker_cluster = MarkerCluster().add_to(m)
        
        # Add markers to cluster
        for idx, row in valid_data.iterrows():
            color = self.color_map.get(row.get('category', 'safe'), 'blue')
            
            popup_text = f"""
            <b>{row.get('state', 'Unknown')}</b><br>
            District: {row.get('district', 'Unknown')}<br>
            Block: {row.get('block', 'Unknown')}<br>
            Category: {row.get('category', 'Unknown').title()}<br>
            Extraction Stage: {row.get('stage_of_extraction', 0):.1f}%
            """
            
            folium.Marker(
                location=[row['latitude'], row['longitude']],
                popup=folium.Popup(popup_text, max_width=300),
                icon=folium.Icon(color=color, icon='tint')
            ).add_to(marker_cluster)
        
        return m
    
    def create_heat_map(self, data: pd.DataFrame) -> folium.Map:
        """Create heat map based on extraction intensity"""
        from folium.plugins import HeatMap
        
        # Create base map
        m = folium.Map(
            location=self.india_center,
            zoom_start=5,
            tiles='OpenStreetMap'
        )
        
        if data.empty:
            return m
        
        # Filter data with valid coordinates
        valid_data = data.dropna(subset=['latitude', 'longitude', 'stage_of_extraction'])
        
        if valid_data.empty:
            return m
        
        # Prepare heat map data
        heat_data = []
        for idx, row in valid_data.iterrows():
            heat_data.append([
                row['latitude'],
                row['longitude'],
                row['stage_of_extraction'] / 100.0  # Normalize to 0-1
            ])
        
        # Add heat map layer
        HeatMap(
            heat_data,
            min_opacity=0.2,
            radius=20,
            blur=15,
            max_zoom=1,
        ).add_to(m)
        
        return m
    
    def _add_legend(self, m: folium.Map):
        """Add legend to map"""
        legend_html = '''
        <div style="position: fixed; 
                    bottom: 50px; left: 50px; width: 150px; height: 120px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 10px">
        <p><b>Groundwater Status</b></p>
        <p><i class="fa fa-circle" style="color:green"></i> Safe</p>
        <p><i class="fa fa-circle" style="color:orange"></i> Semi-Critical</p>
        <p><i class="fa fa-circle" style="color:red"></i> Critical</p>
        <p><i class="fa fa-circle" style="color:darkred"></i> Over-Exploited</p>
        </div>
        '''
        m.get_root().html.add_child(folium.Element(legend_html))
    
    def _get_state_coordinates(self, state_name: str) -> tuple:
        """Get approximate coordinates for Indian states"""
        # Simplified state coordinates (center points)
        state_coords = {
            'Maharashtra': [19.7515, 75.7139],
            'Karnataka': [15.3173, 75.7139],
            'Tamil Nadu': [11.1271, 78.6569],
            'Gujarat': [23.0225, 72.5714],
            'Rajasthan': [27.0238, 74.2179],
            'Punjab': [31.1471, 75.3412],
            'Haryana': [29.0588, 76.0856],
            'Uttar Pradesh': [26.8467, 80.9462],
            'Madhya Pradesh': [22.9734, 78.6569],
            'West Bengal': [22.9868, 87.8550],
            'Andhra Pradesh': [15.9129, 79.7400],
            'Telangana': [18.1124, 79.0193],
            'Kerala': [10.8505, 76.2711],
            'Odisha': [20.9517, 85.0985],
            'Bihar': [25.0961, 85.3131],
            'Jharkhand': [23.6102, 85.2799],
            'Assam': [26.2006, 92.9376],
            'Chhattisgarh': [21.2787, 81.8661],
            'Himachal Pradesh': [31.1048, 77.1734],
            'Uttarakhand': [30.0668, 79.0193],
            'Jammu and Kashmir': [34.0837, 74.7973],
            'Goa': [15.2993, 74.1240],
            'Manipur': [24.6637, 93.9063],
            'Meghalaya': [25.4670, 91.3662],
            'Tripura': [23.9408, 91.9882],
            'Mizoram': [23.1645, 92.9376],
            'Arunachal Pradesh': [28.2180, 94.7278],
            'Nagaland': [26.1584, 94.5624],
            'Sikkim': [27.5330, 88.5122]
        }
        
        return state_coords.get(state_name)
    
    def _get_color_by_extraction_stage(self, extraction_stage: float) -> str:
        """Get color based on extraction stage"""
        if extraction_stage < 70:
            return 'green'
        elif extraction_stage < 90:
            return 'orange'
        elif extraction_stage < 100:
            return 'red'
        else:
            return 'darkred'
