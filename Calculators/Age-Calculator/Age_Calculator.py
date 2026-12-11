import calendar
from datetime import date


def calculate_age(birthday):
    today = date.today()

    # Check if the birthdate is in the future
    if today < birthday:
        return "Invalid birthdate. Please enter a valid date."

    # Count whole months since birth, then split into years and months.
    months = (today.year - birthday.year) * 12 + (today.month - birthday.month)
    if today.day < birthday.day:
        months -= 1  # this month's birthday-day has not arrived yet
    year_diff, remaining_months = divmod(months, 12)

    # Days since the most recent "month-birthday" (same day-of-month as the birth date).
    anchor_year = birthday.year + (birthday.month - 1 + months) // 12
    anchor_month = (birthday.month - 1 + months) % 12 + 1
    anchor_day = min(birthday.day, calendar.monthrange(
        anchor_year, anchor_month)[1])
    remaining_days = (today - date(anchor_year, anchor_month, anchor_day)).days

    # Return the age as a formatted string
    age_string = f"Age: {year_diff} years, {remaining_months} months, and {remaining_days} days"
    return age_string


if __name__ == "__main__":
    print(" Age Calculator By Python")

    try:
        birthYear = int(input("Enter the birth year: "))
        birthMonth = int(input("Enter the birth month: "))
        birthDay = int(input("Enter the birth day: "))
        dateOfBirth = date(birthYear, birthMonth, birthDay)
        age = calculate_age(dateOfBirth)
        print(age)
    except ValueError:
        print("Invalid input. Please enter valid integers for the year, month, and day.")
