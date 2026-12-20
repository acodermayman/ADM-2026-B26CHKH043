"""Sinh đầy đủ biểu đồ PNG cho 4 bài Lab và sao chép JSON vào reports/labN/."""
import json
import shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import ROOT

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.grid": True,
    "grid.alpha": 0.3,
    "figure.dpi": 200,
})

NAVY = "#002D62"
ORANGE = "#EA580C"
TEAL = "#0F766E"
SLATE = "#475569"


def ensure_lab_dirs():
    for i in range(1, 5):
        (ROOT / "reports" / f"lab{i}" / "figures").mkdir(parents=True, exist_ok=True)


def make_lab1_figs():
    exp = json.loads((ROOT / "reports" / "lab1_experiments.json").read_text(encoding="utf-8"))
    fig_dir = ROOT / "reports" / "lab1" / "figures"

    # E1: local[1] vs local[2]
    e1 = exp["e1_parallelism"]
    labels = ["local[1]\n(1 partition)", "local[2]\n(2 partitions)"]
    medians = [e1["local[1]"]["median_sec"], e1["local[2]"]["median_sec"]]
    fig, ax = plt.subplots(figsize=(5.5, 3.3))
    bars = ax.bar(labels, medians, color=[SLATE, NAVY], width=0.48)
    ax.set_ylabel("Median runtime (s)")
    ax.set_title("Lab 1 E1: Median Runtime local[1] vs local[2] (1M rows)")
    ax.set_ylim(0, max(medians) * 1.25)
    for b, v in zip(bars, medians):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.005, f"{v:.4f} s", ha="center", va="bottom", fontweight="bold")
    fig.tight_layout()
    fig.savefig(fig_dir / "lab1_e1_parallelism.png")
    plt.close(fig)

    # E2: avg cnt by hour on workingday=1
    rows = sorted(exp["e2_custom_query"]["spark_workingday_all"], key=lambda r: r["hr"])
    hrs = [r["hr"] for r in rows]
    avgs = [r["avg_cnt"] for r in rows]
    colors = [ORANGE if h in (7, 8, 17, 18) else NAVY for h in hrs]
    fig, ax = plt.subplots(figsize=(7.2, 3.5))
    ax.bar(hrs, avgs, color=colors)
    ax.set_xticks(hrs)
    ax.set_xlabel("Hour of day (hr)")
    ax.set_ylabel("Average rentals (cnt)")
    ax.set_title("Lab 1 E2: Average Bike Rentals by Hour on Working Days (workingday=1)")
    fig.tight_layout()
    fig.savefig(fig_dir / "lab1_e2_workingday_hr.png")
    plt.close(fig)

    shutil.copy2(ROOT / "reports" / "lab1_environment.json", ROOT / "reports" / "lab1" / "lab1_environment.json")
    shutil.copy2(ROOT / "reports" / "lab1_experiments.json", ROOT / "reports" / "lab1" / "lab1_experiments.json")


def make_lab2_figs():
    exp = json.loads((ROOT / "reports" / "lab2_experiments.json").read_text(encoding="utf-8"))
    fig_dir = ROOT / "reports" / "lab2" / "figures"

    # AVG(cnt) by hr
    by_hr = exp["queries_and_15x"]["by_hr"]
    hrs = [r["hr"] for r in by_hr]
    avgs = [r["avg_cnt"] for r in by_hr]
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    ax.bar(hrs, avgs, color=[ORANGE if h == 17 else NAVY for h in hrs])
    ax.set_xticks(hrs)
    ax.set_xlabel("Hour of day (hr)")
    ax.set_ylabel("AVG(cnt)")
    ax.set_title("Lab 2: Average Bike Rentals by Hour (Spark SQL on Bronze)")
    fig.tight_layout()
    fig.savefig(fig_dir / "lab2_avg_by_hr.png")
    plt.close(fig)

    # E1: Streaming 4x30 vs 6x20 vs maxFilesPerTrigger=2
    s_4x30 = exp["e1_4x30"]["elapsed_sec"]
    s_6x20 = exp["e1_6x20"]["elapsed_sec"]
    s_max2 = exp["stream_max2"]["elapsed_sec"]
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    labels = ["E1: 4x30\n(maxFiles=1)", "4x30\n(maxFiles=2)", "E1: 6x20\n(maxFiles=1)"]
    vals = [s_4x30, s_max2, s_6x20]
    bars = ax.bar(labels, vals, color=[NAVY, TEAL, ORANGE], width=0.5)
    ax.set_ylabel("Total elapsed time (s)")
    ax.set_title("Lab 2 E1: End-to-End Streaming Time (120 events)")
    ax.set_ylim(0, max(vals) * 1.22)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.15, f"{v:.3f} s", ha="center", va="bottom", fontweight="bold")
    fig.tight_layout()
    fig.savefig(fig_dir / "lab2_e1_stream.png")
    plt.close(fig)

    # E2: Scale storage & runtime
    e2 = exp["e2_scale"]
    scales = ["1x", "5x", "10x"]
    sizes_mb = [e2[s]["size_bytes"] / (1024 * 1024) for s in scales]
    meds = [e2[s]["median_sec"] for s in scales]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.2))
    b1 = ax1.bar(scales, sizes_mb, color=NAVY, width=0.5)
    ax1.set_title("Parquet Size (MB)")
    ax1.set_ylabel("Size (MB)")
    ax1.set_ylim(0, max(sizes_mb) * 1.25)
    for b, v in zip(b1, sizes_mb):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.1, f"{v:.2f}", ha="center", va="bottom", fontsize=9)
    b2 = ax2.bar(scales, meds, color=ORANGE, width=0.5)
    ax2.set_title("Query Median Runtime (s)")
    ax2.set_ylabel("Time (s)")
    ax2.set_ylim(0, max(meds) * 1.25)
    for b, v in zip(b2, meds):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.01, f"{v:.3f}s", ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    fig.savefig(fig_dir / "lab2_e2_scale.png")
    plt.close(fig)

    for name in ["lab2_batch.json", "lab2_stream.json", "lab2_experiments.json"]:
        shutil.copy2(ROOT / "reports" / name, ROOT / "reports" / "lab2" / name)


