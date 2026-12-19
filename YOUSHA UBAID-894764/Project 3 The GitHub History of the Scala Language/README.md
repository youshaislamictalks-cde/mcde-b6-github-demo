# The GitHub History of the Scala Language

A complete, runnable implementation of all 10 tasks in the supplied DataCamp-style project.

## Project structure

```text
scala_github_history_project/
├── datasets/
│   ├── pulls_2011-2013.csv
│   ├── pulls_2014-2018.csv
│   ├── pull_files.csv
│   └── README.txt
├── outputs/                  # Generated CSV tables, TXT summaries and PNG charts
├── analysis.py               # Runs all 10 tasks in one command
├── The_GitHub_History_of_the_Scala_Language.ipynb
├── requirements.txt
└── README.md
```

## 1. Requirements

Install Python 3.10 or newer. Open a terminal in this project folder and run:

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt**
```bat
.venv\Scripts\activate.bat
```

Install packages:

```bash
python -m pip install -r requirements.txt
```

## 2. Run the complete project

In the project folder:

```bash
python analysis.py
```

The script reads the supplied CSVs, completes all ten tasks, prints a summary and writes results to `outputs/`.

## 3. Run the notebook in VS Code

1. Extract the ZIP file.
2. Open the extracted `scala_github_history_project` folder in VS Code (not just an individual file).
3. Install the VS Code **Python** and **Jupyter** extensions if prompted.
4. Select the Python interpreter from `.venv`.
5. Open `The_GitHub_History_of_the_Scala_Language.ipynb`.
6. Choose **Run All** to execute the notebook from top to bottom.

The notebook expects the `datasets` folder to remain beside it.

## 4. Tasks completed

| Task | Implementation |
|---|---|
| 1 | Load the two pull-request CSV files and changed-files CSV |
| 2 | Concatenate pull requests, parse dates as UTC, remove invalid/duplicate PR records |
| 3 | Merge pull-request metadata with changed-file records |
| 4 | Monthly pull-request activity chart |
| 5 | Histogram of pull requests per contributor |
| 6 | Files changed by the latest ten pull requests |
| 7 | Top three contributors to `Calculate.scala` |
| 8 | Contributors on the latest ten pull requests affecting `Calculate.scala` |
| 9 | Yearly contribution comparison for `xeno-by` and `soc` |
| 10 | Yearly contributions by those developers to `Calculate.scala` |

## 5. Notes on the analysis

- The supplied dataset contains 6,200 pull requests, 85,588 changed-file records and 467 distinct contributors.
- Monthly activity and contributor totals count pull requests from the pull-request table. This avoids counting one pull request multiple times just because it modified multiple files.
- “Latest” is determined by the parsed UTC date, rather than relying on pull-request ID ordering.
- Task 7 counts distinct pull requests per developer for the requested file.
- The target file is `src/compiler/scala/reflect/reify/phases/Calculate.scala`.

## 6. Main generated outputs

- `outputs/analysis_summary.txt`
- `outputs/task_04_monthly_activity.png`
- `outputs/task_05_contributor_histogram.png`
- `outputs/task_06_files_in_last_10_prs.csv`
- `outputs/task_07_top_3_developers.csv`
- `outputs/task_08_latest_10_target_file_prs.csv`
- `outputs/task_09_yearly_author_contributions.png`
- `outputs/task_10_target_file_author_contributions.png`

CSV and TXT result files for each analysis are also included.
