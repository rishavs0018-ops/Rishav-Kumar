"""
College Attendance Analyzer
Rungta International Skills University - B.Tech CSE
PS No. 93

Run:
    python attendance_analyzer.py
    python attendance_analyzer.py path/to/attendance.csv

CSV columns:
    Name, Subject, Classes_Held, Classes_Attended
"""

import argparse
from pathlib import Path
import sys

import pandas as pd
import matplotlib.pyplot as plt


REQUIRED_COLUMNS = ["Name", "Subject", "Classes_Held", "Classes_Attended"]
MINIMUM_ATTENDANCE = 75.0


def load_attendance(csv_path):
    """Load a CSV file and return (valid_dataframe, invalid_messages)."""
    path = Path(csv_path)

    if not path.is_file():
        raise FileNotFoundError(f"CSV file not found: {path}")

    # Read as text first so invalid values can be reported row by row.
    raw = pd.read_csv(path, dtype=str, keep_default_na=False, skipinitialspace=True)

    missing = [column for column in REQUIRED_COLUMNS if column not in raw.columns]
    if missing:
        raise ValueError(
            "CSV is missing required column(s): "
            + ", ".join(missing)
            + ". Required columns are: "
            + ", ".join(REQUIRED_COLUMNS)
        )

    valid_rows = []
    invalid_messages = []

    for csv_row_number, row in raw.iterrows():
        # Header is line 1, so the first data record is line 2.
        line_number = csv_row_number + 2
        name = str(row["Name"]).strip()
        subject = str(row["Subject"]).strip()
        held_text = str(row["Classes_Held"]).strip()
        attended_text = str(row["Classes_Attended"]).strip()

        problems = []
        if not name:
            problems.append("Name is empty")
        if not subject:
            problems.append("Subject is empty")

        try:
            held_value = float(held_text)
            if not held_value.is_integer():
                raise ValueError
            held = int(held_value)
        except (TypeError, ValueError):
            held = None
            problems.append(f"Classes_Held value '{held_text}' is not a whole number")

        try:
            attended_value = float(attended_text)
            if not attended_value.is_integer():
                raise ValueError
            attended = int(attended_value)
        except (TypeError, ValueError):
            attended = None
            problems.append(
                f"Classes_Attended value '{attended_text}' is not a whole number"
            )

        if held is not None and held <= 0:
            problems.append("Classes_Held must be greater than 0")
        if attended is not None and attended < 0:
            problems.append("Classes_Attended cannot be negative")
        if held is not None and attended is not None and attended > held:
            problems.append(
                f"attended ({attended}) cannot exceed held ({held})"
            )

        if problems:
            invalid_messages.append(
                f"Row {line_number} invalid: " + "; ".join(problems) + ". Row skipped."
            )
            continue

        valid_rows.append(
            {
                "Name": name,
                "Subject": subject,
                "Classes_Held": held,
                "Classes_Attended": attended,
            }
        )

    if not valid_rows:
        raise ValueError("No valid attendance records were found in the CSV file.")

    data = pd.DataFrame(valid_rows)
    data["Attendance_Percentage"] = (
        data["Classes_Attended"] / data["Classes_Held"] * 100
    )
    data["Attendance_Percentage"] = data["Attendance_Percentage"].round(2)
    data["Status"] = data["Attendance_Percentage"].apply(
        lambda value: "Eligible" if value >= MINIMUM_ATTENDANCE else "Below 75%"
    )
    return data, invalid_messages


def show_invalid_rows(messages):
    """Print validation warnings, if any."""
    if messages:
        print("\nInvalid records:")
        for message in messages:
            print(" - " + message)
    else:
        print("\nData validation: all rows are valid.")


def show_all_percentages(data):
    """Menu option 1: show attendance percentage for every record."""
    print("\nATTENDANCE PERCENTAGES")
    for _, row in data.iterrows():
        print(
            f"{row['Name']} ({row['Subject']}): "
            f"{row['Attendance_Percentage']:.2f}%"
        )


def show_shortage_list(data):
    """Menu option 2: show students below the 75% requirement."""
    shortage = data[data["Attendance_Percentage"] < MINIMUM_ATTENDANCE]

    print(f"\nSTUDENTS BELOW {MINIMUM_ATTENDANCE:.0f}% ATTENDANCE")
    if shortage.empty:
        print("No student below 75%.")
    else:
        for _, row in shortage.iterrows():
            print(
                f"{row['Name']} ({row['Subject']}): "
                f"{row['Attendance_Percentage']:.2f}%"
            )

    eligible = data[data["Attendance_Percentage"] >= MINIMUM_ATTENDANCE]
    if not eligible.empty:
        print("\nEligible students:")
        for _, row in eligible.iterrows():
            print(
                f"{row['Name']} ({row['Subject']}): "
                f"{row['Attendance_Percentage']:.2f}%"
            )


