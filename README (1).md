# College Attendance Analyzer

**PS No.: 93 | B.Tech Computer Science and Engineering**  
**Rungta International Skills University**

A Python 3 console project that reads attendance records from a CSV file, calculates attendance percentages, identifies records below the 75% requirement, calculates subject-wise averages, and displays Matplotlib charts.

## Project files

- `attendance_analyzer.py` — complete Python application
- `attendance.csv` — sample input data
- `requirements.txt` — required Python packages

## CSV format

The CSV must contain these exact column names:

`Name, Subject, Classes_Held, Classes_Attended`

Example:

```csv
Name,Subject,Classes_Held,Classes_Attended
Aman,Python,40,36
Riya,Python,40,28
Karan,Python,40,30
Aman,Maths,50,45
```

## Setup

1. Install Python 3.
2. Open a terminal in this project folder.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

## Run

```bash
python attendance_analyzer.py
```

To use another CSV file:

```bash
python attendance_analyzer.py path/to/your_attendance.csv
```

## Console menu

1. Show attendance percentage of every student.
2. Show students below 75% and list eligible students.
3. Show subject-wise average attendance and a bar chart.
4. Display a student attendance bar chart and an eligibility pie chart.
5. Exit.

## Validation

Invalid rows are skipped with a message. The program checks for empty names/subjects, non-numeric or non-whole-number class counts, zero/negative classes held, negative classes attended, and attended classes greater than classes held.

## Attendance formula

`Attendance Percentage = (Classes_Attended / Classes_Held) * 100`

A record is eligible when attendance is **75% or higher**. Exactly 75% is eligible.

## Expected results for the supplied sample

- Aman (Python): 90.00%
- Riya (Python): 70.00%
- Karan (Python): 75.00%
- Aman (Maths): 90.00%
- Python average: 78.33%
- Maths average: 90.00%

The subject-wise average is the arithmetic mean of the attendance percentages for records in that subject.

## Test the invalid-row case

Create a CSV with:

```csv
Name,Subject,Classes_Held,Classes_Attended
Aman,Python,40,45
```

Run the program with that file. It should report that attended (45) cannot exceed held (40), and skip the row. If every row is invalid, it reports that no valid attendance records were found.
