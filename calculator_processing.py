#! محرك الآلة الحاسبة (احفظ الملف باسم calculator_processing.py) — يدعم العمليات الأساسية والعلمية وتتبع السجل مع حماية كاملة ضد الأخطاء
from __future__ import annotations  # السماح باستخدام الأنواع الحديثة (Type Hints) في بايثون قبل تعريفها بالكامل

import math  # استدعاء مكتبة الرياضيات للعمليات المتقدمة وفحص الأرقام اللانهائية والجذور
from dataclasses import dataclass  # استدعاء أداة dataclass لإنشاء كلاسات تخزين بيانات منظمة ومختصرة
from typing import Any, Callable  # استدعاء أنواع Any و Callable لتوصيف البيانات والدوال الممررة كمعاملات


def _normalize_zero(value: float) -> float:  # تعريف دالة مساعدة لتحويل الصفر السالب (-0.0) إلى صفر عادي (0.0)
    """Convert -0.0 to 0.0 for consistent numeric output."""  # وصف نصي لوظيفة الدالة
    return 0.0 if value == 0.0 else value  # إرجاع 0.0 لو القيمة صفر، وإلا إرجاع القيمة نفسها كما هي


def _ensure_finite(value: float) -> float:  # تعريف دالة للتأكد إن النتيجة رقم محدود مش Infinity أو NaN
    """Raise OverflowError if a calculation exceeds finite float limits."""  # وصف نصي لوظيفة الدالة
    if not math.isfinite(value):  # فحص هل النتيجة غير محدودة (لانهائية أو غير معرفة)
        raise OverflowError("Result exceeds the maximum finite float range.")  # إطلاق خطأ تجاوز الحدود القصوى للأرقام العشرية
    return _normalize_zero(value)  # إرجاع القيمة بعد تنظيف الصفر السالب منها


def _cube_root(value: float) -> float:  # تعريف دالة لحساب الجذر التكعيبي الحقيقي لأي رقم (حتى السالب)
    """Return the real cube root (uses native math.cbrt on Python 3.11+)."""  # وصف نصي لوظيفة الدالة
    if hasattr(math, "cbrt"):  # التحقق هل نسخة بايثون الحالية تدعم دالة math.cbrt المدمجة (3.11 فأحدث)
        return _normalize_zero(math.cbrt(value))  # حساب الجذر التكعيبي بالدالة المدمجة وتنظيف الصفر السالب
    return _normalize_zero(math.copysign(abs(value) ** (1.0 / 3.0), value))  # بديل للنسخ الأقدم: حساب الجذر مع الحفاظ على إشارة الرقم الأصلية


@dataclass(frozen=True)  # تحويل الكلاس لسجل بيانات غير قابل للتعديل بعد إنشائه (Immutable)
class CalculationRecord:  # تعريف كلاس لتخزين لقطة واحدة لعملية حسابية ناجحة
    """Immutable snapshot of a single successful calculator operation."""  # وصف نصي للكلاس

    operation: str  # تخزين اسم العملية الحسابية كنص (مثل add أو sub)
    inputs: tuple[float, ...]  # تخزين الأرقام المدخلة في Tuple ثابتة غير قابلة للتعديل
    result: float | tuple[float, ...]  # تخزين النتيجة النهائية (رقم واحد أو Tuple لو جذور متعددة)


