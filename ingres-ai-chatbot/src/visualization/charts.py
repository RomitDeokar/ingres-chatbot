import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import streamlit as st
from config.settings import GROUNDWATER_CATEGORIES

class ChartGenerator:
    def __init__(self):
        self.color_map = {
            'safe': '#28a745',
            'semi_critical': '#ffc107',
            'critical': '#fd7e14',
            'over_exploited': '#dc3545'
        }
    
    def create_status_pie_chart(self, data: pd.DataFrame) -> go.Figure:
        """Create pie chart for groundwater status distribution"""
        if data.empty:
            return self._create_empty_chart("No data available")
        
        category_counts = data['category'].value_counts()
        
        fig = px.pie(
            values=category_counts.values,
            names=category_counts.index,
            title="Groundwater Status Distribution",
            color=category_counts.index,
            color_discrete_map=self.color_map
        )
        
        fig.update_layout(
            height=400,
            showlegend=True,
            title_x=0.5
        )
        
        return fig
    
    def create_state_wise_bar_chart(self, data: pd.DataFrame) -> go.Figure:
        """Create bar chart for state-wise groundwater extraction"""
        if data.empty:
            return self._create_empty_chart("No data available")
        
        state_avg = data.groupby('state')['stage_of_extraction'].mean().sort_values(ascending=True)
        
        # Assign colors based on extraction stage
        colors = []
        for value in state_avg.values:
            if value < 70:
                colors.append(self.color_map['safe'])
            elif value < 90:
                colors.append(self.color_map['semi_critical'])
            elif value < 100:
                colors.append(self.color_map['critical'])
            else:
                colors.append(self.color_map['over_exploited'])
        
        fig = px.bar(
            x=state_avg.values,
            y=state_avg.index,
            orientation='h',
            title="State-wise Average Groundwater Extraction (%)",
            labels={'x': 'Stage of Extraction (%)', 'y': 'State'},
            color=colors
        )
        
        fig.update_layout(
            height=max(400, len(state_avg) * 30),
            showlegend=False,
            title_x=0.5
        )
        
        # Add threshold lines
        fig.add_vline(x=70, line_dash="dash", line_color="orange", annotation_text="Semi-Critical (70%)")
        fig.add_vline(x=90, line_dash="dash", line_color="red", annotation_text="Critical (90%)")
        fig.add_vline(x=100, line_dash="dash", line_color="darkred", annotation_text="Over-exploited (100%)")
        
        return fig
    
    def create_trend_line_chart(self, data: pd.DataFrame) -> go.Figure:
        """Create line chart for trend analysis"""
        if data.empty or 'assessment_year' not in data.columns:
            return self._create_empty_chart("No temporal data available")
        
        # Group by year and calculate average extraction stage
        yearly_trend = data.groupby('assessment_year').agg({
            'stage_of_extraction': 'mean',
            'annual_recharge': 'mean',
            'total_extraction': 'mean'
        }).reset_index()
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Groundwater Extraction Trend', 'Recharge vs Extraction'),
            vertical_spacing=0.1
        )
        
        # Extraction trend
        fig.add_trace(
            go.Scatter(
                x=yearly_trend['assessment_year'],
                y=yearly_trend['stage_of_extraction'],
                mode='lines+markers',
                name='Stage of Extraction (%)',
                line=dict(color='blue', width=3)
            ),
            row=1, col=1
        )
        
        # Recharge vs Extraction
        fig.add_trace(
            go.Scatter(
                x=yearly_trend['assessment_year'],
                y=yearly_trend['annual_recharge'],
                mode='lines+markers',
                name='Annual Recharge (mm)',
                line=dict(color='green', width=2)
            ),
            row=2, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=yearly_trend['assessment_year'],
                y=yearly_trend['total_extraction'],
                mode='lines+markers',
                name='Total Extraction (MCM)',
                line=dict(color='red', width=2),
                yaxis='y2'
            ),
            row=2, col=1
        )
        
        fig.update_layout(
            height=600,
            title_text="Groundwater Trends Over Time",
            showlegend=True,
            title_x=0.5
        )
        
        return fig
    
    def create_extraction_vs_recharge_scatter(self, data: pd.DataFrame) -> go.Figure:
        """Create scatter plot of extraction vs recharge"""
        if data.empty:
            return self._create_empty_chart("No data available")
        
        fig = px.scatter(
            data,
            x='annual_recharge',
            y='total_extraction',
            color='category',
            size='stage_of_extraction',
            hover_data=['state', 'district', 'block'],
            title="Groundwater Extraction vs Annual Recharge",
            labels={
                'annual_recharge': 'Annual Recharge (mm)',
                'total_extraction': 'Total Extraction (MCM)',
                'category': 'Groundwater Category'
            },
            color_discrete_map=self.color_map
        )
        
        fig.update_layout(
            height=500,
            title_x=0.5
        )
        
        return fig
    
    def create_heatmap(self, data: pd.DataFrame) -> go.Figure:
        """Create heatmap for state-year extraction data"""
        if data.empty or 'assessment_year' not in data.columns:
            return self._create_empty_chart("No temporal data available")
        
        # Pivot data for heatmap
        heatmap_data = data.pivot_table(
            values='stage_of_extraction',
            index='state',
            columns='assessment_year',
            aggfunc='mean'
        )
        
        fig = px.imshow(
            heatmap_data,
            title="State-wise Groundwater Extraction Heatmap (%)",
            labels=dict(x="Assessment Year", y="State", color="Extraction %"),
            aspect="auto",
            color_continuous_scale="RdYlGn_r"
        )
        
        fig.update_layout(
            height=max(400, len(heatmap_data) * 25),
            title_x=0.5
        )
        
        return fig
    
    def create_comparison_chart(self, data: pd.DataFrame, comparison_field: str) -> go.Figure:
        """Create comparison chart for multiple entities"""
        if data.empty:
            return self._create_empty_chart("No data available")
        
        comparison_data = data.groupby(comparison_field).agg({
            'stage_of_extraction': 'mean',
            'annual_recharge': 'mean',
            'total_extraction': 'mean'
        }).reset_index()
        
        fig = make_subplots(
            rows=1, cols=3,
            subplot_titles=('Extraction Stage (%)', 'Annual Recharge (mm)', 'Total Extraction (MCM)'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Extraction stage
        fig.add_trace(
            go.Bar(
                x=comparison_data[comparison_field],
                y=comparison_data['stage_of_extraction'],
                name='Extraction %',
                marker_color='lightblue'
            ),
            row=1, col=1
        )
        
        # Annual recharge
        fig.add_trace(
            go.Bar(
                x=comparison_data[comparison_field],
                y=comparison_data['annual_recharge'],
                name='Recharge',
                marker_color='lightgreen'
            ),
            row=1, col=2
        )
        
        # Total extraction
        fig.add_trace(
            go.Bar(
                x=comparison_data[comparison_field],
                y=comparison_data['total_extraction'],
                name='Extraction',
                marker_color='lightcoral'
            ),
            row=1, col=3
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            title_text=f"Comparison by {comparison_field.title()}",
            title_x=0.5
        )
        
        return fig
    
    def create_gauge_chart(self, value: float, title: str) -> go.Figure:
        """Create gauge chart for single value display"""
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = value,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': title},
            delta = {'reference': 100},
            gauge = {
                'axis': {'range': [None, 150]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 70], 'color': "lightgreen"},
                    {'range': [70, 90], 'color': "yellow"},
                    {'range': [90, 100], 'color': "orange"},
                    {'range': [100, 150], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 100
                }
            }
        ))
        
        fig.update_layout(height=300)
        return fig
    
    def _create_empty_chart(self, message: str) -> go.Figure:
        """Create empty chart with message"""
        fig = go.Figure()
        fig.add_annotation(
            x=0.5, y=0.5,
            text=message,
            showarrow=False,
            font=dict(size=16),
            xref="paper",
            yref="paper"
        )
        fig.update_layout(
            height=400,
            xaxis=dict(visible=False),
            yaxis=dict(visible=False)
        )
        return fig
