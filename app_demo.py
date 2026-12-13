import streamlit as st
import pandas as pd
import google.generativeai as genai

st.set_page_config(
    page_title="Electromagnetics AI Assessment & Early Warning",
    page_icon="⚡",
    layout="wide",
)

SHEET_ID = st.secrets["SHEET_ID"]
GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
ADMIN_PASSCODE = st.secrets.get("ADMIN_PASSCODE", "admin123")

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

ASSESSMENTS = ["Quiz_1", "Quiz_2", "Midterm_1", "Midterm_2"]
MAX_PER_TEST = 10
TOTAL_MAX = MAX_PER_TEST * len(ASSESSMENTS)

TOPIC_MAPPING = {
    "Quiz_1": "Electrostatics & Gauss's Law",
    "Quiz_2": "Magnetostatics & Ampere's Law",
    "Midterm_1": "Fields, Dielectrics & Boundary Conditions",
    "Midterm_2": "Induction, Maxwell's Equations & Waves",
}

UI_TEXT = {
    "ar": {
        "dir": "rtl",
        "align": "right",
        "hero_title": "⚡ نظام التحليل الذكي لنتائج Electromagnetics",
        "hero_sub": "منصة تحليل تشخيصي وخطط مذاكرة ذكية للطلاب ونظام إنذار مبكر للأستاذ والإدارة",
        "lang_label": "اللغة / Language",
        "tab_student": "👨‍🎓 بوابة الطالب (التشخيص وخطة المذاكرة)",
        "tab_admin": "🔐 لوحة المعلم والإدارة (الإنذار المبكر)",
        "enter_id": "أدخل كود الطالب (مثال: 101):",
        "student_banner": "الطالب: **{name}**  |  المجموع الكلي: **{total:.1f} / {max_total}**  |  متوسط الدفعة: **{avg:.1f} / {max_total}**",
        "not_found": "لم يتم العثور على كود الطالب هذا. تأكد من إدخال كود صحيح.",
        "chart_title": "📈 مقارنة أداء الطالب بمتوسط الدفعة",
        "evidence_title": "📌 مؤشرات الاستناد للتقرير (Evidence)",
        "col_test": "التقييم",
        "col_topic": "المحور العلمي",
        "col_score": "درجة الطالب",
        "col_avg": "متوسط الدفعة",
        "col_diff": "الفرق عن المتوسط",
        "series_student": "درجة الطالب",
        "series_avg": "متوسط الدفعة",
        "weakest_caption": "أكثر محور يحتاج مراجعة مقارنة بالدفعة: **{weakest}** | التغير من Quiz_1 إلى Midterm_2: **{delta:+.1f}**",
        "gen_student_btn": "🤖 توليد التقرير التشخيصي وخطة المذاكرة المخصصة",
        "spinner_student": "وكيل الإرشاد الأكاديمي يحلل الدرجات والمقارنات الإحصائية...",
        "report_student_title": "📋 التقرير التشخيصي وخطة المذاكرة",
        "admin_heading": "🔐 لوحة المعلم والإدارة — نظام الإنذار المبكر",
        "pass_prompt": "أدخل رمز الدخول الخاص بالمعلم أو الإدارة:",
        "login_btn": "دخول إلى اللوحة",
        "wrong_pass": "رمز الدخول غير صحيح.",
        "lock_btn": "قفل اللوحة",
        "r_low_total": "المجموع أقل من 60% ({total:.1f}/{max_total})",
        "r_drop_q1": "تراجع Midterm_2 ({m2:.1f}) عن Quiz_1 ({q1:.1f})",
        "r_drop_m1": "تراجع Midterm_2 ({m2:.1f}) عن Midterm_1 ({m1:.1f})",
        "col_reason": "سبب الإنذار المبكر",
        "m_total_students": "إجمالي الطلاب",
        "m_at_risk": "حالات الإنذار المبكر 🚨",
        "m_class_avg": "متوسط الدرجة الكلية",
        "at_risk_table": "جدول الطلاب المعرضين للتراجع وأسباب التنبيه",
        "gen_admin_btn": "🧠 توليد ملخص تحليلي وتوصيات للإدارة",
        "spinner_admin": "وكيل التحليل الأكاديمي يجهز التقرير بناءً على حالات الإنذار...",
        "report_admin_title": "📊 ملخص وتوصيات الإدارة",
        "prompt_lang": "العربية",
    },
    "en": {
        "dir": "ltr",
        "align": "left",
        "hero_title": "⚡ Electromagnetics AI Performance & Early Warning System",
        "hero_sub": "Diagnostic insights and personalized study plans for students, plus an early warning dashboard for instructors",
        "lang_label": "Language / اللغة",
        "tab_student": "👨‍🎓 Student Portal (Diagnosis & Study Plan)",
        "tab_admin": "🔐 Instructor & Admin Console (Early Warning)",
        "enter_id": "Enter Student ID (e.g., 101):",
        "student_banner": "Student: **{name}**  |  Total Score: **{total:.1f} / {max_total}**  |  Class Average: **{avg:.1f} / {max_total}**",
        "not_found": "Student ID not found. Please check the ID and try again.",
        "chart_title": "📈 Student Score vs. Class Average",
        "evidence_title": "📌 Analytical Evidence Metrics",
        "col_test": "Assessment",
        "col_topic": "Course Topic",
        "col_score": "Student Score",
        "col_avg": "Class Avg",
        "col_diff": "Diff vs Avg",
        "series_student": "Student Score",
        "series_avg": "Class Average",
        "weakest_caption": "Lowest relative topic vs. class: **{weakest}** | Change from Quiz_1 to Midterm_2: **{delta:+.1f}**",
        "gen_student_btn": "🤖 Generate Diagnostic Report & Personalized Study Plan",
        "spinner_student": "Academic Advisor Agent is analyzing scores and statistical comparisons...",
        "report_student_title": "📋 Diagnostic Report & Study Plan",
        "admin_heading": "🔐 Instructor & Admin Console — Early Warning System",
        "pass_prompt": "Enter the instructor or admin passcode:",
        "login_btn": "Unlock Console",
        "wrong_pass": "Incorrect passcode.",
        "lock_btn": "Lock Console",
        "r_low_total": "Total below 60% ({total:.1f}/{max_total})",
        "r_drop_q1": "Midterm_2 ({m2:.1f}) below Quiz_1 ({q1:.1f})",
        "r_drop_m1": "Midterm_2 ({m2:.1f}) below Midterm_1 ({m1:.1f})",
        "col_reason": "Early Warning Trigger",
        "m_total_students": "Total Students",
        "m_at_risk": "At-Risk Alerts 🚨",
        "m_class_avg": "Class Average Score",
        "at_risk_table": "At-Risk Students & Trigger Reasons",
        "gen_admin_btn": "🧠 Generate Executive Summary & Actionable Recommendations",
        "spinner_admin": "Analytics Agent is synthesizing the administrative report...",
        "report_admin_title": "📊 Executive Summary & Recommendations",
        "prompt_lang": "English",
    },
}

