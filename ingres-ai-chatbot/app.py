import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
import io

# Set page config
st.set_page_config(
    page_title="INGRES AI ChatBot",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import custom modules
try:
    from src.chatbot.ollama_client import OllamaClient, get_fallback_response
    from src.chatbot.query_processor import QueryProcessor
    from src.data.database_manager import DatabaseManager
    from src.visualization.charts import ChartGenerator
    from src.translation.translator import TranslationService, create_language_selector, get_localized_text
    from config.settings import SAMPLE_QUERIES, APP_TITLE, APP_DESCRIPTION
    from config.database import create_sample_data
except ImportError as e:
    st.error(f"Import error: {e}")
    st.stop()

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'selected_language' not in st.session_state:
    st.session_state.selected_language = 'en'
if 'translator' not in st.session_state:
    st.session_state.translator = TranslationService()
if 'db_initialized' not in st.session_state:
    st.session_state.db_initialized = False

# Initialize services
@st.cache_resource
def initialize_services():
    """Initialize all services"""
    try:
        # Initialize database and create sample data
        create_sample_data()
        
        # Initialize services
        ollama_client = OllamaClient()
        query_processor = QueryProcessor()
        db_manager = DatabaseManager()
        chart_generator = ChartGenerator()
        
        return ollama_client, query_processor, db_manager, chart_generator
    except Exception as e:
        st.error(f"Error initializing services: {e}")
        return None, None, None, None

# Custom CSS
st.markdown("""
<style>
.main-header {
    text-align: center;
    color: #1f77b4;
    margin-bottom: 30px;
}

.chat-message {
    padding: 1rem;
    border-radius: 10px;
    margin-bottom: 1rem;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.user-message {
    background-color: #e3f2fd;
    border-left: 4px solid #2196f3;
}

.bot-message {
    background-color: #f1f8e9;
    border-left: 4px solid #4caf50;
}

.stat-card {
    background-color: #f8f9fa;
    padding: 20px;
    border-radius: 10px;
    text-align: center;
    margin: 10px 0;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.sample-query {
    background-color: #fff3e0;
    padding: 10px;
    border-radius: 5px;
    margin: 5px 0;
    border-left: 3px solid #ff9800;
    cursor: pointer;
}

.sample-query:hover {
    background-color: #ffe0b2;
}
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function"""
    
    # Initialize services
    ollama_client, query_processor, db_manager, chart_generator = initialize_services()
    
    if not all([ollama_client, query_processor, db_manager, chart_generator]):
        st.error("Failed to initialize services. Please check your configuration.")
        return
    
    # Language selector in sidebar
    with st.sidebar:
        st.session_state.selected_language = create_language_selector()
        translator = st.session_state.translator
        
        # Get localized text
        ui_text = translator.get_ui_translations(st.session_state.selected_language)
        
        st.markdown("---")
        
        # Sample queries
        st.subheader(ui_text['sample_queries'])
        for query in SAMPLE_QUERIES[:5]:  # Show first 5 sample queries
            if st.button(query, key=f"sample_{query}", help="Click to use this query"):
                st.session_state.current_query = query
                st.rerun()
        
        st.markdown("---")
        
        # Statistics
        st.subheader("📊 Quick Stats")
        try:
            stats = db_manager.get_statistics()
            st.metric("Total Assessments", stats['total_assessments'])
            st.metric("States Covered", stats['states_covered'])
            st.metric("Latest Data Year", stats['latest_data_year'])
        except Exception as e:
            st.error(f"Error loading statistics: {e}")
    
    # Main header
    st.markdown(f"""
    <div class="main-header">
        <h1>💧 {ui_text['title']}</h1>
        <p>{ui_text['subtitle']}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check Ollama status
    if not ollama_client.is_available():
        st.warning("⚠️ Ollama service is not available. Using fallback responses.")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Chat interface
        st.subheader("💬 Chat with INGRES AI")
        
        # Display chat messages
        for message in st.session_state.messages:
            with st.container():
                if message["role"] == "user":
                    st.markdown(f"""
                    <div class="chat-message user-message">
                        <strong>You:</strong> {message["content"]}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="chat-message bot-message">
                        <strong>INGRES AI:</strong> {message["content"]}
                    </div>
                    """, unsafe_allow_html=True)
        
        # Chat input
        # Use a form to handle chat input and submission
        with st.form(key="chat_form", clear_on_submit=True):
            query = st.text_input(
                ui_text['chat_placeholder'],
                value=st.session_state.get('current_query', ''),
                key="chat_input"
            )
            submitted = st.form_submit_button(ui_text['send_button'])

        # Clear the current_query after using it (prevents loop)
        if 'current_query' in st.session_state:
            del st.session_state['current_query']

        if submitted and query:
            # Add user message
            st.session_state.messages.append({"role": "user", "content": query})

            # Show loading spinner
            with st.spinner(ui_text['loading']):
                try:
                    # Process query
                    query_info = query_processor.process_query(query)

                    # Generate response
                    if ollama_client.is_available():
                        response = ollama_client.generate_response(
                            query_info['original_query'],
                            query_info.get('data_context')
                        )
                    else:
                        response = get_fallback_response(query)

                    # Translate response if needed
                    if st.session_state.selected_language != 'en':
                        response = translator.translate_response(
                            response,
                            st.session_state.selected_language
                        )

                    # Add bot response
                    st.session_state.messages.append({"role": "assistant", "content": response})

                    # Show visualizations if relevant
                    if query_info['intent'] in ['visualization', 'status', 'data', 'comparison']:
                        show_visualizations(query_info, db_manager, chart_generator)

                except Exception as e:
                    st.error(f"Error processing query: {e}")

            # No need to clear chat_input manually; clear_on_submit handles it
            st.rerun()
    
    with col2:
        # Quick actions and info
        st.subheader("🚀 Quick Actions")
        
        if st.button("📊 Show Overall Statistics"):
            show_overall_dashboard(db_manager, chart_generator)
        
        if st.button("🗺️ Show India Map"):
            show_india_overview(db_manager)
        
        if st.button("📈 Trend Analysis"):
            show_trend_analysis(db_manager, chart_generator)
        
        if st.button("🔄 Clear Chat"):
            st.session_state.messages = []
            st.rerun()
        
        # Export options
        st.markdown("---")
        st.subheader("📥 Export Options")
        
        if st.button("Export Sample Data"):
            export_sample_data(db_manager)

def show_visualizations(query_info, db_manager, chart_generator):
    """Show relevant visualizations based on query"""
    try:
        locations = query_info['locations']
        
        if locations['states']:
            # State-specific data
            state = locations['states'][0]
            data = db_manager.get_state_data(
                state=state,
                start_year=query_info['time_range'].get('start_year'),
                end_year=query_info['time_range'].get('end_year')
            )
        else:
            # General data
            data = db_manager.get_summary_data()
        
        if not data.empty:
            st.subheader("📊 Data Visualization")
            
            # Create tabs for different visualizations
            tab1, tab2, tab3 = st.tabs(["Status Distribution", "Trends", "Maps"])
            
            with tab1:
                fig1 = chart_generator.create_status_pie_chart(data)
                st.plotly_chart(fig1, use_container_width=True)
                
                fig2 = chart_generator.create_state_wise_bar_chart(data)
                st.plotly_chart(fig2, use_container_width=True)
            
            with tab2:
                fig3 = chart_generator.create_trend_line_chart(data)
                st.plotly_chart(fig3, use_container_width=True)
            
            with tab3:
                st.info("Map visualization requires additional setup. Showing data table instead.")
                st.dataframe(data.head(10))
        
    except Exception as e:
        st.error(f"Error creating visualizations: {e}")

def show_overall_dashboard(db_manager, chart_generator):
    """Show overall dashboard"""
    try:
        st.subheader("🏷️ Overall Groundwater Dashboard")
        
        # Get summary data
        data = db_manager.get_summary_data()
        stats = db_manager.get_statistics()
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="stat-card">
                <h3>{stats['total_assessments']}</h3>
                <p>Total Assessments</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="stat-card">
                <h3>{stats['states_covered']}</h3>
                <p>States Covered</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            avg_extraction = data['stage_of_extraction'].mean() if not data.empty else 0
            st.markdown(f"""
            <div class="stat-card">
                <h3>{avg_extraction:.1f}%</h3>
                <p>Avg. Extraction</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            critical_count = stats['category_distribution'].get('critical', 0) + stats['category_distribution'].get('over_exploited', 0)
            st.markdown(f"""
            <div class="stat-card">
                <h3>{critical_count}</h3>
                <p>Critical Units</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Charts
        if not data.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                fig1 = chart_generator.create_status_pie_chart(data)
                st.plotly_chart(fig1, use_container_width=True)
            
            with col2:
                fig2 = chart_generator.create_state_wise_bar_chart(data)
                st.plotly_chart(fig2, use_container_width=True)
    
    except Exception as e:
        st.error(f"Error creating dashboard: {e}")

def show_india_overview(db_manager):
    """Show India overview map"""
    try:
        st.subheader("🗺️ India Groundwater Overview")
        
        data = db_manager.get_summary_data()
        
        if not data.empty:
            # Create a simple map using plotly
            fig = px.scatter_geo(
                data,
                lat='latitude',
                lon='longitude',
                color='category',
                size='stage_of_extraction',
                hover_data=['state', 'district', 'block'],
                title="Groundwater Status Across India",
                color_discrete_map={
                    'safe': 'green',
                    'semi_critical': 'orange',
                    'critical': 'red',
                    'over_exploited': 'darkred'
                }
            )
            
            fig.update_geos(
                center=dict(lat=20.5937, lon=78.9629),
                projection_scale=8,
                showland=True,
                landcolor="lightgray"
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No geographical data available for mapping.")
    
    except Exception as e:
        st.error(f"Error creating map: {e}")

def show_trend_analysis(db_manager, chart_generator):
    """Show trend analysis"""
    try:
        st.subheader("📈 Trend Analysis")
        
        data = db_manager.get_summary_data()
        
        if not data.empty:
            fig = chart_generator.create_trend_line_chart(data)
            st.plotly_chart(fig, use_container_width=True)
            
            # Additional analysis
            yearly_stats = data.groupby('assessment_year').agg({
                'stage_of_extraction': ['mean', 'std'],
                'annual_recharge': 'mean',
                'total_extraction': 'mean'
            }).round(2)
            
            st.subheader("Yearly Statistics")
            st.dataframe(yearly_stats)
        else:
            st.warning("No temporal data available for trend analysis.")
    
    except Exception as e:
        st.error(f"Error creating trend analysis: {e}")

def export_sample_data(db_manager):
    """Export sample data"""
    try:
        data = db_manager.get_summary_data()
        
        if not data.empty:
            # Create CSV
            csv_buffer = io.StringIO()
            data.to_csv(csv_buffer, index=False)
            csv_data = csv_buffer.getvalue()
            
            # Download button
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"ingres_groundwater_data_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
            
            st.success("Data ready for download!")
        else:
            st.warning("No data available for export.")
    
    except Exception as e:
        st.error(f"Error exporting data: {e}")

if __name__ == "__main__":
    main()
