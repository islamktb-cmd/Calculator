# ! واجهة ويب بـ Streamlit لمشروع الآلة الحاسبة (Modular Calculator) مبنية على كلاس Calculator في calculator_processing.py
from __future__ import annotations  # تفعيل استخدام أنواع البيانات الحديثة (Type Hints) في تعريف الدوال

import math  # استيراد مكتبة math لاستخدام isfinite ورفض القيم غير المنتهية مثل nan و inf
import streamlit as st  # استيراد مكتبة Streamlit لبناء واجهة الويب التفاعلية

from calculator_processing import Calculator  # استيراد كلاس الحسابات الأساسي من ملف المحرك calculator_processing.py

st.set_page_config(  # ضبط الإعدادات الأساسية لصفحة المتصفح
    page_title="Modular Calculator",  # عنوان الصفحة اللي بيظهر في تاب المتصفح
    page_icon="🧮",  # الأيقونة (Favicon) اللي بتظهر جنب اسم التاب
    layout="centered",  # توسيط محتوى التطبيق في منتصف الشاشة بشكل مناسب لآلة حاسبة
)  # إغلاق دالة إعدادات الصفحة

st.title("🧮 Modular Calculator")  # عرض العنوان الرئيسي الكبير في أعلى الصفحة
st.caption("Powered by your stateful OOP engine (`calculator_processing.py`)")  # عرض وصف مختصر يوضح اعتماد الواجهة على الكود المعياري بتاعك

if "calc" not in st.session_state:  # فحص هل كائن الآلة الحاسبة غير موجود في ذاكرة الجلسة الحالية حتى لا يُصفّر السجل مع كل ضغطة
    st.session_state.calc = Calculator()  # إنشاء كائن Calculator جديد وحفظه داخل ذاكرة الجلسة

calc: Calculator = st.session_state.calc  # أخذ مرجع مباشر لكائن الآلة الحاسبة من ذاكرة الجلسة لسهولة الاستخدام

OPERATIONS: dict[str, tuple[str, int | None]] = {  # قاموس يربط اسم العملية الظاهر للمستخدم باسم الدالة داخل الكلاس وعدد المدخلات
    "Add (+)": ("add", None),  # عملية الجمع (None يعني تقبل أي عدد من الأرقام)
    "Subtract (-)": ("subtract", None),  # عملية الطرح (تقبل عدة أرقام)
    "Multiply (*)": ("multiply", None),  # عملية الضرب (تقبل عدة أرقام)
    "Divide (/)": ("divide", None),  # عملية القسمة (تقبل عدة أرقام)
    "Power (^)": ("power", 2),  # عملية الأس (تقبل رقمين فقط: الأساس والأس)
    "Square Root (√)": ("square_root", 1),  # عملية الجذر التربيعي (تقبل رقم واحد فقط)
}  # إغلاق قاموس العمليات

op_label = st.selectbox("Choose an operation", options=list(OPERATIONS.keys()))  # قائمة منسدلة لاختيار العملية الحسابية
method_name, expected_count = OPERATIONS[op_label]  # استخراج اسم الدالة المطلوبة وعدد الأرقام المتوقع من القاموس

if expected_count == 1:  # لو العملية بتحتاج رقم واحد فقط (زي الجذر التربيعي)
    hint = "Enter 1 number (e.g., 25)"  # تجهيز نص إرشادي مناسب لرقم واحد
elif expected_count == 2:  # لو العملية بتحتاج رقمين فقط (زي الأس)
    hint = "Enter 2 numbers separated by spaces (e.g., 2 8)"  # تجهيز نص إرشادي مناسب لرقمين
else:  # لو العملية بتقبل أي عدد من الأرقام (جمع، طرح، ضرب، قسمة)
    hint = "Enter numbers separated by spaces (e.g., 10 20 5)"  # تجهيز نص إرشادي لعدة أرقام

raw_numbers = st.text_input(hint, value="10 20")  # خانة إدخال نصية لاستقبال الأرقام مفصولة بمسافات

col1, col2 = st.columns(2)  # تقسيم عرض الشاشة لعمودين جنب بعض عشان نحط الزرارين بشكل مرتب
with col1:  # العمود الأول (الشمال)
    calculate_clicked = st.button("Calculate", type="primary", use_container_width=True)  # زر تنفيذ العملية الحسابية
with col2:  # العمود الثاني (اليمين)
    clear_clicked = st.button("Clear History", use_container_width=True)  # زر مسح سجل العمليات

if clear_clicked:  # لو المستخدم ضغط على زر مسح السجل
    calc.clear_history()  # استدعاء دالة مسح السجل داخل كلاس Calculator
    st.info("History cleared.")  # عرض رسالة معلومات زرقاء تؤكد مسح السجل

if calculate_clicked:  # لو المستخدم ضغط على زر Calculate
    parts = raw_numbers.strip().split()  # إزالة المسافات الزائدة وتقطيع النص إلى قائمة أرقام نصية
    if not parts:  # التحقق إن المستخدم ما سابش الخانة فاضية
        st.error("Please enter at least one number.")  # عرض رسالة خطأ واضحة
    elif expected_count is not None and len(parts) != expected_count:  # التحقق من عدد الأرقام لو العملية بتشترط عدد محدد (1 أو 2)
        st.error(f"'{op_label}' requires exactly {expected_count} number(s).")  # عرض رسالة خطأ توضح العدد المطلوب
    else:  # لو العدد سليم ومبدئياً جاهز للتحويل
        try:  # محاولة تحويل كل النصوص إلى أرقام float والتحقق منها
            numbers = [float(p) for p in parts]  # تحويل كل عنصر في القائمة إلى رقم عشري باستخدام list comprehension
            if not all(math.isfinite(n) for n in numbers):  # رفض قيم nan أو inf أو -inf
                raise ValueError("Numbers must be finite (nan and inf are not allowed).")  # رفع خطأ قيمة واضح
            method = getattr(calc, method_name)  # جلب الدالة المطلوبة ديناميكياً من كائن calc باستخدام اسمها
            result = method(*numbers)  # استدعاء الدالة وتمرير الأرقام المفكوكة إليها وحفظ النتيجة
            st.success(f"Result: **{result:g}**")  # عرض النتيجة في شريط أخضر مع تنسيق رقمي نظيف
        except (ValueError, ZeroDivisionError, OverflowError, TypeError) as exc:  # اصطياد أي خطأ حسابي أو إدخال غير رقمي
            st.error(f"Error: {exc}")  # عرض رسالة الخطأ للمستخدم بدون ما التطبيق يقع

st.divider()  # رسم خط فاصل أفقي قبل قسم سجل العمليات
st.subheader("📜 Calculation History")  # عنوان فرعي لقسم سجل العمليات

history = calc.get_history()  # جلب سجل العمليات المحفوظ داخل كائن الآلة الحاسبة
if not history:  # لو السجل لسه فاضي
    st.caption("No calculations yet.")  # عرض نص صغير يوضح إن مفيش عمليات اتنفذت لسه
else:  # لو في عمليات محفوظة في السجل
    for idx, entry in enumerate(reversed(history), start=1):  # عرض العمليات من الأحدث للأقدم مع ترقيم يبدأ من 1
        st.text(f"{idx}. {entry}")  # طباعة كل عملية في سطر نصي مستقل