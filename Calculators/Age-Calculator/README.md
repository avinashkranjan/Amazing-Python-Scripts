# Age Calculator

Calculates your exact age in years, months and days from your date of birth.

## Requirements

- Python 3.8+
- No third-party packages (uses only `datetime` and `calendar`)

## How to run

```bash
aps run Calculators/Age-Calculator
```

or directly:

```bash
cd Calculators/Age-Calculator
python Age_Calculator.py
```

## Usage

The script asks for your birth year, month and day, then prints your age as of today:

```text
 Age Calculator By Python
Enter the birth year: 2000
Enter the birth month: 3
Enter the birth day: 20
Age: 26 years, 8 months, and 22 days
```

- A birth date in the future is rejected.
- Non-numeric input prints an error message.
- Birthdays on the 29th–31st are handled in short months (the 31st counts as the month's last day).

## How it works

1. Count the whole months between the birth date and today, subtracting one if this month's
   birthday-day has not arrived yet.
2. Split that count into years and remaining months.
3. Count the days since the most recent "month-birthday".

## Related

- [Age Calculator GUI](../Age-Calculator-GUI/): the same idea in a Tkinter window.
