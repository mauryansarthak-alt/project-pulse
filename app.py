import streamlit as st
import datetime
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

STRESS_LEXICON = {
    'blocker': -3.0, 'impossible': -3.5, 'failed': -3.0,
    'overloaded': -3.0, 'overwhelmed': -3.0, 'burnout': -3.5, 'panic': -2.5,
    'critical': -2.5, 'crash': -2.0, 'error': -2.0, 'problem': -2.0,
    'issue': -1.5, 'stuck': -1.5, 'exhausted': -2.5,
    'urgent': -1.5, 'asap': -1.0, 'help': -1.0,
    'bug': -1.0, 'late': -1.0, 'deadline': -1.0
}

KUDOS_LEXICON = {
    'kudos': 3.0, 'congrats': 3.0, 'amazing': 2.5, 'awesome': 2.5,
    'great job': 3.0, 'impressed': 2.5, 'proud': 2.5, 'thanks': 2.0
}

@st.cache_resource
def load_model():
    analyzer = SentimentIntensityAnalyzer()
    analyzer.lexicon.update(STRESS_LEXICON)
    analyzer.lexicon.update(KUDOS_LEXICON)
    return analyzer

analyzer = load_model()

def analyze_pulse(message, msg_time):
    text_sentiment = analyzer.polarity_scores(message)
    text_score = text_sentiment['compound']
    
    time_stress_score = 0.0
    is_late = False
    start_work = datetime.time(9, 0)
    end_work = datetime.time(19, 0)
    
    if not (start_work <= msg_time <= end_work):
        time_stress_score = -0.7  
        is_late = True
            
    final_score = text_score + time_stress_score
    
    if final_score < -0.5:
        result_text = "HIGH STRESS / BURNOUT RISK"
        result_type = "error"
    elif final_score < 0:
        result_text = "MEDIUM STRESS"
        result_type = "warning"
    else:
        result_text = "LOW STRESS / POSITIVE"
        result_type = "success"
    
    is_kudos = False
    message_lower = message.lower()
    for kudo in KUDOS_LEXICON:
        if kudo in message_lower:
            is_kudos = True
            break
            
    return {
        "final_score": final_score,
        "result_text": result_text,
        "result_type": result_type,
        "is_late": is_late,
        "text_score": text_score,
        "time_stress_score": time_stress_score,
        "is_kudos": is_kudos
    }

st.set_page_config(
    page_title="Project Pulse", 
    page_icon="🚀", 
    layout="wide",
    initial_sidebar_state="collapsed"
)

custom_css = """
<style>
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    #about-content {
        animation: fadeInUp 0.8s ease-out;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    h1 {
        color: #FFD700;
        text-align: center;
        font-weight: 700;
    }
    .stAlert {
        border-radius: 10px;
        border: 1px solid #FFD700;
        box-shadow: 0 4px 12px 0 rgba(255, 215, 0, 0.15);
    }
    .stButton > button {
        border-radius: 10px;
        font-weight: 700;
        font-size: 1.1rem;
        width: 100%;
        padding: 10px 0;
    }
    .stTabs [data-baseweb="tab"] {
        font-weight: 600;
        font-size: 1.1rem;
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

st.title("Project Pulse: The Implicit Stress Detector")

tab1, tab2 = st.tabs(["🚀 Live Demo", "ℹ️ About This Project"])

with tab1:
    st.header("Live Prototype")
    st.write("This prototype demonstrates our model's ability to analyze 'Implicit Stress' (Text + Time) and 'Positive Recognition' (Kudos) in real-time.")

    col1, col2 = st.columns(2)
    
    with col1:
        message_input = st.text_area("Enter a sample team message:", "This deadline is impossible to meet.", height=150)
    
    with col2:
        time_input = st.time_input("Enter the time of the message:", datetime.time(16, 0))
    
    if st.button("Analyze Pulse", type="primary"):
        
        analysis = analyze_pulse(message_input, time_input)
        
        st.subheader("Analysis Result:")

        if analysis["result_type"] == "success":
            st.success(f"✅ {analysis['result_text']}")
        elif analysis["result_type"] == "warning":
            st.warning(f"⚠️ {analysis['result_text']}")
        else:
            st.error(f"🚨 {analysis['result_text']}")
        
        if analysis["is_kudos"]:
            st.success("🎉 Kudos Tracker: Positive recognition detected!")
            st.balloons()

        with st.expander("Show Detailed Analysis..."):
            st.metric(label="Final Combined Score", value=f"{analysis['final_score']:.2f}")
            
            det_col1, det_col2 = st.columns(2)
            det_col1.metric(label="Text Sentiment Score", value=f"{analysis['text_score']:.2f}")
            det_col2.metric(label="Time Stress Score", value=f"{analysis['time_stress_score']:.2f}")
            
            if analysis["is_late"]:
                st.info("ℹ️ Alert: A 'Time Stress Penalty' was applied for this message being sent outside of standard working hours.")

with tab2:
    st.markdown("""
    <div id="about-content">
    
    ### About This Project
    **Project Pulse** is an AI/ML prototype developed for **Anveshan 2.0** (Invertis University & Infinity).
    
    > **Our Mission:** To shape the leaders of tomorrow by providing them with tools to understand their team's 'Implicit Stress'—the hidden signals of burnout and pressure found in everyday communication.
    
    By moving from reactive to proactive leadership, we can build healthier, more effective teams.
    
    ---
    
    ### Meet the Team
    * 🧑‍💻 Sarthak Maurya
    * 🧑‍💻 Aadya Saraswat
    * 🧑‍💻 Saloni Kumari
    * 🧑‍💻 Shubhankar
    
    </div>
    """, unsafe_allow_html=True)