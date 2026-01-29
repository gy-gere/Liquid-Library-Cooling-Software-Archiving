import streamlit as st
import psutil
import time
import sys
import os

# Ensure we can import from skills
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from skills.thermal_math import ThermalMath

# Page Configuration
st.set_page_config(
    page_title="AQUA-1 Thermal Monitor",
    page_icon="💧",
    layout="centered"
)

# Application Title & Description
st.title("💧 AQUA-1: Liquid Librarian")
st.markdown("""
<style>
    .reportview-container {
        background: #fafafa;
    }
    .big-font {
        font-size:20px !important;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)
st.markdown("### Ethiopian Data Center Efficiency Monitor")
st.markdown("**Mission:** Code for Survival. Save Power. Save Water.")

# Initialize Session State for History
if "temp_history" not in st.session_state:
    st.session_state.temp_history = []

if "simulated_temp" not in st.session_state:
    # Start with a safe baseline if no sensors
    st.session_state.simulated_temp = 45.0

# Placeholder for real-time updates
metrics_container = st.empty()
chart_container = st.empty()

def get_cpu_temp():
    """
    Attempts to get real hardware temp. Falls back to simulation if unavailable
    (Common on Windows without specific drivers).
    """
    try:
        if hasattr(psutil, "sensors_temperatures"):
            temps = psutil.sensors_temperatures()
            if temps and "coretemp" in temps:
                return temps["coretemp"][0].current
        return None
    except Exception:
        return None

# Main Loop (Simulated for Streamlit's reactive model, usually requires 'st.rerun' or similar 
# but we will use a loop with sleep for the dashboard feel, though Streamlit usually prefers 
# rerun. For simplicity/stability in this agentic context, we use a simple loop with empty inputs)

# Note: In a real production streamlit app, we might use st.period_run or auto-refresh.
# Here we will do a single pass logic that refreshes via a button or auto-refresh hack if needed,
# but 'while True' inside streamlit is often an anti-pattern unless refined. 
# However, for a "monitor", a loop with sleep is often used or st.autorefresh.
# We'll use a loop that updates the placeholders.

if st.button("Start Monitoring"):
    st.success("Monitoring Active... (Press 'Stop' in your browser to halt)")
    
    while True:
        # 1. Gather Data
        cpu_usage = psutil.cpu_percent(interval=1)
        
        real_temp = get_cpu_temp()
        
        if real_temp is not None:
            current_temp = real_temp
            is_simulated = False
        else:
            # Update simulation
            st.session_state.simulated_temp = ThermalMath.simulate_temp_reading_if_needed(st.session_state.simulated_temp)
            current_temp = st.session_state.simulated_temp
            is_simulated = True
        
        # 2. Mathematical Analysis (Skill)
        efficiency = ThermalMath.classify_efficiency(current_temp)
        
        # Update History
        st.session_state.temp_history.append(current_temp)
        if len(st.session_state.temp_history) > 50:
            st.session_state.temp_history.pop(0)
            
        trend = ThermalMath.calculate_trend(st.session_state.temp_history)
        
        # 3. Visualization
        with metrics_container.container():
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(label="CPU Load", value=f"{cpu_usage}%")
            
            with col2:
                st.metric(label="Temperature", value=f"{current_temp:.1f} °C", delta=trend)
                if is_simulated:
                    st.caption("(Simulated - No Sensor Found)")
            
            with col3:
                st.markdown(f"**Status:**")
                st.markdown(
                    f"<div style='background-color: {efficiency['color']}; color: white; padding: 10px; border-radius: 5px; text-align: center; font-weight: bold;box-shadow: 0 2px 4px rgba(0,0,0,0.2);'>{efficiency['status']}</div>", 
                    unsafe_allow_html=True
                )
        
        with chart_container:
            st.line_chart(st.session_state.temp_history)
        
        # 4. Agentic Sustainability Check
        # If we are effectively "burning" CPU to monitor CPU, warn.
        # But we sleep here.
        time.sleep(1)

else:
    st.info("Click **Start Monitoring** to begin thermal analysis.")

