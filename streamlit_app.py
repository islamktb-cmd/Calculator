from __future__ import annotations

import math
import streamlit as st

from calculator_processing import Calculator

st.set_page_config(
    page_title="Modular Calculator",
    page_icon="🧮",
    layout="centered",
)

# حفظ كائن الآلة الحاسبة في الـ Session عشان الـ History متتمسحش مع كل ضغطة زرار
if "calc" not in st.session_state:
    st.session_state.calc = Calculator()

calc: Calculator = st.session_state.calc


def format_number(value: float) -> str:
    normalized = 0.0 if value == 0.0 else value
    return f"{normalized:.12g}"


def format_result(result: float | list[float] | tuple[float, ...]) -> str:
    if isinstance(result, (list, tuple)):
        return "[" + ", ".join(format_number(x) for x in result) + "]"
    return format_number(result)


def parse_numbers(raw_text: str) -> list[float]:
    tokens = raw_text.strip().split()
    if not tokens:
        raise ValueError("Please enter at least one number.")

    numbers: list[float] = []
    for token in tokens:
        try:
            value = float(token)
        except ValueError as exc:
            raise ValueError(f"Invalid input '{token}'. Enter finite numbers only.") from exc

        if not math.isfinite(value):
            raise ValueError(
                f"Invalid value '{token}'. Values like nan, inf, or huge overflows are not allowed."
            )
        numbers.append(0.0 if value == 0.0 else value)
    return numbers


operations = {
    "Add (+)": (calc.add, "e.g., 10 20 5"),
    "Subtract (-)": (calc.sub, "left-to-right, e.g., 20 5 3 → 12"),
    "Multiply (*)": (calc.mult, "e.g., 2 3 4 → 24"),
    "Divide (/)": (calc.div, "left-to-right, e.g., 100 5 2 → 10"),
    "Power (**)": (calc.power, "right-to-left, e.g., 2 3 2 → 512"),
    "Square Root (sqrt)": (calc.sqrt, "non-negative numbers, e.g., 9 16 25"),
    "Cube Root (cbrt)": (calc.cbrt, "real numbers, e.g., -27 64 1000"),
}

st.title("🧮 Modular Calculator")
st.caption("Powered by your `calculator_processing.py` engine")

selected_op = st.selectbox("Choose an operation:", list(operations.keys()))
handler, hint = operations[selected_op]

raw_input = st.text_input(
    f"Enter numbers separated by spaces ({hint}):",
    placeholder=hint,
)

col1, col2 = st.columns([1, 1])
with col1:
    calculate_clicked = st.button("Calculate", type="primary", use_container_width=True)
with col2:
    clear_clicked = st.button("Clear History", use_container_width=True)

if clear_clicked:
    calc.clear_history()
    st.info("History cleared.")

if calculate_clicked:
    try:
        numbers = parse_numbers(raw_input)
        result = handler(*numbers)
        st.success(f"Result: **{format_result(result)}**")
    except (ValueError, TypeError, ZeroDivisionError, OverflowError) as exc:
        st.error(f"Error: {exc}")

st.divider()
st.subheader("📜 Calculation History")

records = calc.history
if not records:
    st.write("History is empty.")
else:
    for idx, rec in enumerate(records, start=1):
        args_str = ", ".join(format_number(x) for x in rec.inputs)
        res_str = format_result(rec.result)
        st.write(f"**{idx}.** `{rec.operation}({args_str})` = **{res_str}**")

    if calc.last_result is not None:
        st.caption(f"Last result: {format_result(calc.last_result)}")