def make_lab3_figs():
    qa = json.loads((ROOT / "reports" / "lab3_quality.json").read_text(encoding="utf-8"))
    fig_dir = ROOT / "reports" / "lab3" / "figures"

    # Row counts Bronze vs Dirty vs Silver
    labels = ["Bronze (raw)", "Dirty (injected)", "Silver (cleaned)"]
    vals = [qa["bronze_rows"], qa["dirty_rows"], qa["silver_rows"]]
    fig, ax = plt.subplots(figsize=(6.0, 3.3))
    bars = ax.bar(labels, vals, color=[NAVY, ORANGE, TEAL], width=0.5)
    ax.set_ylabel("Row count")
    ax.set_title("Lab 3: Row Counts Across Bronze, Dirty, and Silver")
    ax.set_ylim(16500, 18000)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 30, f"{v:,}", ha="center", va="bottom", fontweight="bold")
    fig.tight_layout()
    fig.savefig(fig_dir / "lab3_row_counts.png")
    plt.close(fig)

    # E1: Histogram comparing hum under Policy A (fill=0.5) vs Policy B (drop null)
    raw = pd.read_csv(ROOT / "data" / "raw" / "hour.csv")
    dirty = raw.copy()
    dirty.loc[dirty["instant"] % 97 == 0, "hum"] = np.nan
    dirty.loc[dirty["instant"] % 151 == 0, "temp"] = 9.9
    dirty.loc[dirty["instant"] % 211 == 0, "cnt"] = -5
    base_clean = dirty[(dirty["cnt"] >= 0) & (dirty["temp"] >= 0) & (dirty["temp"] <= 1)].copy()
    hum_a = base_clean["hum"].fillna(0.5)
    hum_b = base_clean["hum"].dropna()

    fig, ax = plt.subplots(figsize=(6.8, 3.3))
    bins = np.linspace(0.0, 1.0, 26)
    ax.hist(hum_a, bins=bins, alpha=0.65, color=ORANGE, label=f"Policy A: Fill 0.5 (n={len(hum_a):,})", edgecolor="white")
    ax.hist(hum_b, bins=bins, alpha=0.65, color=NAVY, label=f"Policy B: Drop null (n={len(hum_b):,})", edgecolor="white")
    ax.axvline(0.5, color="#B91C1C", linestyle="--", linewidth=1.3, label="Imputed value (0.5)")
    ax.set_xlabel("Normalized humidity (hum)")
    ax.set_ylabel("Frequency (rows)")
    ax.set_title("Lab 3 E1: Humidity Distribution — Fill 0.5 vs Drop Null")
    ax.legend(fontsize=8.5, loc="upper left")
    fig.tight_layout()
    fig.savefig(fig_dir / "lab3_e1_hum_hist.png")
    plt.close(fig)

    for name in ["lab3_quality.json", "lab3_validation.json", "lab3_experiments.json"]:
        shutil.copy2(ROOT / "reports" / name, ROOT / "reports" / "lab3" / name)