def subject_wise_average(data):
    """Return the average student attendance percentage for each subject."""
    return (
        data.groupby("Subject", as_index=False)["Attendance_Percentage"]
        .mean()
        .rename(columns={"Attendance_Percentage": "Average_Attendance"})
        .sort_values("Subject")
    )


def show_subject_averages(data):
    """Menu option 3: display and plot subject-wise average attendance."""
    averages = subject_wise_average(data)

    print("\nSUBJECT-WISE AVERAGE ATTENDANCE")
    for _, row in averages.iterrows():
        print(f"{row['Subject']}: {row['Average_Attendance']:.2f}%")

    plt.figure(figsize=(8, 5))
    bars = plt.bar(
        averages["Subject"],
        averages["Average_Attendance"],
        color="steelblue",
        edgecolor="black",
    )
    plt.axhline(
        MINIMUM_ATTENDANCE,
        color="red",
        linestyle="--",
        label="75% minimum requirement",
    )
    plt.ylim(0, 100)
    plt.xlabel("Subject")
    plt.ylabel("Average attendance (%)")
    plt.title("Subject-wise Average Attendance")
    plt.xticks(rotation=25, ha="right")
    plt.legend()
    plt.bar_label(bars, fmt="%.2f%%", padding=3)
    plt.tight_layout()
    plt.show()


def show_attendance_charts(data):
    """Menu option 4: display a student bar chart and eligibility pie chart."""
    # Bar chart: attendance percentage for each student-subject record.
    labels = data["Name"] + " (" + data["Subject"] + ")"
    plt.figure(figsize=(9, 5))
    bars = plt.bar(labels, data["Attendance_Percentage"], edgecolor="black")
    plt.axhline(
        MINIMUM_ATTENDANCE,
        color="red",
        linestyle="--",
        label="75% minimum requirement",
    )
    plt.ylim(0, 100)
    plt.xlabel("Student (Subject)")
    plt.ylabel("Attendance (%)")
    plt.title("Student Attendance Percentage")
    plt.xticks(rotation=35, ha="right")
    plt.legend()
    plt.bar_label(bars, fmt="%.2f%%", padding=3)
    plt.tight_layout()

    # Pie chart: count of eligible and below-requirement records.
    eligible_count = int((data["Attendance_Percentage"] >= MINIMUM_ATTENDANCE).sum())
    shortage_count = int((data["Attendance_Percentage"] < MINIMUM_ATTENDANCE).sum())

    plt.figure(figsize=(6, 6))
    if eligible_count + shortage_count == 0:
        print("No data available for the pie chart.")
    else:
        plt.pie(
            [eligible_count, shortage_count],
            labels=["Eligible (75% or above)", "Below 75%"],
            autopct="%1.1f%%",
            startangle=90,
        )
        plt.title("Attendance Eligibility Distribution")
        plt.axis("equal")

    plt.show()


def print_menu():
    print("\n========== COLLEGE ATTENDANCE ANALYZER ==========")
    print("1. Show attendance percentage of every student")
    print("2. Show attendance shortage list (below 75%)")
    print("3. Show subject-wise average (bar chart)")
    print("4. Display attendance bar chart and pie chart")
    print("5. Exit")
    print("=================================================")


def main():
    parser = argparse.ArgumentParser(
        description="Analyze student attendance from a CSV file."
    )
    parser.add_argument(
        "csv_file",
        nargs="?",
        default=str(Path(__file__).with_name("attendance.csv")),
        help="Path to attendance CSV (default: attendance.csv beside this script)",
    )
    args = parser.parse_args()

    try:
        data, invalid_messages = load_attendance(args.csv_file)
    except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
        print(f"\nError: {error}")
        sys.exit(1)

    print("\nCollege Attendance Analyzer")
    print(f"Loaded {len(data)} valid record(s) from: {args.csv_file}")
    show_invalid_rows(invalid_messages)

    while True:
        print_menu()
        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            show_all_percentages(data)
        elif choice == "2":
            show_shortage_list(data)
        elif choice == "3":
            show_subject_averages(data)
        elif choice == "4":
            show_attendance_charts(data)
        elif choice == "5":
            print("Thank you for using College Attendance Analyzer. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
