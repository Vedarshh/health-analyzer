import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from utils import extract_text, summarize, risk_analysis, generate_recommendations, chatbot

st.set_page_config(
    page_title="AI Health Analyzer",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1.5rem 0;
        background: linear-gradient(135deg, #1C2433 0%, #0E1117 100%);
        border-radius: 12px;
        margin-bottom: 2rem;
        border: 1px solid #2D3748;
    }
    .main-header h1 { color: #4CAF50; margin: 0; font-size: 2.4rem; }
    .main-header p { color: #9CA3AF; margin: 0.5rem 0 0; font-size: 1rem; }

    .disclaimer-box {
        background: #1a1f2e;
        border-left: 4px solid #F59E0B;
        padding: 0.8rem 1.2rem;
        border-radius: 0 8px 8px 0;
        margin-bottom: 1.5rem;
        font-size: 0.85rem;
        color: #D1D5DB;
    }
    .section-card {
        background: #1C2433;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #2D3748;
        margin-bottom: 1.5rem;
    }
    .section-title {
        font-size: 1.2rem;
        font-weight: 700;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .risk-badge {
        display: inline-block;
        padding: 0.3rem 1rem;
        border-radius: 20px;
        font-weight: 700;
        font-size: 1rem;
    }
    .chat-user {
        background: #2D3748;
        border-radius: 12px 12px 2px 12px;
        padding: 0.8rem 1.1rem;
        margin: 0.5rem 0;
        max-width: 80%;
        margin-left: auto;
        color: #F9FAFB;
    }
    .chat-assistant {
        background: #1a2d1a;
        border: 1px solid #2D6A2D;
        border-radius: 12px 12px 12px 2px;
        padding: 0.8rem 1.1rem;
        margin: 0.5rem 0;
        max-width: 85%;
        color: #F9FAFB;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #4CAF50, #388E3C);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.6rem 1.5rem;
        transition: all 0.2s;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #66BB6A, #4CAF50);
        transform: translateY(-1px);
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
    <h1>🏥 AI Health Analyzer</h1>
    <p>Upload your medical report and get instant AI-powered insights, risk analysis, and personalized recommendations</p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="disclaimer-box">
    ⚠️ <strong>Medical Disclaimer:</strong> This AI provides general guidance only and is not a substitute for professional medical advice. Always consult a qualified doctor or healthcare provider for diagnosis and treatment.
</div>
""", unsafe_allow_html=True)

if "report_text" not in st.session_state:
    st.session_state.report_text = None
if "summary" not in st.session_state:
    st.session_state.summary = None
if "risk" not in st.session_state:
    st.session_state.risk = None
if "recommendations" not in st.session_state:
    st.session_state.recommendations = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "analyzed" not in st.session_state:
    st.session_state.analyzed = False

with st.sidebar:
    st.markdown("### 📁 Upload Medical Report")
    uploaded_file = st.file_uploader(
        "Choose your report file",
        type=["pdf", "docx", "txt"],
        help="Supported formats: PDF, DOCX, TXT",
    )

    if uploaded_file:
        st.success(f"✅ **{uploaded_file.name}** uploaded")
        st.caption(f"Size: {uploaded_file.size / 1024:.1f} KB")

        if st.button("🔍 Analyze Report", use_container_width=True):
            with st.spinner("Extracting text from document..."):
                text = extract_text(uploaded_file)

            if not text or text.startswith("Error"):
                st.error(f"Could not read the file. {text}")
            else:
                st.session_state.report_text = text

                with st.spinner("Generating AI summary..."):
                    st.session_state.summary = summarize(text)

                with st.spinner("Detecting health risks..."):
                    st.session_state.risk = risk_analysis(text)

                with st.spinner("Creating personalized recommendations..."):
                    st.session_state.recommendations = generate_recommendations(text)

                st.session_state.chat_history = []
                st.session_state.analyzed = True
                st.success("Analysis complete!")
                st.rerun()

    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.caption(
        "This app uses **LLaMA 3 (8B)** via Groq to analyze medical documents "
        "and provide easy-to-understand summaries, risk assessments, and health recommendations."
    )

    if st.session_state.analyzed and st.session_state.report_text:
        st.markdown("---")
        st.markdown("### 📥 Report Preview")
        with st.expander("View extracted text"):
            st.text_area("Raw text", st.session_state.report_text[:1000] + "...", height=200, disabled=True)

if not st.session_state.analyzed:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="section-card" style="text-align:center">
            <div style="font-size:2.5rem">📄</div>
            <h3>Upload</h3>
            <p style="color:#9CA3AF">Upload your PDF, DOCX, or TXT medical report from the sidebar</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="section-card" style="text-align:center">
            <div style="font-size:2.5rem">🤖</div>
            <h3>Analyze</h3>
            <p style="color:#9CA3AF">AI extracts key findings, detects risks and generates recommendations</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="section-card" style="text-align:center">
            <div style="font-size:2.5rem">💬</div>
            <h3>Chat</h3>
            <p style="color:#9CA3AF">Ask the AI chatbot any questions about your report</p>
        </div>
        """, unsafe_allow_html=True)

    st.info("👈 Upload a medical report in the sidebar to get started.")

else:
    tab1, tab2, tab3, tab4 = st.tabs(["🧠 Summary", "⚠️ Risk Analysis", "🍎 Recommendations", "💬 Chatbot"])

    with tab1:
        st.markdown('<div class="section-title">🧠 AI Medical Summary</div>', unsafe_allow_html=True)
        if st.session_state.summary:
            st.markdown(st.session_state.summary)
        else:
            st.info("No summary available.")

    with tab2:
        st.markdown('<div class="section-title">⚠️ Health Risk Assessment</div>', unsafe_allow_html=True)
        risk = st.session_state.risk

        if risk:
            col_left, col_right = st.columns([1, 1])

            with col_left:
                level = risk["level"]
                color_map = {"Low": "#4CAF50", "Medium": "#F59E0B", "High": "#EF4444"}
                badge_color = color_map.get(level, "#9CA3AF")

                st.markdown(f"""
                <div class="section-card" style="text-align:center">
                    <p style="color:#9CA3AF;margin-bottom:0.3rem">Overall Risk Level</p>
                    <div style="font-size:3rem">{risk['emoji']}</div>
                    <div class="risk-badge" style="background:{badge_color}22; color:{badge_color}; border:2px solid {badge_color}; margin:0.5rem 0">
                        {level} Risk
                    </div>
                    <p style="color:#9CA3AF;margin-top:0.5rem">Risk Score: <strong style="color:#F9FAFB">{risk['score']}</strong></p>
                </div>
                """, unsafe_allow_html=True)

                if risk["detected"]:
                    st.markdown("**Detected Conditions:**")
                    for cond in risk["detected"]:
                        st.markdown(f"- {cond}")
                else:
                    st.success("No major risk indicators detected in the report.")

            with col_right:
                fig = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=risk["score"],
                    title={"text": "Risk Score", "font": {"color": "#FAFAFA"}},
                    gauge={
                        "axis": {"range": [0, 20], "tickfont": {"color": "#9CA3AF"}},
                        "bar": {"color": badge_color},
                        "bgcolor": "#1C2433",
                        "bordercolor": "#2D3748",
                        "steps": [
                            {"range": [0, 3], "color": "#1a2d1a"},
                            {"range": [3, 7], "color": "#2d2a1a"},
                            {"range": [7, 20], "color": "#2d1a1a"},
                        ],
                        "threshold": {
                            "line": {"color": badge_color, "width": 3},
                            "thickness": 0.75,
                            "value": risk["score"],
                        },
                    },
                    number={"font": {"color": "#FAFAFA"}},
                ))
                fig.update_layout(
                    paper_bgcolor="#1C2433",
                    plot_bgcolor="#1C2433",
                    font_color="#FAFAFA",
                    height=280,
                    margin=dict(t=40, b=10, l=20, r=20),
                )
                st.plotly_chart(fig, use_container_width=True)

                if risk["detected"]:
                    labels = risk["detected"]

                    fig2 = px.bar(
                        x=labels,
                        y=[RISK_KEYWORDS_MAP_LOCAL.get(c.lower().replace(" ", " "), 2) for c in labels],
                        labels={"x": "Condition", "y": "Weight"},
                        color=labels,
                        title="Detected Conditions by Risk Weight",
                    )
                    fig2.update_layout(
                        paper_bgcolor="#1C2433",
                        plot_bgcolor="#1C2433",
                        font_color="#FAFAFA",
                        showlegend=False,
                        height=250,
                        margin=dict(t=40, b=10, l=20, r=20),
                        title_font_color="#FAFAFA",
                    )
                    st.plotly_chart(fig2, use_container_width=True)

    with tab3:
        st.markdown('<div class="section-title">🍎 Diet & Lifestyle Recommendations</div>', unsafe_allow_html=True)
        if st.session_state.recommendations:
            st.markdown(st.session_state.recommendations)
        else:
            st.info("No recommendations available.")

    with tab4:
        st.markdown('<div class="section-title">💬 AI Health Chatbot</div>', unsafe_allow_html=True)
        st.caption("Ask me anything about your report — what you can eat, what to avoid, or general health questions.")

        chat_container = st.container()
        with chat_container:
            if not st.session_state.chat_history:
                st.markdown("""
                <div class="chat-assistant">
                    👋 Hello! I've read your medical report and I'm here to help. Ask me anything — for example:<br>
                    • "Can I eat tomatoes?"<br>
                    • "Is milk safe for me?"<br>
                    • "What exercises should I do?"<br>
                    • "What should I completely avoid?"
                </div>
                """, unsafe_allow_html=True)
            else:
                for msg in st.session_state.chat_history:
                    if msg["role"] == "user":
                        st.markdown(f'<div class="chat-user">🧑 {msg["content"]}</div>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="chat-assistant">🤖 {msg["content"]}</div>', unsafe_allow_html=True)

        st.markdown("---")
        with st.form("chat_form", clear_on_submit=True):
            col_input, col_btn = st.columns([5, 1])
            with col_input:
                user_input = st.text_input(
                    "Your question",
                    placeholder="e.g. Can I eat dairy products?",
                    label_visibility="collapsed",
                )
            with col_btn:
                send = st.form_submit_button("Send")

        if send and user_input.strip():
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            with st.spinner("Thinking..."):
                response = chatbot(user_input, st.session_state.report_text, st.session_state.chat_history)
            st.session_state.chat_history.append({"role": "assistant", "content": response})
            st.rerun()

        if st.session_state.chat_history:
            if st.button("🗑️ Clear Chat History"):
                st.session_state.chat_history = []
                st.rerun()

RISK_KEYWORDS_MAP_LOCAL = {
    "diabetes": 3,
    "hypertension": 4,
    "cancer": 5,
    "thyroid": 2,
    "cholesterol": 2,
    "heart disease": 4,
    "obesity": 3,
    "anemia": 2,
    "kidney disease": 4,
    "liver disease": 4,
    "stroke": 5,
    "arthritis": 2,
    "asthma": 2,
    "depression": 2,
    "anxiety": 1,
}
