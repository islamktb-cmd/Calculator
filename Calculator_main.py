# ! واجهة المستخدم (CLI) للآلة الحاسبة (احفظ الملف باسم calculator_main.py) — تعتمد على ملف calculator_processing.py
from __future__ import annotations  # السماح باستخدام الأنواع الحديثة (Type Hints) في بايثون قبل تعريفها بالكامل

import math  # استدعاء مكتبة الرياضيات لفحص الأرقام المحدودة (isfinite)
from typing import Callable  # استدعاء النوع Callable لتوصيف الدوال الممررة كمتغيرات

from calculator_processing import Calculator  # استيراد كلاس Calculator من ملف المحرك calculatorprocessing.py

OperationHandler = Callable[..., float | list[float]]  # تعريف نوع مختصر لأي دالة حسابية ترجع رقم مفرد أو قائمة أرقام
EXIT_COMMANDS = {"b", "back", "q"}  # مجموعة بالأوامر المسموح بها للرجوع للقائمة الرئيسية


def format_number(value: float) -> str:  # تعريف دالة لتنسيق الأرقام العشرية بشكل نظيف بدون أصفار أو ضوضاء عشرية زائدة
    """Format a float cleanly to hide binary noise such as 0.30000000000000004."""  # وصف نصي للدالة
    normalized = 0.0 if value == 0.0 else value  # تحويل الصفر السالب (-0.0) إلى صفر عادي (0.0)
    return f"{normalized:.12g}"  # تنسيق الرقم لـ 12 خانة معنوية وإخفاء الأصفار الزائدة


def format_result(result: float | list[float] | tuple[float, ...]) -> str:  # دالة لتنسيق النتيجة سواء كانت رقم واحد أو قائمة/Tuple
    """Format either a single numeric result or a sequence of results."""  # وصف نصي للدالة
    if isinstance(result, (list, tuple)):  # التحقق لو النتيجة عبارة عن قائمة أو Tuple (مثل الجذور)
        return "[" + ", ".join(format_number(x) for x in result) + "]"  # تنسيق كل عنصر جوه القائمة ودمجهم في نص بين أقواس مربعة
    return format_number(result)  # لو النتيجة رقم مفرد، تنسيقه مباشرة وإرجاعه


def get_numbers(hint: str) -> list[float] | None:  # دالة لاستقبال رقم واحد أو أكثر من المستخدم، أو إرجاع None للرجوع
    """Read one or more finite numbers from input, or return None to go back."""  # وصف نصي للدالة
    while True:  # حلقة تكرار تستمر لحد ما المستخدم يدخل أرقام سليمة أو يطلب الرجوع
        raw_input = input(  # استقبال الإدخال كنص من المستخدم
            f"Enter numbers separated by spaces ({hint}) or 'b' to go back: "  # رسالة التوضيح مع مثال لكل عملية
        ).strip()  # إزالة المسافات الفارغة من أول وآخر النص

        if not raw_input:  # التحقق لو المستخدم ضغط Enter من غير ما يكتب حاجة
            print("Input cannot be empty. Please enter at least one number or 'b'.")  # طباعة رسالة تنبيه إن الإدخال مينفعش يكون فاضي
            continue  # إعادة تشغيل الحلقة وطلب الإدخال من جديد

        if raw_input.lower() in EXIT_COMMANDS:  # فحص لو المستخدم كتب أمر رجوع (b أو back أو q) بغض النظر عن حالة الحروف
            return None  # إرجاع None كإشارة للرجوع للقائمة الرئيسية

        parts = raw_input.split()  # تقسيم النص المدخل لقائمة نصوص بناءً على المسافات
        numbers: list[float] = []  # إنشاء قائمة فاضية لتخزين الأرقام بعد تحويلها لـ float
        valid = True  # متغير منطقي لتحديد هل كل الأرقام المدخلة سليمة ولا لأ

        for token in parts:  # المرور على كل جزء أدخله المستخدم لفحصه
            try:  # محاولة تحويل النص لرقم عشري float
                value = float(token)  # تنفيذ التحويل
            except ValueError:  # التقاط خطأ لو المستخدم كتب حروف بدل أرقام
                print(f"Invalid input '{token}'. Enter finite numbers only.")  # طباعة تنبيه بالقيمة الغلط
                valid = False  # تحديد إن الإدخال غير سليم
                break  # إيقاف الفحص فوراً وإعادة الطلب من المستخدم

            if not math.isfinite(value):  # التأكد إن الرقم مش NaN أو Infinity أو أكبر من سعة float
                print(  # طباعة رسالة رفض للقيم غير المحدودة
                    f"Invalid value '{token}'. Values like nan, inf, or huge overflows "  # الجزء الأول من الرسالة
                    "are not allowed."  # الجزء الثاني من الرسالة
                )
                valid = False  # تحديد إن الإدخال غير سليم
                break  # إيقاف الفحص وإعادة الطلب

            numbers.append(0.0 if value == 0.0 else value)  # تنظيف الصفر السالب وإضافة الرقم السليم للقائمة

        if valid:  # لو كل الأرقام عدّت من الفحص بنجاح
            return numbers  # إرجاع قائمة الأرقام الجاهزة للحساب