class Calculator:  # تعريف الكلاس الرئيسي للآلة الحاسبة
    """Stateful calculator with basic/scientific ops and history tracking.

    Note: Computations use IEEE 754 float values. In automated tests, compare
    floating-point results with math.isclose().
    """  # وصف نصي للكلاس وملاحظة حول دقة الأرقام العشرية (Float)

    def __init__(self) -> None:  # دالة البناء (Constructor) التي تعمل عند إنشاء كائن جديد من الآلة الحاسبة
        self._history: list[CalculationRecord] = []  # إنشاء قائمة خاصة فاضية لحفظ سجل العمليات الناجحة
        self._last_result: float | list[float] | None = None  # متغير خاص لحفظ آخر نتيجة حسابية (يبدأ بـ None)

    @property  # تحويل الدالة لخاصية (Property) تُقرأ كمتغير بدون أقواس
    def history(self) -> list[CalculationRecord]:  # خاصية لإرجاع نسخة من سجل العمليات
        """Return a copy of all successful calculation records."""  # وصف نصي للخاصية
        return list(self._history)  # إرجاع نسخة جديدة من القائمة لحماية القائمة الأصلية من التعديل الخارجي

    @property  # تحويل الدالة لخاصية للقراءة فقط
    def last_result(self) -> float | list[float] | None:  # خاصية لإرجاع آخر نتيجة حسابية ناجحة
        """Return the last successful result, or None before any calculation."""  # وصف نصي للخاصية
        if isinstance(self._last_result, list):  # لو كانت آخر نتيجة عبارة عن قائمة (مثل الجذور)
            return self._last_result.copy()  # إرجاع نسخة من القائمة لمنع تعديل القيمة المحفوظة داخلياً
        return self._last_result  # إرجاع النتيجة كما هي لو كانت رقم مفرد أو None

    def clear_history(self) -> None:  # دالة لمسح سجل العمليات بالكامل
        """Clear all recorded operations and reset last_result."""  # وصف نصي للدالة
        self._history.clear()  # إفراغ قائمة السجل تماماً
        self._last_result = None  # إعادة تعيين آخر نتيجة إلى None

    @staticmethod  # دالة ثابتة لا تحتاج للوصول لبيانات الكائن (self)
    def _validate_numbers(args: tuple[Any, ...]) -> list[float]:  # دالة لفحص وتنظيف المدخلات والتأكد إنها أرقام حقيقية ومحدودة
        """Ensure args is non-empty and holds only finite int/float (no bool)."""  # وصف نصي للدالة
        if not args:  # التحقق لو المستخدم مبعتش أي أرقام أصلاً
            raise ValueError("Please provide at least one number.")  # إطلاق خطأ يطلب إدخال رقم واحد على الأقل

        validated: list[float] = []  # إنشاء قائمة فاضية لتخزين الأرقام بعد التحقق منها وتحويلها لـ float
        for item in args:  # المرور على كل مدخل أرسله المستخدم
            if isinstance(item, bool) or not isinstance(item, (int, float)):  # رفض القيم المنطقية (True/False) وأي نوع غير int أو float
                raise TypeError(  # إطلاق خطأ نوع بيانات غير صحيح
                    f"Expected a real number (int or float), got {type(item).__name__}."  # رسالة توضح النوع الغلط اللي تم تمريره
                )
            try:  # محاولة تحويل الرقم لصيغة عشرية float
                value = float(item)  # تنفيذ التحويل لـ float
            except OverflowError as exc:  # التقاط خطأ لو كان الرقم الصحيح ضخم جداً على سعة الـ float
                raise OverflowError(  # إعادة إطلاق خطأ أوضح للمستخدم
                    "Input number is too large to represent as a float."  # نص رسالة الخطأ
                ) from exc  # ربط الخطأ الجديد بالخطأ الأصلي للتتبع

            if not math.isfinite(value):  # التأكد إن الرقم المدخل مش NaN أو Infinity
                raise ValueError(  # إطلاق خطأ قيمة غير صالحة
                    "Input must be a finite number (nan/inf not allowed), "  # الجزء الأول من رسالة الخطأ
                    f"got {item!r}."  # الجزء الثاني ويعرض القيمة المرفوضة
                )
            validated.append(_normalize_zero(value))  # تنظيف الصفر السالب وإضافة الرقم السليم للقائمة

        return validated  # إرجاع قائمة الأرقام الصالحة والجاهزة للحساب

    def _record(  # دالة داخلية لحفظ العملية الناجحة في السجل وتحديث آخر نتيجة
        self,  # مرجع للكائن الحالي
        operation: str,  # اسم العملية الحسابية
        inputs: list[float],  # قائمة الأرقام اللي اتعملت عليها العملية
        result: float | list[float],  # نتيجة العملية (رقم أو قائمة أرقام)
    ) -> None:  # الدالة لا ترجع قيمة
        """Save a successful calculation to history and update last_result."""  # وصف نصي للدالة
        stored_result: float | tuple[float, ...] = (  # تجهيز النتيجة للتخزين بشكل ثابت
            tuple(result) if isinstance(result, list) else result  # تحويل القائمة لـ Tuple لو كانت قائمة لمنع تعديلها لاحقاً
        )
        self._history.append(  # إضافة سجل العملية الجديدة لنهاية قائمة السجل
            CalculationRecord(  # إنشاء كائن CalculationRecord
                operation=operation,  # تمرير اسم العملية
                inputs=tuple(inputs),  # تحويل المدخلات لـ Tuple وتمريرها
                result=stored_result,  # تمرير النتيجة الثابتة
            )
        )
        self._last_result = result.copy() if isinstance(result, list) else result  # حفظ آخر نتيجة (نسخة مستقلة لو قائمة)

    def _run_scalar(  # دالة داخلية موحدة لتنفيذ أي عملية ترجع رقم مفرد (Scalar)
        self,  # مرجع للكائن الحالي
        operation: str,  # اسم العملية
        args: tuple[Any, ...],  # المدخلات القادمة من المستخدم
        compute: Callable[[list[float]], float],  # دالة الحساب نفسها التي سيتم تطبيقها على الأرقام
    ) -> float:  # إرجاع نتيجة عشرية واحدة
        """Validate inputs, compute a finite scalar result, and record history."""  # وصف نصي للدالة
        numbers = self._validate_numbers(args)  # التحقق من صحة جميع المدخلات أولاً
        result = _ensure_finite(compute(numbers))  # تنفيذ الحساب والتأكد إن النتيجة محدودة ونظيفة
        self._record(operation, numbers, result)  # تسجيل العملية في السجل وتحديث آخر نتيجة
        return result  # إرجاع النتيجة النهائية للمستخدم

    def add(self, *args: int | float) -> float:  # دالة جمع رقم واحد أو عدة أرقام معاً
        """Return the sum of one or more real numbers."""  # وصف نصي للدالة
        return self._run_scalar("add", args, math.fsum)  # تنفيذ الجمع بدالة math.fsum لدقة أعلى في الأرقام العشرية

    def sub(self, *args: int | float) -> float:  # دالة طرح الأرقام بالتتابع من اليسار لليمين
        """Subtract numbers sequentially from left to right."""  # وصف نصي للدالة

        def _compute(numbers: list[float]) -> float:  # دالة داخلية لتنفيذ منطق الطرح
            result = numbers[0]  # البدء بأول رقم في القائمة كقيمة مبدئية
            for num in numbers[1:]:  # المرور على باقي الأرقام بداية من الرقم التاني
                result -= num  # طرح كل رقم من الناتج التراكمي
            return result  # إرجاع ناتج الطرح النهائي

        return self._run_scalar("sub", args, _compute)  # تشغيل العملية عبر _run_scalar وحفظها في السجل

    def mult(self, *args: int | float) -> float:  # دالة ضرب رقم واحد أو عدة أرقام معاً
        """Return the product of one or more real numbers."""  # وصف نصي للدالة
        return self._run_scalar("mult", args, math.prod)  # تنفيذ الضرب باستخدام دالة math.prod المدمجة

    def div(self, *args: int | float) -> float:  # دالة قسمة الأرقام بالتتابع من اليسار لليمين مع منع القسمة على صفر
        """Divide numbers sequentially from left to right (guards against zero)."""  # وصف نصي للدالة

        def _compute(numbers: list[float]) -> float:  # دالة داخلية لتنفيذ منطق القسمة
            result = numbers[0]  # البدء بأول رقم كمقسوم عليه أساسي
            for num in numbers[1:]:  # المرور على باقي الأرقام
                if num == 0.0:  # التحقق هل القاسم الحالي يساوي صفر
                    raise ZeroDivisionError("Cannot divide by zero.")  # إطلاق خطأ منع القسمة على صفر
                result /= num  # قسمة الناتج التراكمي على الرقم الحالي
            return result  # إرجاع ناتج القسمة النهائي

        return self._run_scalar("div", args, _compute)  # تشغيل العملية عبر _run_scalar وحفظها في السجل

    def power(self, *args: int | float) -> float:  # دالة الأسس من اليمين لليسار (زي 2 ** (3 ** 2))
        """Exponentiate right-to-left (e.g., 2, 3, 2 -> 2 ** (3 ** 2) = 512).

        Disallows complex results to match sqrt() domain rules.
        """  # وصف نصي للدالة مع مثال وقاعدة منع الأعداد التخيلية

        def _compute(numbers: list[float]) -> float:  # دالة داخلية لتنفيذ منطق الأسس
            result = numbers[-1]  # البدء من آخر رقم في اليمين (أعلى أس)
            for base in reversed(numbers[:-1]):  # المرور على باقي الأساسات بالعكس من اليمين لليسار
                if base == 0.0 and result < 0.0:  # منع رفع الصفر لأس سالب (لأنها قسمة على صفر)
                    raise ZeroDivisionError("Cannot raise 0 to a negative exponent.")  # إطلاق خطأ قسمة على صفر
                if base < 0.0 and not result.is_integer():  # منع رفع رقم سالب لأس كسري (لتجنب الأعداد التخيلية)
                    raise ValueError(  # إطلاق خطأ قيمة غير مدعومة
                        "Cannot raise a negative base to a non-integer exponent "  # الجزء الأول من الرسالة
                        "(complex results are not supported)."  # الجزء الثاني من الرسالة
                    )
                try:  # محاولة تنفيذ عملية الرفع للأس
                    powered = base ** result  # حساب الأساس مرفوع للأس الحالي
                except OverflowError as exc:  # التقاط خطأ لو النتيجة ضخمة جداً
                    raise OverflowError(  # إعادة إطلاق خطأ واضح للمستخدم
                        "Exponentiation result exceeds the maximum float range."  # نص الرسالة
                    ) from exc  # ربط الخطأ الأصلي

                if isinstance(powered, complex):  # تأمين إضافي لو النتيجة طلعت عدد تخيلي (Complex)
                    raise ValueError("Complex results are not supported.")  # إطلاق خطأ برفض الأعداد التخيلية
                result = _ensure_finite(powered)  # التأكد إن النتيجة محدودة وتحديث المتغير للخطوة اللي بعدها
            return result  # إرجاع النتيجة النهائية للأسس

        return self._run_scalar("power", args, _compute)  # تشغيل العملية عبر _run_scalar وحفظها في السجل

    def sqrt(self, *args: int | float) -> list[float]:  # دالة لحساب الجذر التربيعي لقائمة من الأرقام غير السالبة
        """Return a list of square roots for one or more non-negative numbers."""  # وصف نصي للدالة
        numbers = self._validate_numbers(args)  # التحقق من صحة المدخلات
        results: list[float] = []  # إنشاء قائمة فاضية لتخزين نواتج الجذور
        for num in numbers:  # المرور على كل رقم مدخل
            if num < 0.0:  # فحص هل الرقم سالب
                raise ValueError(  # إطلاق خطأ منع الجذر التربيعي للأرقام السالبة
                    f"Cannot calculate square root of a negative number ({num})."  # نص الرسالة مع ذكر الرقم
                )
            results.append(_ensure_finite(math.sqrt(num)))  # حساب الجذر التربيعي والتأكد إنه محدود وإضافته للقائمة
        self._record("sqrt", numbers, results)  # حفظ العملية والنتائج في السجل
        return results  # إرجاع قائمة الجذور التربيعية

    def cbrt(self, *args: int | float) -> list[float]:  # دالة لحساب الجذر التكعيبي الحقيقي لقائمة من الأرقام
        """Return a list of real cube roots for one or more real numbers."""  # وصف نصي للدالة
        numbers = self._validate_numbers(args)  # التحقق من صحة المدخلات
        results = [_ensure_finite(_cube_root(num)) for num in numbers]  # حساب الجذر التكعيبي لكل رقم وتأمين محدوديته بـ List Comprehension
        self._record("cbrt", numbers, results)  # حفظ العملية والنتائج في السجل
        return results  # إرجاع قائمة الجذور التكعيبية