if "lang" not in st.session_state:
    st.session_state.lang = "ar"

top_l, top_r = st.columns([6, 1.4])
with top_r:
    choice = st.selectbox(
        UI_TEXT[st.session_state.lang]["lang_label"],
        options=["العربية", "English"],
        index=0 if st.session_state.lang == "ar" else 1,
        label_visibility="collapsed",
    )
    new_lang = "ar" if choice == "العربية" else "en"
    if new_lang != st.session_state.lang:
        st.session_state.lang = new_lang
        st.rerun()

t = UI_TEXT[st.session_state.lang]
border_side = "border-right" if t["dir"] == "rtl" else "border-left"

st.markdown(
    f"""
    <style>
    .main .block-container {{
        direction: {t["dir"]};
        text-align: {t["align"]};
        padding-top: 1.5rem;
        max-width: 1180px;
    }}
    .blue-hero {{
        background: linear-gradient(135deg, #0b1d3a 0%, #12356b 55%, #195393 100%);
        border: 1px solid rgba(125, 211, 252, 0.25);
        {border_side}: 5px solid #38bdf8;
        border-radius: 16px;
        padding: 22px 26px;
        margin-bottom: 18px;
        box-shadow: 0 10px 28px rgba(7, 24, 54, 0.35);
    }}
    .blue-title {{
        font-size: 1.75rem;
        font-weight: 700;
        color: #f0f9ff;
        margin: 0 0 6px 0;
    }}
    .blue-sub {{
        color: #bae6fd;
        font-size: 0.98rem;
        margin: 0;
    }}
    div[data-testid="stMetric"] {{
        background: linear-gradient(180deg, rgba(14, 116, 144, 0.14) 0%, rgba(15, 23, 42, 0.65) 100%);
        border: 1px solid rgba(56, 189, 248, 0.24);
        border-radius: 12px;
        padding: 12px 16px;
    }}
    .blue-card {{
        background: linear-gradient(180deg, rgba(12, 74, 110, 0.22) 0%, rgba(15, 23, 42, 0.72) 100%);
        border: 1px solid rgba(56, 189, 248, 0.28);
        {border_side}: 4px solid #38bdf8;
        border-radius: 14px;
        padding: 18px 22px;
        margin-top: 12px;
    }}
    .stButton > button {{
        background: linear-gradient(90deg, #0284c7 0%, #2563eb 100%);
        color: #ffffff;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.55rem 1.2rem;
    }}
    .stButton > button:hover {{
        background: linear-gradient(90deg, #0369a1 0%, #1d4ed8 100%);
        color: #ffffff;
    }}
    </style>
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
            t["col_test"]: test,
            t["col_topic"]: TOPIC_MAPPING[test],
            t["col_score"]: round(val, 1),
            t["col_avg"]: round(class_avg, 2),
            t["col_diff"]: round(diff, 2),
        })
        if diff < lowest_diff:
            lowest_diff = diff
            weakest_test = f"{test} ({TOPIC_MAPPING[test]})"

    trend_delta = float(s["Midterm_2"]) - float(s["Quiz_1"])
    return pd.DataFrame(rows), weakest_test, trend_delta


df = load_data()

st.markdown(
    f"""
    <div class="blue-hero">
        <div class="blue-title">{t["hero_title"]}</div>
        <p class="blue-sub">{t["hero_sub"]}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_student, tab_admin = st.tabs([t["tab_student"], t["tab_admin"]])

# ================= Student Portal =================
with tab_student:
    student_id = st.text_input(t["enter_id"], "").strip()

    if student_id:
        match = df[df["Student_ID"] == student_id]
        if not match.empty:
            s = match.iloc[0]
            class_total_avg = float(df["Total"].mean())

            st.info(
                t["student_banner"].format(
                    name=s["Name"],
                    total=s["Total"],
                    max_total=TOTAL_MAX,
                    avg=class_total_avg,
                )
            )

            cols = st.columns(len(ASSESSMENTS))
            for idx, test in enumerate(ASSESSMENTS):
                val = float(s[test])
                avg_val = float(df[test].mean())
                delta_val = val - avg_val
                cols[idx].metric(
                    label=test,
                    value=f"{val:.1f} / {MAX_PER_TEST}",
                    delta=f"{delta_val:+.1f} vs avg",
                    help=TOPIC_MAPPING[test],
                )

            evidence_df, weakest_test, trend_delta = build_student_evidence(s, df)

            col_chart, col_ev = st.columns([1.15, 1])
            with col_chart:
                st.markdown(f"#### {t['chart_title']}")
                chart_df = evidence_df.set_index(t["col_test"])[[t["col_score"], t["col_avg"]]]
                st.bar_chart(chart_df, color=["#38bdf8", "#1d4ed8"])

            with col_ev:
                st.markdown(f"#### {t['evidence_title']}")
                st.dataframe(evidence_df, use_container_width=True, hide_index=True)
                st.caption(t["weakest_caption"].format(weakest=weakest_test, delta=trend_delta))

            if st.button(t["gen_student_btn"]):
                with st.spinner(t["spinner_student"]):
                    evidence_records = evidence_df.to_dict(orient="records")
                    prompt = f"""
                    You are an intelligent academic advisor for an engineering Electromagnetics course.
                    Write your response strictly in {t["prompt_lang"]} and base your analysis directly on the provided numbers without inventing facts:
                    - Student Name: {s['Name']}
                    - Total Score: {s['Total']:.1f} / {TOTAL_MAX} (Class Average: {class_total_avg:.2f} / {TOTAL_MAX})
                    - Weakest topic relative to class: {weakest_test}
                    - Score change from Quiz_1 to Midterm_2: {trend_delta:+.1f}
                    - Assessment breakdown vs. class average: {evidence_records}

                    Provide:
                    1. A clear diagnostic summary citing the actual scores and relative strengths/weaknesses.
                    2. A structured 3-step personalized study plan targeting the weakest topics before the final exam.
                    """
                    res = model.generate_content(prompt)
                    st.markdown('<div class="blue-card">', unsafe_allow_html=True)
                    st.markdown(f"#### {t['report_student_title']}")
                    st.write(res.text)
                    st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.warning(t["not_found"])

# ================= Instructor & Admin Console =================
with tab_admin:
    st.subheader(t["admin_heading"])

    if "admin_unlocked" not in st.session_state:
        st.session_state.admin_unlocked = False

    if not st.session_state.admin_unlocked:
        passcode_input = st.text_input(t["pass_prompt"], type="password")
        if st.button(t["login_btn"]):
            if passcode_input == ADMIN_PASSCODE:
                st.session_state.admin_unlocked = True
                st.rerun()
            else:
                st.error(t["wrong_pass"])
    else:
        top_bar_l, top_bar_r = st.columns([5, 1])
        with top_bar_r:
            if st.button(t["lock_btn"]):
                st.session_state.admin_unlocked = False
                st.rerun()

        def flag_reason(row):
            reasons = []
            if row["Total"] < 0.6 * TOTAL_MAX:
                reasons.append(t["r_low_total"].format(total=row["Total"], max_total=TOTAL_MAX))
            if row["Midterm_2"] < row["Quiz_1"]:
                reasons.append(t["r_drop_q1"].format(m2=row["Midterm_2"], q1=row["Quiz_1"]))
            if row["Midterm_2"] < row["Midterm_1"]:
                reasons.append(t["r_drop_m1"].format(m2=row["Midterm_2"], m1=row["Midterm_1"]))
            return " | ".join(reasons)

        df_admin = df.copy()
        df_admin[t["col_reason"]] = df_admin.apply(flag_reason, axis=1)
        at_risk = df_admin[df_admin[t["col_reason"]] != ""]

        m1, m2, m3 = st.columns(3)
        m1.metric(t["m_total_students"], len(df_admin))
        m2.metric(t["m_at_risk"], len(at_risk))
        m3.metric(t["m_class_avg"], f"{df_admin['Total'].mean():.1f} / {TOTAL_MAX}")

        st.markdown(f"#### {t['at_risk_table']}")
        display_cols = ["Student_ID", "Name"] + ASSESSMENTS + ["Total", t["col_reason"]]
        st.dataframe(at_risk[display_cols], use_container_width=True, hide_index=True)

        if st.button(t["gen_admin_btn"]):
            with st.spinner(t["spinner_admin"]):
                records = at_risk[display_cols].to_dict(orient="records")
                admin_prompt = f"""
                You are an educational data analytics agent reporting to an Electromagnetics instructor and academic administration.
                Write your response strictly in {t["prompt_lang"]} and rely directly on the provided data:
                - Topic mapping: {TOPIC_MAPPING} (each assessment out of {MAX_PER_TEST})
                - At-risk students and trigger reasons: {records}

                Provide:
                1. Key assessments or topics showing recurring decline or low performance.
                2. Concise, actionable interventions before the final exam.
                """
                admin_res = model.generate_content(admin_prompt)
                st.markdown('<div class="blue-card">', unsafe_allow_html=True)
                st.markdown(f"#### {t['report_admin_title']}")
                st.write(admin_res.text)
                st.markdown("</div>", unsafe_allow_html=True)