def make_lab4_figs():
    m4 = json.loads((ROOT / "reports" / "lab4_models.json").read_text(encoding="utf-8"))
    nn = json.loads((ROOT / "reports" / "lab4_nn.json").read_text(encoding="utf-8"))
    tmp = json.loads((ROOT / "reports" / "lab4_temporal.json").read_text(encoding="utf-8"))
    exp = json.loads((ROOT / "reports" / "lab4_experiments.json").read_text(encoding="utf-8"))
    fig_dir = ROOT / "reports" / "lab4" / "figures"

    # RMSE comparison
    names = ["Baseline\n(Train Mean)", "Linear\nRegression", "Random Forest\n(15 trees)", "MLP CPU\n(24, 12)"]
    rmses = [
        m4["baseline_train_mean"]["rmse"],
        m4["models"]["linear_regression"]["rmse"],
        m4["models"]["random_forest"]["rmse"],
        nn["rmse"],
    ]
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    bars = ax.bar(names, rmses, color=[SLATE, NAVY, TEAL, ORANGE], width=0.55)
    ax.set_ylabel("Test RMSE (cnt)")
    ax.set_title("Lab 4: Test RMSE Comparison Across Models (Chronological 80/20)")
    ax.set_ylim(0, max(rmses) * 1.18)
    for b, v in zip(bars, rmses):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.2f}", ha="center", va="bottom", fontweight="bold")
    fig.tight_layout()
    fig.savefig(fig_dir / "lab4_rmse_comparison.png")
    plt.close(fig)

    # Temporal mean_cnt by month
    months = [r["mnth"] for r in tmp["by_month"]]
    means = [r["mean_cnt"] for r in tmp["by_month"]]
    fig, ax = plt.subplots(figsize=(6.6, 3.2))
    ax.plot(months, means, marker="o", color=NAVY, linewidth=2)
    ax.set_xticks(months)
    ax.set_xlabel("Month (1-12)")
    ax.set_ylabel("Mean rentals (cnt)")
    ax.set_title("Lab 4: Monthly Average Bike Rentals (Silver Dataset)")
    fig.tight_layout()
    fig.savefig(fig_dir / "lab4_temporal_monthly.png")
    plt.close(fig)

    # E1: Classification metrics
    cls = exp["e1_classification_p75"]
    c_labels = ["Accuracy", "F1-score", "Weighted\nPrecision", "Weighted\nRecall"]
    c_vals = [cls["accuracy"], cls["f1"], cls["weightedPrecision"], cls["weightedRecall"]]
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    bars = ax.bar(c_labels, c_vals, color=[NAVY, ORANGE, TEAL, SLATE], width=0.5)
    ax.set_ylim(0.75, 0.92)
    ax.set_ylabel("Score")
    ax.set_title("Lab 4 E1: Binary Classification Metrics (cnt > P75=198)")
    for b, v in zip(bars, c_vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.004, f"{v:.4f}", ha="center", va="bottom", fontweight="bold", fontsize=9)
    fig.tight_layout()
    fig.savefig(fig_dir / "lab4_e1_cls_metrics.png")
    plt.close(fig)

    # E2: Test MAE & RMSE by month
    em = exp["e2_error_by_month"]
    m_labels = [f"T{r['mnth']}" for r in em]
    maes = [r["mae"] for r in em]
    m_rmses = [r["rmse"] for r in em]
    x = np.arange(len(m_labels))
    w = 0.35
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    b1 = ax.bar(x - w / 2, maes, w, label="MAE", color=NAVY)
    b2 = ax.bar(x + w / 2, m_rmses, w, label="RMSE", color=ORANGE)
    ax.set_xticks(x)
    ax.set_xticklabels(m_labels)
    ax.set_ylabel("Error (cnt)")
    ax.set_title("Lab 4 E2: RF Test Error Breakdown by Month (2012)")
    ax.set_ylim(0, max(m_rmses) * 1.22)
    ax.legend(fontsize=9)
    for b in list(b1) + list(b2):
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 0.4, f"{h:.1f}", ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    fig.savefig(fig_dir / "lab4_e2_error_month.png")
    plt.close(fig)

    for name in ["lab4_models.json", "lab4_nn.json", "lab4_temporal.json", "lab4_experiments.json"]:
        shutil.copy2(ROOT / "reports" / name, ROOT / "reports" / "lab4" / name)


if __name__ == "__main__":
    ensure_lab_dirs()
    make_lab1_figs()
    make_lab2_figs()
    make_lab3_figs()
    make_lab4_figs()
    print("All 11 figures and JSON copies generated successfully.")
