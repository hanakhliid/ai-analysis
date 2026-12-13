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


@st.cache_data(ttl=30)
def load_data():
    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=xlsx"
    df = pd.read_excel(url)
    df["Student_ID"] = df["Student_ID"].astype(str).str.strip()
    for col in ASSESSMENTS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    df["Total"] = df[ASSESSMENTS].sum(axis=1)
    return df


df = load_data()

st.title("⚡ نظام التحليل الذكي لنتائج Electromagnetics (AI Agents)")
st.caption("تحليل تشخيصي فوري للطالب + خطة مراجعة مخصصة + نظام إنذار مبكر للإدارة والأستاذ")
st.markdown("---")

tab_student, tab_admin = st.tabs([
    "👨‍🎓 بوابة الطالب (التشخيص وخطة المذاكرة)",
    "📊 لوحة المعلم والإدارة (الإنذار المبكر)",
])

# ================= بوابة الطالب =================
with tab_student:
    st.subheader("الاستعلام عن النتيجة والتحليل التشخيصي")
    student_id = st.text_input("أدخل كود الطالب (مثال: 101):", "").strip()

    if student_id:
        match = df[df["Student_ID"] == student_id]
        if not match.empty:
            s = match.iloc[0]
            st.success(f"الطالب: **{s['Name']}** | المجموع الكلي: **{s['Total']:.1f} / {TOTAL_MAX}**")

            cols = st.columns(len(ASSESSMENTS))
            scores_detail = {}
            for idx, test in enumerate(ASSESSMENTS):
                val = float(s[test])
                topic_name = TOPIC_MAPPING[test]
                scores_detail[f"{test} ({topic_name})"] = f"{val}/{MAX_PER_TEST}"
                cols[idx].metric(
                    label=f"{test}",
                    value=f"{val:.1f} / {MAX_PER_TEST}",
                    help=topic_name,
                )

            st.subheader("📈 توزيع الدرجات عبر التقييمات والوحدات")
            chart_df = pd.DataFrame({
                "التقييم": [f"{t} - {TOPIC_MAPPING[t]}" for t in ASSESSMENTS],
                "الدرجة": [float(s[t]) for t in ASSESSMENTS],
            }).set_index("التقييم")
            st.bar_chart(chart_df)

            if st.button("🤖 توليد التقرير التشخيصي وخطة المذاكرة المخصصة"):
                with st.spinner("وكيل الإرشاد الأكاديمي يحلل أداءك في Electromagnetics..."):
                    prompt = f"""
                    أنت مساعد أكاديمي ذكي متخصص في مادة Electromagnetics لطلاب الهندسة.
                    اسم الطالب: {s['Name']}
                    درجاته في التقييمات (كل تقييم من {MAX_PER_TEST}):
                    {scores_detail}
                    المجموع الكلي: {s['Total']:.1f} من {TOTAL_MAX}.

                    المطلوب باللغة العربية وبأسلوب واضح ومنظم:
                    1. تشخيص نقاط القوة ونقاط الضعف بناءً على مقارنة درجاته في التقييمات المختلفة (Quiz_1, Quiz_2, Midterm_1, Midterm_2).
                    2. خطة مراجعة مخصصة (Personalized Study Plan) من 3 خطوات عملية مركزة على الأجزاء الأضعف قبل الامتحان النهائي.
                    """
                    res = model.generate_content(prompt)
                    st.info(res.text)
        else:
            st.warning("لم يتم العثور على كود الطالب هذا. تأكد من إدخال كود صحيح.")

# ================= لوحة المعلم والإدارة =================
with tab_admin:
    st.subheader("🚨 نظام الإنذار المبكر (Early Warning System)")

    # تعريف حالة الخطر: إجمالي أقل من 60% أو تراجع ملحوظ في Midterm_2 مقارنة بـ Quiz_1 أو Midterm_1
    at_risk = df[
        (df["Total"] < 0.6 * TOTAL_MAX)
        | (df["Midterm_2"] < df["Quiz_1"])
        | (df["Midterm_2"] < df["Midterm_1"])
    ]

    m1, m2, m3 = st.columns(3)
    m1.metric("إجمالي الطلاب", len(df))
    m2.metric("حالات الإنذار المبكر 🚨", len(at_risk))
    m3.metric("متوسط الدرجة الكلية", f"{df['Total'].mean():.1f} / {TOTAL_MAX}")

    st.markdown("### الطلاب المعرضون للتراجع الدراسي")
    display_cols = ["Student_ID", "Name"] + ASSESSMENTS + ["Total"]
    st.dataframe(at_risk[display_cols], use_container_width=True)

    if st.button("🧠 توليد ملخص تحليلي وتوصيات للإدارة"):
        with st.spinner("وكيل التحليل الأكاديمي يجهز التقرير للإدارة..."):
            records = at_risk[display_cols].to_dict(orient="records")
            admin_prompt = f"""
            أنت محلل بيانات تعليمية (AI Analytics Agent) تقدم تقريرًا مختصرًا لأستاذ مادة Electromagnetics والإدارة الأكاديمية.
            الربط المرجعي للتقييمات: {TOPIC_MAPPING} (كل تقييم من {MAX_PER_TEST}).
            بيانات الطلاب المعرضين للتراجع أو الإنذار المبكر:
            {records}

            المطلوب باللغة العربية:
            1. تحديد أبرز المحاور أو التقييمات التي يظهر فيها تراجع متكرر.
            2. توصيات عملية سريعة لدعم هؤلاء الطلاب قبل الامتحان النهائي.
            """
            admin_res = model.generate_content(admin_prompt)
            st.warning(admin_res.text)
