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

# تنسيق بصري RTL وبطاقات مريحة للعين
st.markdown(
    """
    <style>
    .main .block-container {
        direction: rtl;
        text-align: right;
        padding-top: 1.8rem;
        max-width: 1180px;
    }
    .hero-box {
        background: linear-gradient(135deg, #161b26 0%, #232b3e 100%);
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-right: 5px solid #e06c75;
        border-radius: 14px;
        padding: 20px 24px;
        margin-bottom: 18px;
    }
    .hero-title {
        font-size: 1.75rem;
        font-weight: 700;
        color: #f8fafc;
        margin: 0 0 6px 0;
    }
    .hero-sub {
        color: #cbd5e1;
        font-size: 0.98rem;
        margin: 0;
    }
    div[data-testid="stMetric"] {
        background-color: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 12px 16px;
    }
    .evidence-card {
        background-color: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.09);
        border-radius: 12px;
        padding: 16px 20px;
        margin-top: 12px;
    }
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
            "التقييم": test,
            "المحور العلمي": TOPIC_MAPPING[test],
            "درجة الطالب": round(val, 1),
            "متوسط الدفعة": round(class_avg, 2),
            "الفرق عن المتوسط": round(diff, 2),
        })
        if diff < lowest_diff:
            lowest_diff = diff
            weakest_test = f"{test} ({TOPIC_MAPPING[test]})"

    trend_delta = float(s["Midterm_2"]) - float(s["Quiz_1"])
    return pd.DataFrame(rows), weakest_test, trend_delta


df = load_data()

st.markdown(
    """
    <div class="hero-box">
        <div class="hero-title">⚡ نظام التحليل الذكي لنتائج Electromagnetics</div>
        <p class="hero-sub">منصة تجمع بين التحليل الإحصائي للأداء، ووكلاء الذكاء الاصطناعي لتوليد خطط المذاكرة، ونظام الإنذار المبكر</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_student, tab_admin = st.tabs([
    "👨‍🎓 بوابة الطالب (التشخيص وخطة المذاكرة)",
    "🔐 لوحة المعلم والإدارة (الإنذار المبكر)",
])

# ================= بوابة الطالب =================
with tab_student:
    st.subheader("الاستعلام عن النتيجة والتحليل التشخيصي")
    student_id = st.text_input("أدخل كود الطالب (مثال: 101):", "").strip()

    if student_id:
        match = df[df["Student_ID"] == student_id]
        if not match.empty:
            s = match.iloc[0]
            class_total_avg = float(df["Total"].mean())

            st.success(
                f"الطالب: **{s['Name']}**  |  المجموع الكلي: **{s['Total']:.1f} / {TOTAL_MAX}**  |  متوسط الدفعة: **{class_total_avg:.1f} / {TOTAL_MAX}**"
            )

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
                st.markdown("#### 📈 مقارنة الأداء عبر التقييمات")
                chart_df = evidence_df.set_index("التقييم")[["درجة الطالب", "متوسط الدفعة"]]
                st.bar_chart(chart_df)

            with col_ev:
                st.markdown("#### 📌 مؤشرات الاستناد للتقرير (Evidence)")
                st.dataframe(evidence_df, use_container_width=True, hide_index=True)
                st.caption(
                    f"أكثر محور يحتاج مراجعة مقارنة بالدفعة: **{weakest_test}** | تغير الدرجة من Quiz_1 إلى Midterm_2: **{trend_delta:+.1f}**"
                )

            if st.button("🤖 توليد التقرير التشخيصي وخطة المذاكرة المخصصة"):
                with st.spinner("وكيل الإرشاد الأكاديمي يحلل الدرجات والمقارنات الإحصائية..."):
                    evidence_records = evidence_df.to_dict(orient="records")
                    prompt = f"""
                    أنت مساعد أكاديمي ذكي متخصص في مادة Electromagnetics لطلاب الهندسة.
                    اعتمد في تحليلك بشكل مباشر وصريح على الأرقام والمقارنات التالية فقط دون اختلاق أي بيانات:
                    - اسم الطالب: {s['Name']}
                    - المجموع الكلي: {s['Total']:.1f} / {TOTAL_MAX} (متوسط الدفعة: {class_total_avg:.2f} / {TOTAL_MAX})
                    - أكثر محور تأخرًا مقارنة بالدفعة: {weakest_test}
                    - الفارق بين Midterm_2 و Quiz_1: {trend_delta:+.1f}
                    - تفاصيل التقييمات مقابل متوسط الدفعة: {evidence_records}

                    اكتب التقرير باللغة العربية بأسلوب أكاديمي واضح ومنظم يتضمن:
                    1. ملخص تشخيصي يذكر الأرقام الفعلية ونقاط القوة والضعف.
                    2. خطة مراجعة مخصصة من 3 خطوات عملية مرتبطة بالمحاور الأضعف قبل الامتحان النهائي.
                    """
                    res = model.generate_content(prompt)
                    st.markdown('<div class="evidence-card">', unsafe_allow_html=True)
                    st.markdown("#### 📋 التقرير التشخيصي وخطة المذاكرة")
                    st.write(res.text)
                    st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.warning("لم يتم العثور على كود الطالب هذا. تأكد من إدخال كود صحيح.")

# ================= لوحة المعلم والإدارة =================
with tab_admin:
    st.subheader("🔐 لوحة المعلم والإدارة — نظام الإنذار المبكر")

    if "admin_unlocked" not in st.session_state:
        st.session_state.admin_unlocked = False

    if not st.session_state.admin_unlocked:
        passcode_input = st.text_input("أدخل رمز الدخول الخاص بالمعلم أو الإدارة:", type="password")
        if st.button("دخول إلى اللوحة"):
            if passcode_input == ADMIN_PASSCODE:
                st.session_state.admin_unlocked = True
                st.rerun()
            else:
                st.error("رمز الدخول غير صحيح.")
    else:
        top_bar_l, top_bar_r = st.columns([5, 1])
        with top_bar_r:
            if st.button("قفل اللوحة"):
                st.session_state.admin_unlocked = False
                st.rerun()

        def flag_reason(row):
            reasons = []
            if row["Total"] < 0.6 * TOTAL_MAX:
                reasons.append(f"المجموع أقل من 60% ({row['Total']:.1f}/{TOTAL_MAX})")
            if row["Midterm_2"] < row["Quiz_1"]:
                reasons.append(f"تراجع Midterm_2 ({row['Midterm_2']:.1f}) عن Quiz_1 ({row['Quiz_1']:.1f})")
            if row["Midterm_2"] < row["Midterm_1"]:
                reasons.append(f"تراجع Midterm_2 ({row['Midterm_2']:.1f}) عن Midterm_1 ({row['Midterm_1']:.1f})")
            return " | ".join(reasons)

        df_admin = df.copy()
        df_admin["سبب الإنذار المبكر"] = df_admin.apply(flag_reason, axis=1)
        at_risk = df_admin[df_admin["سبب الإنذار المبكر"] != ""]

        m1, m2, m3 = st.columns(3)
        m1.metric("إجمالي الطلاب", len(df_admin))
        m2.metric("حالات الإنذار المبكر 🚨", len(at_risk))
        m3.metric("متوسط الدرجة الكلية", f"{df_admin['Total'].mean():.1f} / {TOTAL_MAX}")

        st.markdown("#### جدول الطلاب المعرضين للتراجع وأسباب التنبيه")
        display_cols = ["Student_ID", "Name"] + ASSESSMENTS + ["Total", "سبب الإنذار المبكر"]
        st.dataframe(at_risk[display_cols], use_container_width=True, hide_index=True)

        if st.button("🧠 توليد ملخص تحليلي وتوصيات للإدارة"):
            with st.spinner("وكيل التحليل الأكاديمي يجهز التقرير بناءً على حالات الإنذار..."):
                records = at_risk[display_cols].to_dict(orient="records")
                admin_prompt = f"""
                أنت محلل بيانات تعليمية (AI Analytics Agent) تقدم تقريرًا مختصرًا لأستاذ مادة Electromagnetics والإدارة الأكاديمية.
                الربط المرجعي للتقييمات: {TOPIC_MAPPING} (كل تقييم من {MAX_PER_TEST}).
                بيانات الطلاب المعرضين للتراجع وأسباب الإنذار المسجلة:
                {records}

                المطلوب باللغة العربية وباستناد مباشر للأرقام والبيانات أعلاه:
                1. أبرز التقييمات أو المحاور التي يظهر فيها تراجع متكرر مع ذكر أسماء الطلاب أو أسباب الإنذار.
                2. توصيات عملية سريعة لدعمهم قبل الامتحان النهائي.
                """
                admin_res = model.generate_content(admin_prompt)
                st.markdown('<div class="evidence-card">', unsafe_allow_html=True)
                st.markdown("#### 📊 ملخص وتوصيات للطالب")
                st.write(admin_res.text)
                st.markdown("</div>", unsafe_allow_html=True)
