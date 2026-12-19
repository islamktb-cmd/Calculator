# Modular Calculator (CLI)

A modular command-line calculator written in Python that separates **numerical computation** from **CLI interaction**, supports multi-operand calculations, and tracks session history.

## Architecture & Design Decisions

- **Separation of Concerns:**
  - `calculator_processing.py` contains the stateful `Calculator` engine and immutable `CalculationRecord` (`@dataclass(frozen=True)`).
  - `calculator_main.py` handles user input parsing, menu dispatch, result formatting, and error display.
- **Mathematical Correctness:**
  - Right-to-left exponentiation in `power()` (e.g., `2 3 2` evaluates as $2^{(3^2)} = 512$).
  - Real cube roots via `math.cbrt()` (Python 3.11+) for accurate results on negative and positive inputs.
  - Consistent real-number domain rules: complex results are rejected in both `sqrt()` and `power()`.
- **Defensive Validation:**
  - Rejects `bool`, non-numeric types, `nan`, `inf`, and overflow values at both the CLI and engine layers.
  - Normalizes `-0.0` to `0.0` for clean, predictable output.
- **History Tracking:**
  - Records only successful operations and exposes read-only copies via `history` and `last_result` properties.

## Project Structure

```text
modular-calculator/
├── calculator_main.py
├── calculator_processing.py
└── README.md
```

## Requirements

- Python **3.11+** recommended (for native `math.cbrt`; includes a fallback for Python 3.10)
- No external dependencies (uses Python Standard Library only)

## How to Run

1. Clone the repository:
   ```bash
   git clone https://github.com/<your-username>/modular-calculator.git
   cd modular-calculator
   ```
2. Run the CLI:
   ```bash
   python calculator_main.py
   ```

## Supported Operations

| Option | Operation | Example Input | Behavior |
| :---: | :--- | :--- | :--- |
| `1` | Add (`+`) | `10 20 5` | Sum using `math.fsum` |
| `2` | Subtract (`-`) | `20 5 3` | Left-to-right (`12`) |
| `3` | Multiply (`*`) | `2 3 4` | Product using `math.prod` |
| `4` | Divide (`/`) | `100 5 2` | Left-to-right (`10`), guards against zero |
| `5` | Power (`**`) | `2 3 2` | Right-to-left (`512`), guards against `0**-n` & overflow |
| `6` | Square Root (`sqrt`) | `9 16 25` | Real non-negative numbers only |
| `7` | Cube Root (`cbrt`) | `-27 64 1000` | Real numbers (supports negatives) |
| `8` | View History | — | Lists successful session operations |
| `9` | Clear History | — | Resets session history |
| `0` | Exit | — | Ends the session |

*Tip: Inside any operation prompt, type `b` (or `back`) to return to the main menu.*

## Known Limitations

- Computations use IEEE 754 `float` values; very small magnitudes (e.g., `1e-400`) underflow to `0.0`, and display formatting uses `:.12g` to suppress minor binary noise.

## Planned Improvements

- Unify return types between `sqrt()`/`cbrt()` and `CalculationRecord.result` (`tuple` vs `list`).
- Add `ans` shortcut in the CLI to reuse `last_result` directly.
- Add a `pytest` test suite covering edge cases (`nan`, `inf`, `0**-1`, negative roots, overflow).