def display_menu(operations: dict[str, tuple[str, OperationHandler, str]]) -> None:  # دالة لعرض القائمة الرئيسية للآلة الحاسبة
    """Display the main menu options."""  # وصف نصي للدالة
    print("\nChoose an operation:")  # طباعة عنوان القائمة
    for key, (label, _, _) in operations.items():  # المرور على العمليات المتاحة في القاموس (الرقم، الاسم)
        print(f"{key}. {label}")  # طباعة رقم واسم كل عملية
    print("8. View History")  # طباعة خيار عرض السجل
    print("9. Clear History")  # طباعة خيار مسح السجل
    print("0. Exit")  # طباعة خيار الخروج من البرنامج


def display_history(calc: Calculator) -> None:  # دالة لعرض سجل العمليات الناجحة وآخر نتيجة
    """Display recorded successful operations and the last result."""  # وصف نصي للدالة
    records = calc.history  # جلب نسخة من سجل العمليات من كائن الآلة الحاسبة
    if not records:  # التحقق لو السجل فاضي مفيهوش عمليات
        print("History is empty.")  # طباعة رسالة إن السجل فاضي
        return  # الخروج من الدالة

    print("\n=== Calculation History ===")  # طباعة عنوان قسم السجل
    for idx, rec in enumerate(records, start=1):  # المرور على كل سجل مع ترقيم يبدأ من 1
        args_str = ", ".join(format_number(x) for x in rec.inputs)  # تنسيق الأرقام المدخلة ودمجها كنص مفصول بفواصل
        res_str = format_result(rec.result)  # تنسيق نتيجة العملية
        print(f"{idx}. {rec.operation}({args_str}) = {res_str}")  # طباعة السطر بشكل منسق: الرقم. العملية(المدخلات) = النتيجة

    if calc.last_result is not None:  # التحقق لو فيه آخر نتيجة مسجلة
        print(f"Last result: {format_result(calc.last_result)}")  # طباعة آخر نتيجة منسقة


