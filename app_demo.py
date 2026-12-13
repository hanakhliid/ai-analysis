from pathlib import Path
import streamlit as st
import pandas as pd
import google.generativeai as genai

st.set_page_config(
    page_title="AI Academic Analyzer | Sample: Electromagnetics",
    page_icon="⚡",
    layout="wide",
)

SHEET_ID = st.secrets["SHEET_ID"]
GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
ADMIN_PASSCODE = st.secrets.get("ADMIN_PASSCODE", "admin123")

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

COURSE_EXAMPLE = "Electromagnetics (مثال تطبيقي: الكهرومغناطيسية)"
ASSESSMENTS = ["Quiz_1", "Quiz_2", "Midterm_1", "Midterm_2"]
MAX_PER_TEST = 10
TOTAL_MAX = MAX_PER_TEST * len(ASSESSMENTS)

TOPIC_MAPPING = {
    "Quiz_1": "Electrostatics & Gauss's Law | الكهروستاتيكا وقانون جاوس",
    "Quiz_2": "Magnetostatics & Ampere's Law | المغناطيسية الساكنة وقانون أمبير",
    "Midterm_1": "Fields, Dielectrics & Boundary Conditions | المجالات والعوازل والشروط الحدية",
    "Midterm_2": "Induction, Maxwell's Equations & Waves | الحث ومعادلات ماكسويل والموجات",
}

