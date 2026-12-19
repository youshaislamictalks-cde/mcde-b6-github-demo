"""
The GitHub History of the Scala Language
Runs all 10 analysis tasks and saves tables and charts in outputs/.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "datasets"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

TARGET_FILE = "src/compiler/scala/reflect/reify/phases/Calculate.scala"
AUTHORS = ["xeno-by", "soc"]

def main():
    # Task 1: Load the three supplied CSV datasets.
    pulls_one = pd.read_csv(DATA_DIR / "pulls_2011-2013.csv")
    pulls_two = pd.read_csv(DATA_DIR / "pulls_2014-2018.csv")
    pull_files = pd.read_csv(DATA_DIR / "pull_files.csv")

    # Task 2: Combine pull request tables and parse dates as UTC.
    pulls = pd.concat([pulls_one, pulls_two], ignore_index=True)
    pulls["date"] = pd.to_datetime(pulls["date"], utc=True, errors="coerce")
    pulls = pulls.dropna(subset=["pid", "user", "date"]).drop_duplicates(subset="pid")

    # Task 3: Merge pull requests with changed-file records.
    data = pulls.merge(pull_files, on="pid", how="inner")

    # Task 4: Monthly project activity. Count PRs, not changed-file rows.
    monthly = (pulls.assign(month=pulls.date.dt.month, year=pulls.date.dt.year)
               .groupby(["year", "month"]).size().rename("pull_requests").reset_index())
    monthly.to_csv(OUTPUT_DIR / "task_04_monthly_activity.csv", index=False)
    monthly_plot = monthly.assign(period=pd.to_datetime(
        monthly["year"].astype(str) + "-" + monthly["month"].astype(str).str.zfill(2)))
    fig, ax = plt.subplots(figsize=(13, 5))
    ax.plot(monthly_plot["period"], monthly_plot["pull_requests"], linewidth=1.5)
    ax.set(title="Scala GitHub Pull Requests per Month",
           xlabel="Month", ylabel="Number of pull requests")
    ax.grid(True, alpha=.25)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "task_04_monthly_activity.png", dpi=160)
    plt.close(fig)

    # Task 5: Distribution of pull requests per contributor.
    by_user = pulls.groupby("user")["pid"].nunique().sort_values(ascending=False)
    by_user.rename("pull_requests").to_csv(OUTPUT_DIR / "task_05_contributions_by_user.csv")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.hist(by_user.values, bins=20, edgecolor="black")
    ax.set(title="Distribution of Pull Requests per Contributor",
           xlabel="Number of pull requests", ylabel="Number of contributors")
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "task_05_contributor_histogram.png", dpi=160)
    plt.close(fig)

    # Task 6: Files changed in the ten latest PRs (date-based recency).
    last_10 = pulls.nlargest(10, "date")
    latest_files = (last_10.merge(pull_files, on="pid", how="inner")
                    [["pid", "user", "date", "file"]]
                    .sort_values(["date", "file"], ascending=[False, True]))
    latest_files.to_csv(OUTPUT_DIR / "task_06_files_in_last_10_prs.csv", index=False)
    unique_latest_files = sorted(latest_files["file"].dropna().unique())
    (OUTPUT_DIR / "task_06_unique_files.txt").write_text(
        "\n".join(unique_latest_files) + "\n", encoding="utf-8")

    # Tasks 7-8: Contributor expertise and recent contributors for target file.
    file_history = data[data["file"] == TARGET_FILE].copy()
    top_authors = (file_history.groupby("user")["pid"].nunique()
                   .sort_values(ascending=False).head(3)
                   .rename("pull_requests").reset_index())
    top_authors.to_csv(OUTPUT_DIR / "task_07_top_3_developers.csv", index=False)
    latest_file_prs = (file_history.sort_values("date", ascending=False)
                       .drop_duplicates("pid").head(10))
    latest_file_prs[["pid", "user", "date"]].to_csv(
        OUTPUT_DIR / "task_08_latest_10_target_file_prs.csv", index=False)
    latest_users = sorted(latest_file_prs["user"].dropna().unique())
    (OUTPUT_DIR / "task_08_latest_10_users.txt").write_text(
        "\n".join(latest_users) + "\n", encoding="utf-8")

    # Task 9: Yearly PR contributions by xeno-by and soc.
    by_author = pulls[pulls["user"].isin(AUTHORS)].copy()
    by_author["year"] = by_author["date"].dt.year
    yearly = (by_author.groupby(["year", "user"])["pid"].nunique()
              .unstack(fill_value=0).reindex(columns=AUTHORS, fill_value=0))
    yearly.to_csv(OUTPUT_DIR / "task_09_yearly_author_contributions.csv")
    ax = yearly.plot(kind="bar", figsize=(11, 5))
    ax.set(title="Yearly Pull Requests: xeno-by vs soc",
           xlabel="Year", ylabel="Number of pull requests")
    ax.legend(title="Developer")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "task_09_yearly_author_contributions.png", dpi=160)
    plt.close()

    # Task 10: Yearly contributions by those developers to the target file.
    target_authors = file_history[file_history["user"].isin(AUTHORS)].copy()
    target_authors["year"] = target_authors["date"].dt.year
    yearly_file = (target_authors.groupby(["year", "user"])["pid"].nunique()
                   .unstack(fill_value=0).reindex(columns=AUTHORS, fill_value=0))
    yearly_file.to_csv(OUTPUT_DIR / "task_10_target_file_author_contributions.csv")
    ax = yearly_file.plot(kind="bar", figsize=(11, 5))
    ax.set(title="Yearly Contributions to Calculate.scala",
           xlabel="Year", ylabel="Pull requests affecting target file")
    ax.legend(title="Developer")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "task_10_target_file_author_contributions.png", dpi=160)
    plt.close()

    # Human-readable summary of key outputs.
    summary = [
        "THE GITHUB HISTORY OF THE SCALA LANGUAGE",
        f"Pull requests loaded: {len(pulls):,}",
        f"File-change records: {len(pull_files):,}",
        f"Contributors: {pulls['user'].nunique():,}",
        f"Pull requests with file data: {len(data):,} file-change rows",
        "",
        "Task 7 - Top 3 contributors to target file:",
        top_authors.to_string(index=False),
        "",
        "Task 8 - Users among the latest 10 PRs affecting target file:",
        ", ".join(latest_users) if latest_users else "No matching pull requests",
        "",
        "Task 6 - Unique files changed in latest 10 pull requests:",
        *unique_latest_files,
    ]
    (OUTPUT_DIR / "analysis_summary.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("\n".join(summary))
    print(f"\nAll tables and charts saved in: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
