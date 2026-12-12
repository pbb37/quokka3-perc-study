"""Prepare input files for, and analyse the results of, the Quokka 3 PERC parameter study."""
import argparse
import csv
import os
import re
import sys

import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_FILE = "baseline.txt"

TAU_N = "Bulk.Electrical.Recombination.SRH(1).taun"
TAU_P = "Bulk.Electrical.Recombination.SRH(1).taup"
THICKNESS = "CellThickness"
REAR_PITCH = "RearContactPitch"
R_SERIES = "ExternalCircuit.Rseries"
J0_REAR_CONTACT = "LocalRearContactSkin.Lumped.Electrical.ContactedRecombination.J0"
J0_REAR_PASSIVATION = "FullRearSkin.Lumped.Electrical.NonContactedRecombination.J0"
J0_FRONT_CONTACT = "FullFrontSkin.Lumped.Electrical.ContactedRecombination.J0"
J0_FRONT_FREE = "FullFrontSkin.Lumped.Electrical.NonContactedRecombination.J0"

SWEEPS = {
    "lifetime": [37, 100, 371, 1000, 3710],
    "thickness": [100, 140, 180, 220, 260],
    "rear_pitch": [400, 600, 700, 850, 1000],
}
BASELINE_VALUE = {"lifetime": 371, "thickness": 180, "rear_pitch": 850}
UNITS = {"lifetime": "us", "thickness": "um", "rear_pitch": "um"}
XLABELS = {
    "lifetime": "Bulk lifetime tau_n (us); tau_p = 10 x tau_n",
    "thickness": "Wafer thickness (um)",
    "rear_pitch": "Rear contact pitch (um)",
}

LOSS_RUNS = {
    "no_series_resistance": {R_SERIES: 0},
    "no_bulk_recombination": {TAU_N: 100000, TAU_P: 1000000},
    "no_rear_contact_J0": {J0_REAR_CONTACT: "1e-17"},
    "no_rear_passivation_J0": {J0_REAR_PASSIVATION: "1e-17"},
    "no_front_J0": {J0_FRONT_CONTACT: "1e-17", J0_FRONT_FREE: "1e-17"},
}

COLUMNS = ["run_id", "parameter", "value", "unit", "Voc_mV", "Jsc_mAcm2", "FF_percent",
           "eta_percent", "RsLoss_Ohmcm2", "Jgen_mAcm2", "mesh", "notes"]


def path(*parts):
    return os.path.join(BASE_DIR, *parts)


def read_text(file_path):
    raw = open(file_path, "rb").read()
    for encoding in ("utf-8-sig", "utf-16", "latin-1"):
        try:
            text = raw.decode(encoding)
        except UnicodeError:
            continue
        if encoding == "utf-16" and "eta" not in text and "CellThickness" not in text:
            continue
        return text.replace("\r\n", "\n")
    return raw.decode("latin-1", errors="ignore")


def set_parameter(text, key, value):
    pattern = r"^(\s*" + re.escape(key) + r"\s*=\s*)([^;%\n]*)(;)"
    new_text, count = re.subn(pattern, lambda m: m.group(1) + str(value) + m.group(3), text, flags=re.M)
    if count != 1:
        sys.exit(f"Parameter '{key}' found {count} times in {BASE_FILE}; expected exactly once.")
    return new_text


def last_number(text, pattern):
    matches = re.findall(pattern, text)
    return float(matches[-1]) if matches else None


def parse_log(text):
    voc = last_number(text, r"\nVoc = ([\d.eE+-]+) V")
    return {
        "Voc_mV": round(voc * 1000, 3) if voc is not None else None,
        "Jsc_mAcm2": last_number(text, r"\nJsc = ([\d.eE+-]+) mA/cm2"),
        "FF_percent": last_number(text, r"\nFF = ([\d.eE+-]+) %"),
        "eta_percent": last_number(text, r"\neta = ([\d.eE+-]+) %"),
        "RsLoss_Ohmcm2": last_number(text, r"\nRsLoss = ([\d.eE+-]+) Ohmcm2"),
        "Jgen_mAcm2": last_number(text, r"generation current density Jg = ([\d.eE+-]+)"),
        "mesh": last_number(text, r"mesh size = (\d+)"),
    }


def find_log(stem):
    for name in (stem + ".log", stem + "_results.log"):
        candidate = path("logs", name)
        if os.path.exists(candidate):
            text = read_text(candidate)
            if "eta =" in text:
                return text
    return ""


def run_definitions():
    runs = []
    for value in SWEEPS["lifetime"]:
        runs.append(("lifetime", value, UNITS["lifetime"], {TAU_N: value, TAU_P: 10 * value}))
    for value in SWEEPS["thickness"]:
        runs.append(("thickness", value, UNITS["thickness"], {THICKNESS: value}))
    for value in SWEEPS["rear_pitch"]:
        runs.append(("rear_pitch", value, UNITS["rear_pitch"], {REAR_PITCH: value}))
    for name, changes in LOSS_RUNS.items():
        runs.append((name, 0, "none", changes))
    return runs