def main() -> None:  # الدالة الرئيسية التي تدير حلقة البرنامج التفاعلية
    """Run the interactive CLI loop for the modular calculator."""  # وصف نصي للدالة
    calc = Calculator()  # إنشاء كائن جديد من كلاس Calculator
    operations: dict[str, tuple[str, OperationHandler, str]] = {  # قاموس يربط كل رقم اختيار بـ (اسم العملية، الدالة، نص التوضيح)
        "1": ("Add (+)", calc.add, "e.g., 10 20 5 | 1 number returns itself"),  # خيار الجمع
        "2": ("Subtract (-)", calc.sub, "left-to-right, e.g., 20 5 3 -> 12"),  # خيار الطرح
        "3": ("Multiply (*)", calc.mult, "e.g., 2 3 4 -> 24"),  # خيار الضرب
        "4": ("Divide (/)", calc.div, "left-to-right, e.g., 100 5 2 -> 10"),  # خيار القسمة
        "5": ("Power (**)", calc.power, "right-to-left, e.g., 2 3 2 -> 512"),  # خيار الأسس
        "6": ("Square Root (sqrt)", calc.sqrt, "non-negative numbers, e.g., 9 16 25"),  # خيار الجذر التربيعي
        "7": ("Cube Root (cbrt)", calc.cbrt, "real numbers, e.g., -27 64 1000"),  # خيار الجذر التكعيبي
    }

    print("=== Welcome to the Modular Calculator ===")  # طباعة رسالة الترحيب عند بدء التشغيل

    while True:  # حلقة التكرار الرئيسية للبرنامج
        display_menu(operations)  # عرض القائمة للمستخدم في كل دورة
        choice = input("Enter choice (0-9): ").strip()  # استقبال اختيار المستخدم مع إزالة المسافات الزائدة

        if choice == "0":  # لو المستخدم اختار 0 (خروج)
            print("Goodbye!")  # طباعة رسالة وداع
            break  # كسر الحلقة وإنهاء البرنامج

        if choice == "8":  # لو المستخدم اختار 8 (عرض السجل)
            display_history(calc)  # استدعاء دالة عرض السجل
            continue  # العودة لبداية الحلقة وعرض القائمة تاني

        if choice == "9":  # لو المستخدم اختار 9 (مسح السجل)
            calc.clear_history()  # استدعاء دالة مسح السجل
            print("History cleared.")  # طباعة رسالة تأكيد المسح
            continue  # العودة لبداية الحلقة

        operation_entry = operations.get(choice)  # البحث عن العملية المطلوبة في القاموس
        if operation_entry is None:  # لو المستخدم أدخل رقم أو نص مش موجود في القائمة
            print("Invalid choice. Please select a number from 0 to 9.")  # طباعة تنبيه بالاختيار الغلط
            continue  # العودة لبداية الحلقة

        label, handler, hint = operation_entry  # فك تفاصيل العملية: الاسم، الدالة، ونص التوضيح
        print(f"\n--- {label} ---")  # طباعة عنوان العملية المختارة
        numbers = get_numbers(hint)  # استدعاء دالة قراءة الأرقام من المستخدم
        if numbers is None:  # لو المستخدم اختار الرجوع للقائمة الرئيسية
            print("Returned to main menu.")  # طباعة رسالة تأكيد الرجوع
            continue  # العودة لبداية الحلقة

        try:  # محاولة تنفيذ العملية الحسابية مع تأمين الكود ضد أخطاء الحساب
            result = handler(*numbers)  # تمرير الأرقام للدالة باستخدام *args وحساب النتيجة
            print(f"Result: {format_result(result)}")  # طباعة النتيجة النهائية بشكل منسق
        except (ValueError, TypeError, ZeroDivisionError, OverflowError) as exc:  # التقاط أي خطأ رياضي أو نوع بيانات
            print(f"Error: {exc}")  # طباعة رسالة الخطأ للمستخدم بدون ما البرنامج يقع


if __name__ == "__main__":  # التأكد إن الملف بيتشغل بشكل مباشر كبرنامج رئيسي
    try:  # تأمين البرنامج ضد الإيقاف المفاجئ من الكيبورد
        main()  # تشغيل الدالة الرئيسية
    except (KeyboardInterrupt, EOFError):  # التقاط Ctrl+C أو إنهاء الإدخال (EOF)
        print("\nSession cancelled. Goodbye!")  # طباعة رسالة خروج هادئة