st.markdown(
    """
    <style>
    .stApp {
        background-color: #f4f8fd;
        color: #0f172a;
    }
    .main .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        max-width: 1220px;
    }
    /* جعل النصوص والليبلز واضحة بتباين عالٍ */
    label, .stTextInput label, .stMarkdown p, .stMarkdown span {
        color: #0f172a !important;
    }
    .stTextInput input {
        color: #0f172a !important;
        background-color: #ffffff !important;
        border: 1.5px solid #93c5fd !important;
        border-radius: 10px !important;
    }
    .stTextInput input:focus {
        border-color: #1d4ed8 !important;
        box-shadow: 0 0 0 2px rgba(29, 78, 216, 0.15) !important;
    }
    /* تحسين وضوح التبويبات النشطة وغير النشطة */
    button[data-baseweb="tab"] {
        color: #1e3a8a !important;
        background-color: #e0efff !important;
        border: 1px solid #bfdbfe !important;
        border-radius: 10px 10px 0 0 !important;
        font-weight: 600 !important;
        padding: 10px 18px !important;
        margin-right: 6px !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #ffffff !important;
        background: linear-gradient(90deg, #1d4ed8 0%, #0284c7 100%) !important;
        border-color: #1d4ed8 !important;
    }
    .bilingual-hero {
        background: linear-gradient(120deg, #eff6ff 0%, #dbeafe 55%, #ffffff 100%);
        border: 1px solid #93c5fd;
        border-top: 4px solid #1d4ed8;
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 18px;
        box-shadow: 0 6px 20px rgba(29, 78, 216, 0.08);
    }
    .hero-pair {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 20px;
        flex-wrap: wrap;
    }
    .hero-en {
        flex: 1 1 320px;
        text-align: left;
        direction: ltr;
    }
    .hero-ar {
        flex: 1 1 320px;
        text-align: right;
        direction: rtl;
    }
    .hero-en h1, .hero-ar h2 {
        color: #1e3a8a !important;
        margin: 0 0 6px 0;
        font-weight: 700;
    }
    .hero-en h1 {
        font-size: 1.5rem;
    }
    .hero-ar h2 {
        font-size: 1.5rem;
    }
    .hero-en p, .hero-ar p {
        color: #1e293b !important;
        margin: 0;
        font-size: 0.94rem;
        line-height: 1.5;
    }
    .sample-badge {
        display: inline-block;
        margin-top: 10px;
        padding: 4px 12px;
        border-radius: 999px;
        background-color: #1d4ed8;
        color: #ffffff !important;
        font-size: 0.82rem;
        font-weight: 600;
    }
    .side-by-side {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 14px;
        flex-wrap: wrap;
        margin-bottom: 8px;
    }
    .lbl-en {
        direction: ltr;
        text-align: left;
        color: #1e40af !important;
        font-weight: 600;
        flex: 1 1 240px;
    }
    .lbl-ar {
        direction: rtl;
        text-align: right;
        color: #0f172a !important;
        font-weight: 700;
        flex: 1 1 240px;
    }
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #93c5fd;
        border-bottom: 3px solid #2563eb;
        border-radius: 12px;
        padding: 12px 16px;
        box-shadow: 0 2px 8px rgba(30, 64, 175, 0.06);
    }
    div[data-testid="stMetric"] label {
        color: #1e40af !important;
        font-weight: 700 !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #0f172a !important;
    }
    .result-box {
        background-color: #ffffff;
        border: 1px solid #93c5fd;
        border-right: 5px solid #1d4ed8;
        border-left: 5px solid #0284c7;
        border-radius: 14px;
        padding: 18px 22px;
        margin-top: 12px;
        box-shadow: 0 4px 14px rgba(29, 78, 216, 0.07);
    }
    .stButton > button {
        background: linear-gradient(90deg, #1d4ed8 0%, #0284c7 100%);
        color: #ffffff !important;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.55rem 1.25rem;
    }
    .stButton > button:hover {
        background: linear-gradient(90deg, #1e40af 0%, #0369a1 100%);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

EM_WAVE_SVG = """
<svg viewBox="0 0 360 128" width="100%" height="122" xmlns="http://www.w3.org/2000/svg">
  <rect x="0" y="0" width="360" height="128" rx="14" fill="#1d4ed8"/>
  <circle cx="315" cy="28" r="42" fill="#38bdf8" opacity="0.22"/>
  <circle cx="48" cy="100" r="34" fill="#93c5fd" opacity="0.20"/>
  <line x1="22" y1="64" x2="232" y2="64" stroke="#bfdbfe" stroke-width="1.5" stroke-dasharray="4 4"/>
  <path d="M 22 64 Q 48 18, 75 64 T 128 64 T 181 64 T 232 64" fill="none" stroke="#ffffff" stroke-width="3"/>
  <path d="M 22 64 Q 48 100, 75 64 T 128 64 T 181 64 T 232 64" fill="none" stroke="#7dd3fc" stroke-width="2.5"/>
  <text x="242" y="48" fill="#ffffff" font-size="13" font-weight="bold">General Analyzer</text>
  <text x="242" y="69" fill="#dbeafe" font-size="11">Case: Electromagnetics</text>
  <text x="242" y="89" fill="#bae6fd" font-size="11">AI Agents + Alerts</text>
</svg>
"""


def render_pair(ar_text, en_text, tag="p"):
    st.markdown(
        f"""
        <div class="side-by-side">
            <div class="lbl-ar"><{tag} style="margin:0;">{ar_text}</{tag}></div>
            <div class="lbl-en"><{tag} style="margin:0;">{en_text}</{tag}></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(ttl=30)
def load_data():
    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=xlsx"
    df = pd.read_excel(url)
    df["Student_ID"] = df["Student_ID"].astype(str).str.strip()
    for col in ASSESSMENTS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    df["Total"] = df[ASSESSMENTS].sum(axis=1)
    return df


def build_student_evidence(s, class_df):
    rows = []
    weakest_test = None
    lowest_diff = 999.0

    for test in ASSESSMENTS:
        val = float(s[test])
        class_avg = float(class_df[test].mean())
        diff = val - class_avg
        rows.append({
            "Assessment | التقييم": test,
            "Topic | المحور": TOPIC_MAPPING[test],
            "Score | الدرجة": round(val, 1),
            "Class Avg | المتوسط": round(class_avg, 2),
            "Diff | الفارق": round(diff, 2),
        })
        if diff < lowest_diff:
            lowest_diff = diff
            weakest_test = f"{test} ({TOPIC_MAPPING[test]})"

    trend_delta = float(s["Midterm_2"]) - float(s["Quiz_1"])
    return pd.DataFrame(rows), weakest_test, trend_delta


df = load_data()

hero_left, hero_right = st.columns([3.4, 1.3])
with hero_left:
    st.markdown(
        """
        <div class="bilingual-hero">
            <div class="hero-pair">
                <div class="hero-ar">
                    <h2>⚡ منصة التحليل الأكاديمي الذكي بالذكاء الاصطناعي</h2>
                    <p>نظام عام لتحليل أداء الطلاب وتوليد خطط مذاكرة وإنذار مبكر لأي مقرر دراسي</p>
                    <span class="sample-badge">مثال تطبيقي: Electromagnetics (الكهرومغناطيسية)</span>
                </div>
                <div class="hero-en">
                    <h1>⚡ General AI Academic Analyzer</h1>
                    <p>Domain-adaptable platform for student diagnostics, study plans & early warnings</p>
                    <span class="sample-badge">Sample Course: Electromagnetics</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with hero_right:
    custom_img = Path("banner.png")
    if custom_img.exists():
        st.image(str(custom_img), use_container_width=True)
    else:
        st.markdown(EM_WAVE_SVG, unsafe_allow_html=True)

tab_student, tab_admin = st.tabs([
    "👨‍🎓 Student Portal | بوابة الطالب",
    "🔐 Instructor & Admin | لوحة المعلم والإدارة",
])

# ================= Student Portal | بوابة الطالب =================
with tab_student:
    render_pair(
        "الاستعلام عن النتيجة والتحليل التشخيصي",
        "Student Score Lookup & Diagnostic Analysis",
        tag="h3",
    )
    student_id = st.text_input("Enter Student ID | أدخل كود الطالب (e.g., 101):", "").strip()

    if student_id:
        match = df[df["Student_ID"] == student_id]
        if not match.empty:
            s = match.iloc[0]
            class_total_avg = float(df["Total"].mean())

            st.markdown(
                f"""
                <div class="result-box">
                    <div class="side-by-side">
                        <div class="lbl-ar">الطالب: <strong>{s['Name']}</strong> | المجموع: <strong>{s['Total']:.1f} / {TOTAL_MAX}</strong> | متوسط الدفعة: <strong>{class_total_avg:.1f} / {TOTAL_MAX}</strong></div>
                        <div class="lbl-en">Student: <strong>{s['Name']}</strong> | Total: <strong>{s['Total']:.1f} / {TOTAL_MAX}</strong> | Class Avg: <strong>{class_total_avg:.1f} / {TOTAL_MAX}</strong></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.write("")

            cols = st.columns(len(ASSESSMENTS))
            for idx, test in enumerate(ASSESSMENTS):
                val = float(s[test])
                avg_val = float(df[test].mean())
                delta_val = val - avg_val
                cols[idx].metric(
                    label=f"{test}",
                    value=f"{val:.1f} / {MAX_PER_TEST}",
                    delta=f"{delta_val:+.1f} vs avg",
                    help=TOPIC_MAPPING[test],
                )

            evidence_df, weakest_test, trend_delta = build_student_evidence(s, df)

            col_chart, col_ev = st.columns([1.15, 1])
            with col_chart:
                render_pair("مقارنة الدرجات بمتوسط الدفعة", "Score vs. Class Average", tag="h4")
                chart_df = evidence_df.set_index("Assessment | التقييم")[
                    ["Score | الدرجة", "Class Avg | المتوسط"]
                ]
                st.bar_chart(chart_df, color=["#1d4ed8", "#7dd3fc"])

            with col_ev:
                render_pair("مؤشرات الأدلة الحسابية", "Analytical Evidence Metrics", tag="h4")
                st.dataframe(evidence_df, use_container_width=True, hide_index=True)
                st.caption(
                    f"Lowest vs. class: {weakest_test} | Quiz_1 → Midterm_2: {trend_delta:+.1f}"
                )

            if st.button("🤖 Generate Bilingual Report & Study Plan | توليد التقرير وخطة المذاكرة"):
                with st.spinner("Analyzing scores & generating bilingual report | جاري تحليل الدرجات..."):
                    evidence_records = evidence_df.to_dict(orient="records")
                    prompt = f"""
                    You are an intelligent academic advisor for a general AI academic analysis platform demonstrated on {COURSE_EXAMPLE}.
                    Base your analysis strictly on these numbers without inventing facts:
                    - Student Name: {s['Name']}
                    - Total Score: {s['Total']:.1f} / {TOTAL_MAX} (Class Average: {class_total_avg:.2f} / {TOTAL_MAX})
                    - Lowest relative topic vs. class: {weakest_test}
                    - Change from Quiz_1 to Midterm_2: {trend_delta:+.1f}
                    - Assessment breakdown: {evidence_records}

                    Write a clear, concise response that presents BOTH English and Arabic paired point-by-point (English first, then Arabic right below each point) covering:
                    1. Diagnostic summary of strengths and weaknesses based on actual scores.
                    2. A 3-step personalized study plan targeting the weakest topics before the final exam.
                    """
                    res = model.generate_content(prompt)
                    st.markdown('<div class="result-box">', unsafe_allow_html=True)
                    render_pair(
                        "📋 التقرير التشخيصي وخطة المذاكرة",
                        "📋 Diagnostic Report & Study Plan",
                        tag="h4",
                    )
                    st.write(res.text)
                    st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.warning("Student ID not found | كود الطالب غير موجود")

# ================= Instructor & Admin | لوحة المعلم والإدارة =================
with tab_admin:
    render_pair(
        "🔐 لوحة المعلم والإدارة — نظام الإنذار المبكر",
        "🔐 Instructor & Admin Console — Early Warning System",
        tag="h3",
    )

    if "admin_unlocked" not in st.session_state:
        st.session_state.admin_unlocked = False

    if not st.session_state.admin_unlocked:
        passcode_input = st.text_input(
            "Enter Admin Passcode | أدخل رمز الدخول للإدارة:", type="password"
        )
        if st.button("Unlock | دخول"):
            if passcode_input == ADMIN_PASSCODE:
                st.session_state.admin_unlocked = True
                st.rerun()
            else:
                st.error("Invalid passcode | رمز الدخول غير صحيح")
    else:
        _, top_r = st.columns([6, 1.3])
        with top_r:
            if st.button("Lock | قفل اللوحة"):
                st.session_state.admin_unlocked = False
                st.rerun()

        def flag_reason(row):
            reasons = []
            if row["Total"] < 0.6 * TOTAL_MAX:
                reasons.append(f"<60% ({row['Total']:.1f}/{TOTAL_MAX}) | أقل من 60%")
            if row["Midterm_2"] < row["Quiz_1"]:
                reasons.append(f"Drop vs Quiz_1 ({row['Midterm_2']:.1f}<{row['Quiz_1']:.1f}) | تراجع عن كويز 1")
            if row["Midterm_2"] < row["Midterm_1"]:
                reasons.append(f"Drop vs Midterm_1 ({row['Midterm_2']:.1f}<{row['Midterm_1']:.1f}) | تراجع عن ميد 1")
            return " ; ".join(reasons)

        df_admin = df.copy()
        df_admin["Alert Reason | سبب الإنذار"] = df_admin.apply(flag_reason, axis=1)
        at_risk = df_admin[df_admin["Alert Reason | سبب الإنذار"] != ""]

        m1, m2, m3 = st.columns(3)
        m1.metric("Total Students | إجمالي الطلاب", len(df_admin))
        m2.metric("Early Warnings | حالات الإنذار 🚨", len(at_risk))
        m3.metric("Class Average | متوسط الدفعة", f"{df_admin['Total'].mean():.1f} / {TOTAL_MAX}")

        render_pair(
            "الطلاب المعرضون للتراجع وأسباب التنبيه",
            "At-Risk Students & Early Warning Triggers",
            tag="h4",
        )
        display_cols = ["Student_ID", "Name"] + ASSESSMENTS + ["Total", "Alert Reason | سبب الإنذار"]
        st.dataframe(at_risk[display_cols], use_container_width=True, hide_index=True)

        if st.button("🧠 Generate Bilingual Admin Summary | توليد ملخص الإدارة"):
            with st.spinner("Generating bilingual executive report | جاري إعداد التقرير..."):
                records = at_risk[display_cols].to_dict(orient="records")
                admin_prompt = f"""
                You are an educational data analytics agent on a general AI academic analyzer demonstrated on {COURSE_EXAMPLE}, reporting to an instructor and academic administration.
                Rely directly on the provided data:
                - Topic mapping: {TOPIC_MAPPING} (each assessment out of {MAX_PER_TEST})
                - At-risk students and trigger reasons: {records}

                Write a concise response with BOTH English and Arabic paired point-by-point (English first, then Arabic right below each point) covering:
                1. Key assessments or topics showing recurring decline or low performance.
                2. Actionable interventions before the final exam.
                """
                admin_res = model.generate_content(admin_prompt)
                st.markdown('<div class="result-box">', unsafe_allow_html=True)
                render_pair(
                    "📊 ملخص وتوصيات الإدارة",
                    "📊 Executive Summary & Recommendations",
                    tag="h4",
                )
                st.write(admin_res.text)
                st.markdown("</div>", unsafe_allow_html=True)