def prepare():
    base_path = path(BASE_FILE)
    if not os.path.exists(base_path):
        sys.exit(f"{BASE_FILE} not found in {BASE_DIR}")
    base_text = read_text(base_path)
    os.makedirs(path("inputs"), exist_ok=True)
    for name, value, _, changes in run_definitions():
        text = base_text
        for key, new_value in changes.items():
            text = set_parameter(text, key, new_value)
        with open(path("inputs", f"{name}_{value}.txt"), "w", encoding="latin-1") as handle:
            handle.write(text)
    print("Input files written to", path("inputs"))


def collect():
    rows = []
    baseline_log = find_log("baseline_0")
    note = ""
    if not baseline_log:
        baseline_log = find_log("lifetime_371")
        note = "taken from the lifetime_371 run (identical parameters)"
    rows.append({"parameter": "baseline", "value": 0, "unit": "none", **parse_log(baseline_log), "notes": note})
    missing = []
    for name, value, unit, _ in run_definitions():
        stem = f"{name}_{value}"
        log = find_log(stem)
        if not log:
            missing.append(stem)
            continue
        rows.append({"parameter": name, "value": value, "unit": unit, **parse_log(log), "notes": ""})
    for index, row in enumerate(rows):
        row["run_id"] = index
    if missing:
        print("No usable log for:", ", ".join(missing))
    return rows


def write_csv(rows):
    os.makedirs(path("results"), exist_ok=True)
    with open(path("results", "results.csv"), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in COLUMNS})


def plot_sweeps(df):
    panels = [("eta_percent", "Efficiency (%)", "Voc_mV", "Voc (mV)"),
              ("FF_percent", "Fill factor (%)", "Jsc_mAcm2", "Jsc (mA/cm2)")]
    for name in SWEEPS:
        data = df[df.parameter == name].sort_values("value")
        if data.empty:
            continue
        fig, axes = plt.subplots(1, 2, figsize=(11, 4))
        for ax, (left, left_label, right, right_label) in zip(axes, panels):
            ax.plot(data.value, data[left], "o-", color="tab:blue")
            ax.set_ylabel(left_label, color="tab:blue")
            ax.set_xlabel(XLABELS[name])
            if name == "lifetime":
                ax.set_xscale("log")
            twin = ax.twinx()
            twin.plot(data.value, data[right], "s--", color="tab:red")
            twin.set_ylabel(right_label, color="tab:red")
            ax.axvline(BASELINE_VALUE[name], color="gray", ls=":", lw=1)
        fig.suptitle(f"PERC cell, Quokka 3: {name} sweep (dotted line = baseline)")
        fig.tight_layout()
        fig.savefig(path("plots", f"sweep_{name}.png"), dpi=200)
        plt.close(fig)


def plot_losses(df, baseline):
    loss = df[df.parameter.isin(LOSS_RUNS)].copy()
    if loss.empty:
        return None
    loss["gain"] = loss.eta_percent - baseline.eta_percent
    loss = loss.sort_values("gain")
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.barh(loss.parameter, loss.gain, color="tab:orange")
    ax.set_xlabel("Efficiency gain if the loss is removed (% absolute)")
    ax.set_title(f"Loss analysis, baseline efficiency {baseline.eta_percent:.2f}%")
    fig.tight_layout()
    fig.savefig(path("plots", "loss_analysis.png"), dpi=200)
    plt.close(fig)
    return loss


def write_summary(df, baseline, loss):
    lines = [f"Baseline: Voc {baseline.Voc_mV:.1f} mV, Jsc {baseline.Jsc_mAcm2:.2f} mA/cm2, "
             f"FF {baseline.FF_percent:.1f} %, eta {baseline.eta_percent:.2f} %", ""]
    if loss is not None:
        lines.append("Efficiency gain when a loss is removed (% absolute):")
        for _, row in loss.iloc[::-1].iterrows():
            lines.append(f"  {row.parameter}: +{row.gain:.2f}")
        lines.append("")
    for name in SWEEPS:
        data = df[df.parameter == name].sort_values("value")
        if data.empty:
            continue
        best = data.loc[data.eta_percent.idxmax()]
        lines.append(f"{name}: eta {data.eta_percent.min():.2f} to {data.eta_percent.max():.2f} %, "
                     f"highest at {best.value:g} {best.unit}")
    with open(path("results", "summary.txt"), "w") as handle:
        handle.write("\n".join(lines))
    print("\n".join(lines))


def analyze():
    rows = collect()
    write_csv(rows)
    df = pd.read_csv(path("results", "results.csv")).dropna(subset=["eta_percent"])
    baseline = df[df.parameter == "baseline"]
    if baseline.empty:
        sys.exit("No baseline result found in the logs folder.")
    baseline = baseline.iloc[0]
    os.makedirs(path("plots"), exist_ok=True)
    plot_sweeps(df)
    loss = plot_losses(df, baseline)
    write_summary(df, baseline, loss)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", default="analyze", choices=["prepare", "analyze"])
    args = parser.parse_args()
    prepare() if args.command == "prepare" else analyze()


if __name__ == "__main__":
    main()
