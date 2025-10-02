import streamlit as st
import streamlit.components.v1 as components
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import base64
from fpdf import FPDF
import json
from database import (
    add_patient, 
    add_patient_note, 
    get_patient_notes, 
    get_patient_info,
    save_risk_factors,
    get_risk_factors,
    update_patient_info
)
import matplotlib.pyplot as plt
import time
from app.models import DummyModel

# Set page config first
st.set_page_config(
    page_title="Diabetic Retinopathy Risk Assessment",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern UI
st.markdown("""
<style>
    /* Modern color scheme */
    :root {
        --primary: #2563eb;           /* Neutral blue */
        --primary-light: #93c5fd;     /* Softer blue */
        --secondary: #16a34a;         /* Muted green */
        --danger: #dc2626;            /* Muted red */
        --warning: #f59e0b;           /* Amber */
        --dark: #111827;              /* Neutral dark */
        --light: #ffffff;             /* Light background (pure white) */
        --gray: #6b7280;              /* Slightly darker gray for better readability */
        --card-bg: #ffffff;
    }
    
    /* Base styles */
    .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        background-color: var(--light);
        color: #111827; /* very dark for contrast */
        line-height: 1.6;
    }
    
    /* Main container */
    .main .block-container {
        max-width: 1400px;
        padding: 0 2rem 2rem;
    }
    
    /* Animation Keyframes */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.02); }
        100% { transform: scale(1); }
    }
    
    @keyframes slideInLeft {
        from { opacity: 0; transform: translateX(-20px); }
        to { opacity: 1; transform: translateX(0); }
    }
    
    @keyframes highlight {
        0% { background-color: transparent; }
        50% { background-color: #f0f9ff; }
        100% { background-color: transparent; }
    }
    
    /* Responsive Adjustments */
    @media (max-width: 768px) {
        .main .block-container {
            padding: 1rem !important;
        }
        
        h1, .main-header {
            font-size: 28px !important;
        }
        
        h2, .section-header {
            font-size: 20px !important;
        }
    }
    
    /* Form Styling */
    .stForm {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        margin: 0 !important;
    }
    
    .stForm > div {
        background: transparent !important;
        padding: 0 !important;
    }
    
    /* Form Elements */
    .stTextInput>div>div>input,
    .stNumberInput>div>div>input,
    .stSelectbox>div>div>div>div,
    .stSelectbox>div>div>div>div>div {
        border-radius: 6px !important;
        border: 1px solid #e2e8f0 !important;
        padding: 0.5rem 1rem !important;
        font-size: 0.95rem !important;
        background: white !important;
        transition: all 0.3s ease;
    }

    /* Selectbox dropdown styling */
    .stSelectbox>div>div>div>div {
        background: white !important;
        border: 1px solid #e2e8f0 !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1) !important;
    }

    .stSelectbox>div>div>div>div:hover {
        border-color: #3b82f6 !important;
        box-shadow: 0 2px 8px rgba(59, 130, 246, 0.15) !important;
    }

    .stSelectbox>div>div>div>div:focus-within {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
    }

    /* Selectbox options styling */
    .stSelectbox>div>div>div>div>div {
        background: white !important;
    }

    /* Dropdown menu items */
    div[data-baseweb="menu-item"] {
        background: white !important;
        color: #374151 !important;
        padding: 0.75rem 1rem !important;
        border: none !important;
        transition: all 0.2s ease !important;
    }

    div[data-baseweb="menu-item"]:hover {
        background: #f0f9ff !important;
        color: #1e40af !important;
    }

    /* Remove white hover background from select elements */
    select {
        background: white !important;
    }

    select:hover {
        background: white !important;
        border-color: #3b82f6 !important;
    }

    select option {
        background: white !important;
        color: #374151 !important;
        padding: 0.5rem !important;
    }

    select option:hover {
        background: #f0f9ff !important;
        color: #1e40af !important;
    }
    
    .stRadio > div,
    .stCheckbox > div {
        padding: 0.5rem !important;
        border-radius: 6px !important;
        border: 1px solid #e2e8f0 !important;
        background: white !important;
        margin-bottom: 0.5rem !important;
    }
    
    .stRadio > div:hover,
    .stCheckbox > div:hover {
        box-shadow: 0 2px 6px rgba(0,0,0,0.1);
    }
    
    /* Layout and Spacing */
    [data-testid="stHorizontalBlock"] > div,
    [data-testid="stVerticalBlock"] > div {
        padding: 0 !important;
        margin: 0 !important;
        gap: 0.75rem !important;
    }
    
    /* Expander Styling */
    .stExpander {
        background: white !important;
        border-radius: 6px !important;
        border: 1px solid #e9ecef !important;
        margin: 0.5rem 0 !important;
        transition: all 0.3s ease;
    }
    
    .stExpander:hover {
        box-shadow: 0 4px 8px rgba(0,0,0,0.08);
    }
    
    .stExpander > div > div {
        background: transparent !important;
    }
    
    .stExpander>div>div>div>div {
        font-weight: 600 !important;
        color: #2c3e50 !important;
    }
    
    /* Footer */
    .footer {
        font-size: 12px !important;
        color: #4b5563 !important; /* darker gray for readability */
        font-style: normal;
        margin-top: 2rem;
        padding-top: 1rem;
        border-top: 1px solid #e5e7eb;
        animation: fadeIn 1s ease-out 0.5s both;
    }
    
    /* Highlight animation for important elements */
    .highlight {
        animation: highlight 2s ease;
    }
    
    /* Headers */
    h1, .main-header {
        font-family: 'Poppins', 'Segoe UI', sans-serif !important;
        font-size: 36px !important;
        font-weight: 700 !important;
        color: #111827 !important; /* darker heading for contrast */
        margin-bottom: 1.5rem !important;
        animation: fadeIn 0.8s ease-out;
    }
    
    h2, .section-header {
        font-family: 'Poppins', 'Segoe UI', sans-serif !important;
        font-size: 22px !important;
        font-weight: 600 !important;
        color: #1f2937 !important; /* very dark gray */
        margin: 1.5rem 0 1rem 0 !important;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #e5e7eb;
        animation: fadeIn 0.8s ease-out 0.2s both;
    }
    
    /* Risk Level Styling */
    .risk-high {
        color: #e74c3c !important;
        font-weight: 700 !important;
        font-size: 28px !important;
        font-family: 'Poppins', sans-serif !important;
        animation: pulse 2s infinite;
    }
    
    .risk-low {
        color: #27ae60 !important;
        font-weight: 700 !important;
        font-size: 28px !important;
        font-family: 'Poppins', sans-serif !important;
    }
    
    /* Cards */
    .card {
        background: var(--card-bg);
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
        margin-bottom: 1.5rem;
        border: 1px solid #e5e7eb; /* light neutral border */
        transition: none;
    }
    
    .card:hover {
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.06);
        transform: none;
    }
    
    /* Buttons */
    .stButton>button {
        background: var(--primary);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton>button:hover {
        background: #4338ca;
        transform: translateY(-1px);
        box-shadow: 0 4px 6px -1px rgba(67, 56, 202, 0.2);
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        font-weight: 700;
        color: var(--dark);
    }
    
    /* Custom classes */
    .header {
        background: linear-gradient(135deg, var(--primary) 0%, #6366f1 100%);
        color: white;
        padding: 2rem 0;
        margin: -1rem -1rem 2rem -1rem;
        border-radius: 0 0 20px 20px;
    }
    
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        border-left: 4px solid var(--primary);
    }
    
    .risk-high {
        color: var(--danger);
        font-weight: 700;
    }
    
    .risk-medium {
        color: var(--warning);
        font-weight: 700;
    }
    
    .risk-low {
        color: var(--secondary);
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)

def set_plot_style():
    """Set consistent styling for all plots"""
    # Use a more widely available style
    try:
        plt.style.use('seaborn-v0_8-whitegrid')  # Newer seaborn style
    except:
        try:
            plt.style.use('seaborn-whitegrid')  # Fallback to older seaborn
        except:
            plt.style.use('default')  # Fallback to default matplotlib style
    
    plt.rcParams.update({
        'figure.facecolor': 'white',
        'axes.facecolor': 'white',
        'axes.edgecolor': '#333333',
        'axes.labelcolor': '#333333',
        'xtick.color': '#333333',
        'ytick.color': '#333333',
        'text.color': '#333333',
        'font.size': 12,
        'axes.titlesize': 14,
        'axes.labelsize': 12,
        'xtick.labelsize': 10,
        'ytick.labelsize': 10,
        'legend.fontsize': 10,
        'figure.titlesize': 16,
        'grid.color': '#e0e0e0',
        'grid.linestyle': '--',
        'grid.alpha': 0.7
    })
    progress_bar = st.progress(0)
    for percent_complete in range(100):
        time.sleep(0.01)
        progress_bar.progress(percent_complete + 1)
    time.sleep(0.5)
    progress_bar.empty()

def create_risk_meter(risk_percentage):
    """Create an animated risk meter visualization"""
    # JavaScript for the animated gauge
    gauge_js = f"""
    <script src="https://cdn.jsdelivr.net/npm/justgage@1.6.1/justgage.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/raphael@2.3.0/raphael.min.js"></script>
    
    <div id="gauge" style="width:300px; height:200px; margin: 0 auto;"></div>
    
    <script>
        document.addEventListener('DOMContentLoaded', function() {{
            setTimeout(function() {{
                var g = new JustGage({{
                    id: "gauge",
                    value: {risk_percentage},
                    min: 0,
                    max: 100,
                    title: "Risk Level",
                    label: "%",
                    levelColors: ["#00FF00", "#FFFF00", "#FF0000"],
                    levelColorsGradient: false,
                    gaugeWidthScale: 0.6,
                    counter: true,
                    startAnimationTime: 2000,
                    startAnimationType: ">",
                    refreshAnimationTime: 1000,
                    refreshAnimationType: "bounce"
                }});
            }}, 500);
        }});
    </script>
    """
    return gauge_js

def create_animated_bar_chart(labels, values, title):
    """Create an animated bar chart using Plotly"""
    fig = go.Figure()
    
    # Add initial empty bars
    for i, label in enumerate(labels):
        fig.add_trace(go.Bar(
            x=[label],
            y=[0],
            name=label,
            marker_color=px.colors.sequential.Reds[i] if "High" in label else px.colors.sequential.Greens[i]
        ))
    
    # Update layout
    fig.update_layout(
        title=title,
        yaxis=dict(range=[0, max(values) * 1.1]),
        showlegend=False,
        height=300
    )
    
    # Add animation frames
    frames = []
    for i in range(1, 11):
        frame_values = [v * i/10 for v in values]
        frames.append(go.Frame(data=[go.Bar(x=labels, y=frame_values)]))
    
    fig.frames = frames
    
    # Add animation controls
    fig.update_layout(
        updatemenus=[{
            "buttons": [
                {
                    "args": [None, {"frame": {"duration": 100, "redraw": True}, 
                                    "fromcurrent": True, "transition": {"duration": 50}}],
                    "label": "Play",
                    "method": "animate"
                },
                {
                    "args": [[None], {"frame": {"duration": 0, "redraw": True}, 
                                      "mode": "immediate", "transition": {"duration": 0}}],
                    "label": "Pause",
                    "method": "animate"
                }
            ],
            "direction": "left",
            "pad": {"r": 10, "t": 87},
            "showactive": False,
            "type": "buttons",
            "x": 0.1,
            "xanchor": "right",
            "y": 0,
            "yanchor": "top"
        }]
    )
    
    return fig

def main():
    # Set plot style
    set_plot_style()
    
    # Initialize session state for patient info
    if 'patient_id' not in st.session_state:
        st.session_state.patient_id = ''
    if 'patient_name' not in st.session_state:
        st.session_state.patient_name = ''
    if 'patient_age' not in st.session_state:
        st.session_state.patient_age = ''
    if 'patient_history' not in st.session_state:
        st.session_state.patient_history = []
    if 'notes' not in st.session_state:
        st.session_state.notes = []
    if 'risk_result' not in st.session_state:
        st.session_state.risk_result = None
    
    # Sidebar with patient information
    with st.sidebar:
        st.markdown("## Patient Information")
        
        # Patient ID input
        patient_id = st.text_input("Patient ID", key="patient_id")
        
        # Load patient information if ID is entered and valid
        if patient_id:
            patient_info = get_patient_info(patient_id)
            if patient_info:
                st.session_state.patient_name = patient_info.get('name', '')
                st.session_state.patient_age = str(patient_info.get('age', ''))
                st.session_state.patient_gender = patient_info.get('gender', '')
                
                # Enhanced patient info summary
                st.markdown("""
                <div style="background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%); border: 1px solid #16a34a; border-radius: 12px; 
                            padding: 1.5rem; margin: 1rem 0;">
                    <h4 style="margin: 0 0 1rem 0; color: #15803d; font-size: 1.1rem; font-weight: 600;">
                        👤 Patient Details
                    </h4>
                </div>
                """, unsafe_allow_html=True)

                if st.session_state.patient_name:
                    st.markdown(f"""
                    <div style="background: #f8fafc; border-radius: 8px; padding: 0.75rem; margin: 0.5rem 0; border-left: 3px solid #3b82f6;">
                        <strong style="color: #1e293b;">Name:</strong> <span style="color: #374151;">{st.session_state.patient_name}</span>
                    </div>
                    """, unsafe_allow_html=True)
                if st.session_state.patient_age:
                    st.markdown(f"""
                    <div style="background: #f8fafc; border-radius: 8px; padding: 0.75rem; margin: 0.5rem 0; border-left: 3px solid #10b981;">
                        <strong style="color: #1e293b;">Age:</strong> <span style="color: #374151;">{st.session_state.patient_age}</span>
                    </div>
                    """, unsafe_allow_html=True)
                if st.session_state.patient_gender:
                    st.markdown(f"""
                    <div style="background: #f8fafc; border-radius: 8px; padding: 0.75rem; margin: 0.5rem 0; border-left: 3px solid #f59e0b;">
                        <strong style="color: #1e293b;">Gender:</strong> <span style="color: #374151;">{st.session_state.patient_gender}</span>
                    </div>
                    """, unsafe_allow_html=True)

                # Enhanced last visit info
                if 'last_note_date' in patient_info and patient_info['last_note_date']:
                    st.markdown(f"""
                    <div style="background: #fef3c7; border-radius: 8px; padding: 0.75rem; margin: 0.5rem 0; border-left: 3px solid #d97706;">
                        <strong style="color: #92400e;">Last Visit:</strong> <span style="color: #78350f;">{patient_info['last_note_date'].split(' ')[0]}</span>
                    </div>
                    """, unsafe_allow_html=True)
                if 'note_count' in patient_info and patient_info['note_count'] > 0:
                    st.markdown(f"""
                    <div style="background: #fef3c7; border-radius: 8px; padding: 0.75rem; margin: 0.5rem 0; border-left: 3px solid #d97706;">
                        <strong style="color: #92400e;">Total Visits:</strong> <span style="color: #78350f;">{patient_info['note_count']}</span>
                    </div>
                    """, unsafe_allow_html=True)
        
        # Enhanced patient details form
        with st.form("patient_form"):
            st.markdown("""
            <div style="background: white; border-radius: 12px; padding: 1.5rem; box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1); border: 1px solid #e5e7eb;">
                <h4 style="color: #1e293b; margin: 0 0 1rem 0; font-size: 1.1rem; font-weight: 600;">
                    ✏️ Update Patient Details
                </h4>
            </div>
            """, unsafe_allow_html=True)

            name = st.text_input("Full Name", value=st.session_state.get('patient_name', ''), key="name_input")

            col1, col2 = st.columns(2)
            with col1:
                age = st.number_input("Age", min_value=0, max_value=120,
                                    value=int(st.session_state.get('patient_age', 0)) if st.session_state.get('patient_age', '').isdigit() else 0,
                                    step=1, key="age_input")
            with col2:
                gender = st.selectbox("Gender", ["", "Male", "Female", "Other", "Prefer not to say"],
                                    index=0 if not st.session_state.get('patient_gender') else
                                    ["", "Male", "Female", "Other", "Prefer not to say"].index(st.session_state.get('patient_gender', '')))

            # Enhanced form submission
            st.markdown("""
            <div style="background: #f8fafc; border-radius: 8px; padding: 1rem; margin-top: 1rem;">
            </div>
            """, unsafe_allow_html=True)

            submitted = st.form_submit_button("💾 Save Patient Info", use_container_width=True)
            if submitted and patient_id:
                try:
                    if not name:
                        st.error("Please enter patient's name")
                    else:
                        # Update patient information
                        update_success = update_patient_info(
                            patient_id=patient_id,
                            name=name,
                            age=age if age > 0 else None,
                            gender=gender if gender else None
                        )
                        
                        if update_success:
                            st.success("Patient information updated successfully!")
                            # Update session state
                            st.session_state.patient_name = name
                            st.session_state.patient_age = str(age) if age > 0 else ''
                            st.session_state.patient_gender = gender
                            st.rerun()
                        else:
                            st.error("Failed to update patient information. Please try again.")
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")
        
        st.markdown("---")
        
        # Risk data visualization
        if 'risk_data' in locals() and risk_data:
            df = pd.DataFrame(risk_data)
            fig = px.bar(
                df, 
                x='Value', 
                y='Factor',
                orientation='h',
                color='Factor',
                color_discrete_map={row['Factor']: row['Color'] for _, row in df.iterrows()},
                title='Top Risk Factors',
                height=300
            )
            
            fig.update_layout(
                showlegend=False,
                xaxis_visible=False,
                yaxis_title='',
                margin=dict(l=0, r=0, t=40, b=0),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
            )
            
            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
            
            # Display recommendation if available in factor
            if 'factor' in locals() and 'recommendation' in factor and factor['recommendation']:
                st.markdown(
                    f"<div style='margin-top: 1rem; padding: 1rem; background: #f8fafc; border-radius: 8px;'>"
                    f"<p style='margin: 0; color: #2c3e50;'>"
                    f"<strong>Recommendation:</strong> {factor['recommendation']}"
                    "</p>"
                    "</div>",
                    unsafe_allow_html=True
                )
            
            # Generate personalized recommendations based on risk factors
            recommendations = []
            
            # Check for specific risk factors and add relevant recommendations
            if 'risk_factors' in result and result['risk_factors']:
                risk_factors_lower = [f['factor'].lower() for f in result['risk_factors']]
                
                # Blood sugar related recommendations
                if any(keyword in ' '.join(risk_factors_lower) for keyword in ['hba1c', 'blood sugar', 'glucose', 'diabetes']):
                    recommendations.append({
                        'title': 'Blood Sugar Management',
                        'details': 'Aim for HbA1c below 7% (or as advised by your doctor). Monitor fasting (80-130 mg/dL) and post-meal (<180 mg/dL) glucose levels.',
                        'icon': '📊',
                        'priority': 'high'
                    })
                
                # Blood pressure related recommendations
                if any(keyword in ' '.join(risk_factors_lower) for keyword in ['blood pressure', 'hypertension']):
                    recommendations.append({
                        'title': 'Blood Pressure Control',
                        'details': 'Maintain blood pressure below 130/80 mmHg. Limit sodium intake to <2,300mg/day and manage stress through relaxation techniques.',
                        'icon': '❤️',
                        'priority': 'high'
                    })
                
                # Cholesterol related recommendations
                if any(keyword in ' '.join(risk_factors_lower) for keyword in ['cholesterol', 'ldl', 'hdl', 'triglycerides']):
                    recommendations.append({
                        'title': 'Cholesterol Management',
                        'details': 'Target LDL <100 mg/dL, HDL >40 mg/dL (men) or >50 mg/dL (women), and triglycerides <150 mg/dL. Increase soluble fiber and healthy fats.',
                        'icon': '🩸',
                        'priority': 'medium'
                    })
                
                # Weight management
                if any(keyword in ' '.join(risk_factors_lower) for keyword in ['bmi', 'overweight', 'obesity', 'waist circumference']):
                    recommendations.append({
                        'title': 'Weight Management',
                        'details': 'Aim for gradual weight loss of 5-10% of body weight. Focus on portion control and regular physical activity (150+ min/week of moderate exercise).',
                        'icon': '⚖️',
                        'priority': 'high'
                    })
                
                # Smoking
                if any(keyword in ' '.join(risk_factors_lower) for keyword in ['smoking', 'tobacco']):
                    recommendations.append({
                        'title': 'Smoking Cessation',
                        'details': 'Quit smoking to reduce risk of complications. Consider nicotine replacement therapy or counseling services for support.',
                        'icon': '🚭',
                        'priority': 'high'
                    })
                
                # Default recommendations if no specific risk factors match
                if not recommendations:
                    recommendations = [
                        {
                            'title': 'Regular Monitoring',
                            'details': 'Schedule comprehensive eye examinations at least once a year, or more frequently if recommended by your doctor.',
                            'icon': '👁️',
                            'priority': 'medium'
                        },
                        {
                            'title': 'Healthy Lifestyle',
                            'details': 'Follow a balanced diet rich in vegetables, whole grains, and lean proteins. Engage in regular physical activity.',
                            'icon': '🥗',
                            'priority': 'medium'
                        }
                    ]
                
                # Add general recommendations that are always relevant
                recommendations.extend([
                    {
                        'title': 'Medication Adherence',
                        'details': 'Take all prescribed medications as directed by your healthcare provider. Never adjust dosages without consulting your doctor.',
                        'icon': '💊',
                        'priority': 'high'
                    },
                    {
                        'title': 'Foot Care',
                        'details': 'Inspect your feet daily for cuts, blisters, or sores. Wear comfortable, well-fitting shoes and avoid walking barefoot.',
                        'icon': '👣',
                        'priority': 'medium'
                    }
                ])
                
                # Sort recommendations by priority (high first, then medium, then low)
                priority_order = {'high': 0, 'medium': 1, 'low': 2}
                recommendations.sort(key=lambda x: priority_order[x['priority']])
                
                # Display recommendations
                st.markdown("### 💡 Personalized Recommendations")
                st.markdown("Based on your risk factors, here are your personalized recommendations:")
                
                for i, rec in enumerate(recommendations, 1):
                    priority_color = {
                        'high': '#ef4444',
                        'medium': '#f59e0b',
                        'low': '#10b981'
                    }.get(rec['priority'], '#64748b')
                    
                    st.markdown(
                        f"<div style='background: #f8fafc; border-radius: 8px; padding: 1rem; margin: 0.75rem 0; border-left: 4px solid {priority_color};'>"
                        f"<div style='display: flex; align-items: flex-start;'>"
                        f"<span style='font-size: 1.5rem; margin-right: 0.75rem;'>{rec['icon']}</span>"
                        f"<div>"
                        f"<h4 style='margin: 0 0 0.5rem 0; color: #1e293b;'>{rec['title']} <span style='color: {priority_color}; font-size: 0.8rem; text-transform: uppercase;'>{rec['priority']} priority</span></h4>"
                        f"<p style='margin: 0; color: #334155;'>{rec['details']}</p>"
                        f"</div>"
                        f"</div>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
            else:
                # Fallback if no risk factors are available
                st.markdown("### 💡 General Recommendations")
                st.markdown(
                    "<div style='background: #f0f9ff; border-radius: 12px; padding: 1.5rem; border-left: 4px solid #3b82f6;'>"
                    "<ul style='margin: 0; padding-left: 1.25rem; color: #1e293b;'>"
                    "<li style='margin-bottom: 0.75rem;'>"
                    "<strong>Regular Check-ups:</strong> Schedule comprehensive eye examinations at least once a year"
                    "</li>"
                    "<li style='margin-bottom: 0.75rem;'>"
                    "<strong>Blood Sugar Control:</strong> Maintain HbA1c levels below 7% as recommended by your doctor"
                    "</li>"
                    "<li style='margin-bottom: 0.75rem;'>"
                    "<strong>Blood Pressure:</strong> Keep blood pressure under control (below 130/80 mmHg)"
                    "</li>"
                    "<li style='margin-bottom: 0.75rem;'>"
                    "<strong>Healthy Lifestyle:</strong> Follow a balanced diet and engage in regular physical activity"
                    "</li>"
                    "<li>"
                    "<strong>Monitor Vision:</strong> Report any vision changes to your healthcare provider immediately"
                    "</li>"
                    "</ul>"
                    "</div>",
                    unsafe_allow_html=True
                )
            
            # Reset button
            st.markdown("---")
            if st.button("Start New Assessment", type="secondary", use_container_width=True):
                st.session_state.risk_result = None
                st.session_state.form_submitted = False
                st.rerun()
                
        else:
            # Enhanced initial state - no results yet
            st.markdown("""
            <div style="background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%); border: 1px solid #0ea5e9; border-radius: 16px; 
                        padding: 2rem; text-align: center; margin: 1rem 0; box-shadow: 0 4px 6px -1px rgba(14, 165, 233, 0.1);">
                <div style="font-size: 4rem; margin-bottom: 1rem;">👋</div>
                <h3 style="margin: 0 0 0.5rem 0; color: #0c4a6e; font-size: 1.3rem; font-weight: 600;">
                    Welcome to Your Risk Assessment
                </h3>
                <p style="color: #0c4a6e; margin: 0 0 1rem; font-size: 1rem; opacity: 0.9;">
                    Complete your health information to receive a personalized diabetic retinopathy risk assessment with AI-powered insights.
                </p>
                <div style="background: rgba(255,255,255,0.8); border-radius: 8px; padding: 1rem; margin-top: 1rem;">
                    <p style="margin: 0; color: #0c4a6e; font-size: 0.9rem; font-weight: 500;">
                        💡 <strong>What you'll get:</strong><br>
                        • Comprehensive risk analysis<br>
                        • Personalized recommendations<br>
                        • Causal AI explanations<br>
                        • Visual risk breakdowns
                    </p>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Main content area with enhanced header
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e293b 0%, #334155 100%); color: white; padding: 2rem; margin: -1rem -1rem 2rem -1rem; border-radius: 0 0 20px 20px;">
        <div style="text-align: center; max-width: 800px; margin: 0 auto;">
            <h1 style="font-size: 2.5rem; font-weight: 700; margin: 0 0 0.5rem 0; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">
                🩺 Diabetic Retinopathy Risk Assessment
            </h1>
            <p style="font-size: 1.1rem; margin: 0; opacity: 0.9; line-height: 1.6;">
                Get personalized insights with our AI-powered causal analysis to understand and manage your diabetic retinopathy risk
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if not st.session_state.risk_result:
        # Enhanced starting UI - Modern form design
        st.markdown("""
        <div style="background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%); padding: 2rem; border-radius: 16px; margin: 1rem 0;">
            <div style="text-align: center; margin-bottom: 2rem;">
                <h2 style="color: #1e293b; margin: 0; font-size: 2rem; font-weight: 700;">
                    📋 Patient Health Assessment
                </h2>
                <p style="color: #64748b; margin: 0.5rem 0 0; font-size: 1.1rem;">
                    Complete your health information to receive a personalized risk assessment
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Assessment form with modern card design
        with st.form("risk_assessment_form"):
            st.markdown("""
            <div style="background: white; border-radius: 16px; padding: 2rem; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); border: 1px solid #e5e7eb;">
                <h3 style="color: #1e293b; margin: 0 0 1.5rem 0; font-size: 1.5rem; font-weight: 600; border-bottom: 2px solid #e5e7eb; padding-bottom: 0.75rem;">
                    🩺 Health Information
                </h3>
            </div>
            """, unsafe_allow_html=True)

            # Medical information in organized cards
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("""
                <div style="background: #f8fafc; border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem; border-left: 4px solid #3b82f6;">
                    <h4 style="color: #1e293b; margin: 0 0 1rem 0; font-size: 1.1rem; font-weight: 600;">
                        📊 Diabetes Management
                    </h4>
                </div>
                """, unsafe_allow_html=True)

                diabetes_duration = st.number_input(
                    "Years with Diabetes",
                    min_value=0,
                    max_value=100,
                    value=5,
                    help="How many years since you were diagnosed with diabetes"
                )

                hba1c = st.number_input(
                    "HbA1c Level (%)",
                    min_value=4.0,
                    max_value=20.0,
                    value=7.0,
                    step=0.1,
                    help="Your most recent HbA1c test result"
                )

                blood_pressure = st.text_input(
                    "Blood Pressure (e.g., 120/80)",
                    value="120/80",
                    help="Your latest blood pressure reading"
                )

            with col2:
                st.markdown("""
                <div style="background: #f8fafc; border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem; border-left: 4px solid #10b981;">
                    <h4 style="color: #1e293b; margin: 0 0 1rem 0; font-size: 1.1rem; font-weight: 600;">
                        🏥 Additional Health Metrics
                    </h4>
                </div>
                """, unsafe_allow_html=True)

                cholesterol = st.selectbox(
                    "Cholesterol Level",
                    ["Normal", "Borderline High", "High"],
                    help="Your latest cholesterol test results"
                )

                bmi = st.number_input(
                    "BMI",
                    min_value=10.0,
                    max_value=50.0,
                    value=25.0,
                    step=0.1,
                    help="Body Mass Index - calculated as weight(kg) / height(m)²"
                )

                smoker = st.checkbox(
                    "Current Smoker",
                    help="Do you currently smoke cigarettes or use tobacco products?"
                )

            # Enhanced submit section
            st.markdown("""
            <div style="background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%); border-radius: 12px; padding: 2rem; margin-top: 1.5rem; text-align: center;">
                <div style="margin-bottom: 1rem;">
                    <div style="font-size: 3rem; margin-bottom: 0.5rem;">🔬</div>
                    <h3 style="color: white; margin: 0 0 0.5rem 0; font-size: 1.3rem; font-weight: 600;">
                        Ready to Assess Your Risk?
                    </h3>
                    <p style="color: rgba(255,255,255,0.9); margin: 0; font-size: 0.95rem;">
                        Our AI-powered analysis will provide personalized insights and recommendations
                    </p>
                </div>
            </div>
            """, unsafe_allow_html=True)

            submitted = st.form_submit_button(
                "🚀 Assess Risk",
                use_container_width=True,
                type="primary",
                help="Click to generate your personalized risk assessment with AI-powered insights"
            )

            if submitted:
                # Simple risk calculation (replace with actual model prediction)
                risk_score = min(100, max(0,
                    10 +
                    (diabetes_duration * 1.5) +
                    ((hba1c - 5) * 5) +
                    (10 if smoker else 0) +
                    (15 if cholesterol != "Normal" else 0) +
                    (10 if bmi >= 30 else 0 if bmi < 25 else 5)
                ))

                st.session_state.risk_result = {
                    'score': risk_score,
                    'factors': [
                        {'factor': 'Diabetes Duration', 'value': f"{diabetes_duration} years", 'risk': min(100, diabetes_duration * 1.5)},
                        {'factor': 'HbA1c Level', 'value': f"{hba1c}%", 'risk': min(50, (hba1c - 5) * 10)},
                        {'factor': 'Blood Pressure', 'value': blood_pressure, 'risk': 15 if blood_pressure != "120/80" else 5},
                        {'factor': 'Cholesterol', 'value': cholesterol, 'risk': 15 if cholesterol != "Normal" else 0},
                        {'factor': 'BMI', 'value': f"{bmi:.1f}", 'risk': 10 if bmi >= 30 else 0 if bmi < 25 else 5},
                        {'factor': 'Smoking Status', 'value': 'Current Smoker' if smoker else 'Non-smoker', 'risk': 10 if smoker else 0},
                    ]
                }
                st.rerun()
    else:
        # Show results if available
        result = st.session_state.risk_result
        risk_score = result['score']
        
        # Display risk level with more detail
        if risk_score < 20:
            risk_level = "Very Low"
            risk_color = "#10b981"  # Green
            risk_emoji = "😊"
            risk_desc = "Minimal risk of diabetic retinopathy. Maintain healthy habits."
        elif risk_score < 40:
            risk_level = "Low"
            risk_color = "#22c55e"  # Lighter Green
            risk_emoji = "🙂"
            risk_desc = "Low risk. Regular check-ups and healthy lifestyle recommended."
        elif risk_score < 60:
            risk_level = "Moderate"
            risk_color = "#f59e0b"  # Yellow
            risk_emoji = "🤔"
            risk_desc = "Moderate risk. Consider consulting a specialist and monitor risk factors."
        elif risk_score < 80:
            risk_level = "High"
            risk_color = "#f97316"  # Orange
            risk_emoji = "😟"
            risk_desc = "High risk. Schedule an appointment with an eye care professional soon."
        else:
            risk_level = "Very High"
            risk_color = "#ef4444"  # Red
            risk_emoji = "⚠️"
            risk_desc = "Very high risk. Urgent consultation with a specialist is recommended."
        
        # Create two columns for layout
        col1, col2 = st.columns([1, 2])
        
        with col1:
            # Risk meter
            st.markdown("### Your Risk Level")
            risk_meter = create_risk_meter(risk_score)
            components.html(risk_meter, height=220)
            
            st.markdown(
                f"<div style='text-align: center; margin: -20px 0 10px;'>"
                f"<h1 style='font-size: 3rem; margin: 0;'>{risk_emoji}</h1>"
                f"<h2 style='color: {risk_color}; margin: 5px 0;'>{risk_level} Risk</h2>"
                f"<div style='background: {risk_color}15; border-radius: 12px; padding: 12px; margin: 12px 0;'>"
                f"<div style='font-size: 2.5rem; font-weight: 700; color: {risk_color};'>{risk_score:.0f}<span style='font-size: 1rem; color: #64748b;'>/100</span></div>"
                f"<div style='height: 6px; background: #e2e8f0; border-radius: 3px; margin: 10px 0; overflow: hidden;'>"
                f"<div style='width: {risk_score}%; height: 100%; background: {risk_color}; border-radius: 3px;'></div>"
                "</div>"
                f"<p style='color: #475569; margin: 12px 0 0; font-size: 0.9rem;'>{risk_desc}</p>"
                "</div>"
                "</div>", 
                unsafe_allow_html=True
            )
        
        with col2:
            # Top risk factors
            st.markdown("### Top Risk Factors")
            
            # Sort factors by risk contribution
            factors = sorted(result['factors'], key=lambda x: x['risk'], reverse=True)
            
            # Display top 3 factors with progress bars
            for factor in factors[:3]:
                risk_pct = (factor['risk'] / 100) * 100
                st.markdown(
                    f"<div style='margin-bottom: 1rem;'>"
                    f"<div style='display: flex; justify-content: space-between; margin-bottom: 0.25rem;'>"
                    f"<span style='font-weight: 500;'>{factor['factor']}</span>"
                    f"<span>{factor['value']}</span>"
                    "</div>"
                    f"<div style='height: 8px; background: #e2e8f0; border-radius: 4px; overflow: hidden;'>"
                    f"<div style='width: {risk_pct}%; height: 100%; background: {risk_color}; border-radius: 4px;'></div>"
                    "</div>"
                    "</div>",
                    unsafe_allow_html=True
                )
            
            # Show more button for additional factors
            with st.expander("View All Factors"):
                for factor in factors[3:]:
                    risk_pct = (factor['risk'] / 100) * 100
                    st.markdown(
                        f"<div style='margin-bottom: 0.75rem;'>"
                        f"<div style='display: flex; justify-content: space-between; margin-bottom: 0.25rem;'>"
                        f"<span style='font-weight: 500;'>{factor['factor']}</span>"
                        f"<span>{factor['value']}</span>"
                        "</div>"
                        f"<div style='height: 6px; background: #e2e8f0; border-radius: 3px; overflow: hidden;'>"
                        f"<div style='width: {risk_pct}%; height: 100%; background: {risk_color}; border-radius: 3px;'></div>"
                        "</div>"
                        "</div>",
                        unsafe_allow_html=True
                    )
            
            # Visualize Factor Contributions
            with st.expander("📊 Visualize Factor Contributions", expanded=True):
                # Radar chart for top factors (normalized to 0-100)
                st.markdown("#### Factor Radar Chart")
                top_for_radar = factors[:6]
                if top_for_radar:
                    radar_labels = [f["factor"] for f in top_for_radar]
                    radar_values = [max(1, min(100, float(f.get("risk", 0)))) for f in top_for_radar]
                    # Close the radar loop
                    radar_labels.append(radar_labels[0])
                    radar_values.append(radar_values[0])
                    
                    radar_fig = go.Figure()
                    radar_fig.add_trace(
                        go.Scatterpolar(
                            r=radar_values,
                            theta=radar_labels,
                            fill='toself',
                            name='Risk Score',
                            line_color=risk_color,
                            fillcolor=risk_color,
                            opacity=0.2
                        )
                    )
                    
                    radar_fig.update_layout(
                        polar=dict(
                            radialaxis=dict(
                                visible=True, 
                                range=[0, 100],
                                showticklabels=True,
                                ticks='',
                                showline=False,
                                gridcolor='rgba(200,200,200,0.3)'
                            ),
                            bgcolor='rgba(0,0,0,0)'
                        ),
                        showlegend=False,
                        height=400,
                        margin=dict(l=20, r=20, t=40, b=20),
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)'
                    )
                    
                    st.plotly_chart(radar_fig, use_container_width=True, config={'displayModeBar': False})
                
                # Donut chart for proportional contribution
                st.markdown("#### Factor Contribution")
                top_for_donut = factors[:5]
                if top_for_donut:
                    donut_labels = [f"{f['factor']} ({f['value']})" for f in top_for_donut]
                    donut_values = [max(0.1, float(f.get("risk", 0.1))) for f in top_for_donut]
                    
                    # Create a color scale based on risk level
                    colors = [
                        '#4c78a8', '#72b7b2', '#f58518', '#e45756', '#54a24b',
                        '#eeca3b', '#b279a2', '#ff9da6', '#9d755d', '#bab0ac'
                    ][:len(donut_labels)]
                    
                    donut_fig = go.Figure(
                        data=[go.Pie(
                            labels=donut_labels,
                            values=donut_values,
                            hole=0.5,
                            marker_colors=colors,
                            textinfo='label+percent',
                            textposition='inside',
                            hoverinfo='label+percent+value',
                            sort=False
                        )]
                    )
                    
                    donut_fig.update_layout(
                        height=400,
                        margin=dict(l=20, r=20, t=20, b=20),
                        showlegend=False,
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)'
                    )
                    
                    st.plotly_chart(donut_fig, use_container_width=True, config={'displayModeBar': False})
        
        # Interactive Recommendations
        st.markdown("### 🎯 Personalized Recommendations")
        
        # Add export button
        if st.button("📥 Download Full Report", use_container_width=True, type="primary"):
            st.success("Report generation will be available in the next update!")
        
        # Rotating health tips in sidebar
        health_tips = [
            "💧 Stay hydrated - Proper hydration supports eye health.",
            "🥗 Eat leafy greens - They're rich in lutein, good for your eyes.",
            "🚭 Avoid smoking - It increases the risk of diabetes complications.",
            "🏃 Stay active - Regular exercise helps control blood sugar levels.",
            "🕶️ Wear sunglasses - Protect your eyes from UV rays.",
            "📱 Take screen breaks - Follow the 20-20-20 rule: every 20 minutes, look at something 20 feet away for 20 seconds.",
            "🥦 Include omega-3 rich foods like fish, flaxseeds, and walnuts in your diet.",
            "📅 Keep track of your eye exam appointments and never skip them.",
            "😴 Get 7-8 hours of quality sleep to help regulate blood sugar levels.",
            "🧦 Check your feet daily for any cuts or sores that might go unnoticed."
        ]
        
        with st.sidebar.expander("💡 Health Tips", expanded=True):
            tip_index = int(datetime.now().timestamp() / 60) % len(health_tips)
            st.markdown(f"{health_tips[tip_index]}")
            st.markdown(f"*Tip {tip_index + 1} of {len(health_tips)}*")
        
        # Create two columns for focus areas
        st.markdown("#### 🎯 Focus Areas")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### 🔍 Top Risk Factors")
            for factor in factors[:3]:
                st.markdown(
                    f"<div style='background: #f8f9fa; border-radius: 10px; padding: 12px; margin-bottom: 10px; border-left: 4px solid {risk_color}'>"
                    f"<div style='font-weight: 600;'>{factor['factor']}</div>"
                    f"<div style='font-size: 0.9em; color: #6c757d;'>{factor['value']}</div>"
                    f"<div style='height: 4px; background: #e9ecef; border-radius: 2px; margin-top: 8px; overflow: hidden;'>"
                    f"<div style='width: {factor['risk']}%; height: 100%; background: {risk_color};'></div>"
                    "</div></div>",
                    unsafe_allow_html=True
                )
        
        with col2:
            st.markdown("##### 💪 Immediate Actions")
            actions = [
                "📅 Schedule your next eye exam",
                "📱 Set reminders for medication",
                "🥗 Plan healthy meals for the week",
                "🚶‍♂️ Schedule 30 minutes of daily activity"
            ]
            for action in actions:
                st.markdown(f"- {action}")
        
        # Detailed recommendations
        st.markdown("#### 📋 Action Plan")
        
        # Map of factor name to recommendation with more details and actions
        rec_map = {
            'Diabetes Duration': {
                'title': 'Diabetes Management',
                'details': 'Longer duration of diabetes increases the risk of complications. Consistent management is key to reducing risks.',
                'icon': '🩺',
                'actions': [
                    'Schedule comprehensive dilated eye exams at least annually',
                    'Maintain strict glycemic control (HbA1c < 7%)',
                    'Keep a log of your blood sugar readings',
                    'Attend all scheduled diabetes check-ups',
                    'Monitor for symptoms of vision changes'
                ],
                'resources': [
                    'American Diabetes Association: diabetes.org',
                    'Managing Diabetes: niddk.nih.gov/diabetes',
                    'Eye Exam Guide: nei.nih.gov/healthy-eyes/eye-exams'
                ]
            },
            'HbA1c Level': {
                'title': 'Blood Sugar Control',
                'details': 'Optimal HbA1c levels are crucial for preventing complications. Work with your healthcare team to achieve better control.',
                'icon': '📉',
                'actions': [
                    'Aim for HbA1c < 7% as advised by your physician',
                    'Monitor blood glucose levels regularly',
                    'Follow a balanced, low-glycemic index diet',
                    'Take medications as prescribed',
                    'Exercise regularly to improve insulin sensitivity'
                ],
                'resources': [
                    'Understanding HbA1c: diabetes.org/a1c',
                    'Meal planning: diabetesfoodhub.org',
                    'Exercise guidelines: diabetes.org/fitness'
                ]
            },
            'Blood Pressure': {
                'title': 'Blood Pressure Control',
                'details': 'High blood pressure can accelerate diabetic eye disease. Maintaining healthy levels is essential for eye health.',
                'icon': '❤️',
                'actions': [
                    'Aim for blood pressure < 130/80 mmHg',
                    'Reduce sodium intake to < 2,300mg per day',
                    'Practice stress management techniques',
                    'Monitor blood pressure at home regularly',
                    'Take prescribed medications consistently'
                ],
                'resources': [
                    'Blood Pressure Guidelines: heart.org/hbp',
                    'Low-sodium diet tips: nhlbi.nih.gov/health-topics/dash-eating-plan',
                    'Stress management: nccih.nih.gov/health/stress/relaxation.htm'
                ]
            },
            'Cholesterol': {
                'title': 'Cholesterol Management',
                'details': 'High cholesterol can contribute to eye health issues. Proper management reduces cardiovascular and vision risks.',
                'icon': '❤️',
                'actions': [
                    'Aim for LDL < 100 mg/dL (or lower if high risk)',
                    'Increase soluble fiber intake (oats, beans, fruits)',
                    'Choose healthy fats (avocados, nuts, olive oil)',
                    'Limit saturated and trans fats',
                    'Take prescribed cholesterol medications as directed',
                    'Consult with your healthcare provider about potential statin therapy'
                ],
                'resources': [
                    'Cholesterol management: heart.org/cholesterol',
                    'Heart-healthy recipes: recipes.heart.org',
                    'Understanding your lipid panel: nhlbi.nih.gov/health-topics/blood-cholesterol',
                    'Statin therapy: nhlbi.nih.gov/health-topics/statins'
                ]
            },
            'BMI': {
                'title': 'Weight Management',
                'details': 'Gradual 5–10% weight loss improves metabolic risk. Focus on portion control and regular activity (150+ min/week).',
                'icon': '⚖️',
                'actions': [
                    'Aim for a 5-10% weight loss over 3-6 months',
                    'Increase physical activity to at least 150 minutes/week',
                    'Monitor food intake and portion sizes',
                    'Consult with a registered dietitian for personalized guidance',
                    'Consider a weight loss program or support group'
                ],
                'resources': [
                    'Weight management: nhlbi.nih.gov/health-topics/weight-loss',
                    'Healthy eating: nhlbi.nih.gov/health-topics/healthy-eating',
                    'Physical activity guidelines: cdc.gov/physical-activity/basics/meeting-guidelines.html'
                ]
            },
            'Smoking Status': {
                'title': 'Smoking Cessation',
                'details': 'Quitting smoking reduces vascular risk. Consider counseling or nicotine replacement therapy.',
                'icon': '🚭',
                'actions': [
                    'Set a quit date and stick to it',
                    'Consider nicotine replacement therapy or medications',
                    'Remove smoking triggers from your environment',
                    'Seek support from friends, family, or support groups',
                    'Download a quit-smoking app for tracking progress'
                ],
                'resources': [
                    'Smoking cessation: smokefree.gov',
                    'Quitline: 1-800-QUIT-NOW',
                    'Mobile apps: quitSTART, Smoke Free, QuitGuide'
                ]
            }
        }

        # Build dynamic recommendations from top 3 contributing factors
        dynamic_recs = []
        for f in factors[:3]:
            name = f.get('factor')
            if name in rec_map:
                dynamic_recs.append(rec_map[name])
        
        # Causal AI Explanation Section
        st.markdown("---")
        st.markdown("## 🧠 Causal AI Insights")
        st.markdown("*Understanding how these factors contribute to your risk*")
        
        # Get top 3 factors for explanation
        top_factors = [f.get('factor') for f in factors[:3]]
        
        # Dictionary of causal explanations for each factor
        causal_explanations = {
            'Diabetes Duration': {
                'title': '🕒 Duration of Diabetes and Retinal Health',
                'explanation': """
                The longer you have diabetes, the higher your risk of developing retinopathy. This is because prolonged exposure to high blood sugar levels causes gradual damage to the tiny blood vessels in the retina. 
                
                Over time, these blood vessels may swell, leak, or close off completely. The retina may also grow new, abnormal blood vessels that are fragile and prone to bleeding. This process can take years, but the risk increases significantly after 10-15 years of diabetes.
                
                **Key Insight:** Even with good control, duration remains a major risk factor. This is why regular eye exams are crucial, as early detection can prevent up to 90% of severe vision loss.
                
                **Proactive Steps:**
                - Don't skip annual dilated eye exams
                - Maintain stable blood sugar levels
                - Monitor for vision changes between check-ups
                """
            },
            'HbA1c Level': {
                'title': '📊 Blood Sugar Control and Retinal Damage',
                'explanation': """
                Your HbA1c level reflects your average blood sugar control over the past 2-3 months. Higher levels indicate prolonged exposure to elevated glucose, which directly damages retinal blood vessels through multiple pathways.
                
                Chronically high glucose causes oxidative stress and inflammation, leading to endothelial dysfunction in retinal vessels. This triggers a cascade of events including blood vessel leakage, swelling (macular edema), and eventually, abnormal blood vessel growth.
                
                **Key Insight:** Every 1% reduction in HbA1c can reduce your risk of microvascular complications by up to 37%.
                
                **Proactive Steps:**
                - Work towards an HbA1c target <7%
                - Monitor blood glucose regularly
                - Address post-meal spikes with dietary adjustments
                """
            },
            'Blood Pressure': {
                'title': '❤️ Blood Pressure and Retinal Circulation',
                'explanation': """
                High blood pressure accelerates diabetic retinopathy by increasing mechanical stress on already compromised retinal blood vessels. The combination of high blood pressure and diabetes is particularly damaging to the delicate vascular system of the retina.
                
                Elevated pressure causes arteriolar narrowing, leading to retinal ischemia (lack of oxygen). This triggers the release of vascular endothelial growth factor (VEGF), promoting abnormal blood vessel growth that can lead to vision-threatening complications.
                
                **Key Insight:** Controlling blood pressure can slow retinopathy progression by up to 50% in people with type 2 diabetes.
                
                **Proactive Steps:**
                - Maintain blood pressure <130/80 mmHg
                - Reduce sodium intake
                - Take prescribed medications consistently
                """
            },
            'Cholesterol': {
                'title': '🩸 Cholesterol and Retinal Health',
                'explanation': """
                Elevated cholesterol levels contribute to the development and progression of diabetic retinopathy through several mechanisms. Lipoproteins can accumulate in retinal blood vessels, leading to atherosclerosis-like changes that impair blood flow.
                
                Additionally, lipid leakage from damaged vessels can cause hard exudates (yellow deposits) in the retina, which can affect vision if they involve the macula. These deposits are often a sign of active vascular leakage and may indicate the need for more aggressive treatment.
                
                **Key Insight:** Managing cholesterol can reduce the risk of vision-threatening macular edema by up to 30%.
                
                **Proactive Steps:**
                - Aim for LDL <100 mg/dL
                - Include omega-3 rich foods
                - Take lipid-lowering medications as prescribed
                """
            },
            'BMI': {
                'title': '⚖️ Weight Management and Metabolic Health',
                'explanation': """
                Excess body weight contributes to insulin resistance, which makes blood sugar control more challenging. Adipose tissue produces inflammatory cytokines that can exacerbate retinal vascular damage and promote angiogenesis.
                
                Central obesity (waist circumference >40 inches in men or >35 inches in women) is particularly concerning as it's strongly associated with metabolic syndrome, which amplifies diabetes-related complications including retinopathy.
                
                **Key Insight:** A 5-10% weight loss can significantly improve insulin sensitivity and reduce inflammatory markers.
                
                **Proactive Steps:**
                - Aim for gradual weight loss (1-2 lbs/week)
                - Focus on waist circumference reduction
                - Combine aerobic and resistance training
                """
            },
            'Smoking Status': {
                'title': '🚭 Smoking and Retinal Damage',
                'explanation': """
                Smoking significantly accelerates the progression of diabetic retinopathy through multiple pathways. The chemicals in tobacco smoke damage blood vessels throughout the body, including those in the retina, while also increasing oxidative stress and inflammation.
                
                Smoking causes vasoconstriction (narrowing of blood vessels), reducing blood flow to the retina. It also makes blood more likely to clot and increases the production of free radicals that damage retinal cells. Smokers with diabetes are up to 4 times more likely to develop severe retinopathy than non-smokers with diabetes.
                
                **Key Insight:** Quitting smoking can slow retinopathy progression and improve treatment outcomes.
                
                **Proactive Steps:**
                - Set a quit date and use smoking cessation aids
                - Seek support from smoking cessation programs
                - Avoid secondhand smoke exposure
                """
            }
        }
        
        # Display explanations for top factors
        for factor_name in top_factors:
            if factor_name in causal_explanations:
                exp = causal_explanations[factor_name]
                with st.expander(f"{exp['title']}", expanded=True):
                    st.markdown(exp['explanation'])

        # Fallback to concise generic recommendations if mapping not found
        if not dynamic_recs:
            dynamic_recs = [
                {'title': 'Regular Eye Exams', 'details': 'Schedule a comprehensive dilated eye exam at least once a year.', 'icon': '🗓️'},
                {'title': 'Glycemic Control', 'details': 'Monitor fasting and post-meal glucose and follow your care plan.', 'icon': '📊'},
                {'title': 'Healthy Lifestyle', 'details': 'Balanced diet, regular physical activity, and adequate sleep.', 'icon': '🥗'}
            ]

        # Limit to max 3 concise recommendations
        dynamic_recs = dynamic_recs[:3]

        for rec in dynamic_recs:
            st.markdown(
                f"<div style='background: #f8fafc; border-radius: 10px; padding: 1rem; margin: 0.75rem 0; border: 1px solid #e5e7eb;'>"
                f"<div style='display: flex; align-items: flex-start;'>"
                f"<span style='font-size: 1.25rem; margin-right: 0.75rem;'>{rec['icon']}</span>"
                f"<div>"
                f"<h4 style='margin: 0 0 0.25rem 0; color: #111827;'>{rec['title']}</h4>"
                f"<p style='margin: 0; color: #374151;'>{rec['details']}</p>"
                f"</div>"
                f"</div>"
                f"</div>",
                unsafe_allow_html=True
            )
        
        # Additional resources
        with st.expander("Additional Resources"):
            st.markdown("### Learn More")
            st.markdown("""
            - [American Diabetes Association - Eye Complications](https://www.diabetes.org/diabetes/complications/eye-complications)
            - [National Eye Institute - Diabetic Retinopathy](https://www.nei.nih.gov/learn-about-eye-health/eye-conditions-and-diseases/diabetic-retinopathy)
            - [CDC - Diabetes and Vision Loss](https://www.cdc.gov/diabetes/managing/diabetes-vision-loss.html)
            """)
        
        # Reset button
        st.markdown("---")
        if st.button("Start New Assessment", type="primary"):
            st.session_state.risk_result = None
            st.rerun()
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; margin-top: 2rem; padding: 1rem; color: #64748b; font-size: 0.85rem;">
            <p style="margin: 0.25rem 0;">
                <strong>Disclaimer:</strong> This tool is for informational purposes only and is not a substitute for professional medical advice.
            </p>
            <p style="margin: 0.25rem 0; color: #94a3b8;">
                © 2023 Diabetic Retinopathy Risk Assessment Tool
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()