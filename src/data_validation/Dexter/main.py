import argparse
import datetime as dt
import xml.etree.ElementTree as ET
from pathlib import Path

from typing import Optional

import matplotlib.pyplot as plt
import pandas as pd


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Explore VIAtraffic .vcx export files (viacloudModel XML) "
            "with simple plots and summaries."
        )
    )
    parser.add_argument(
        "-f",
        "--file",
        type=Path,
        default=Path("Export_SID_Edenstraat_LM22_29sep25_all-records.vcx"),
        help="Path to a .vcx export file (default: %(default)s)",
    )
    return parser.parse_args()


def load_vcx_speeds(path: Path) -> pd.DataFrame:
    """
    Load speed measurements from a viacloudModel .vcx export.

    The sample file has the structure:

        <viacloudModel>
            <time>...</time>
            <measurements minTs="..." maxTs="...">
                <primaryData deviceSerial="21SM0942">
                    <spd ts="2025-10-03T11:28:54Z" v="38.8"></spd>
                    ...

    This function extracts all <spd> elements under <primaryData>.
    """
    if not path.exists():
        raise FileNotFoundError(f"VCX file not found: {path}")

    # For this file size a simple DOM parse is sufficient and keeps code clear.
    tree = ET.parse(path)
    root = tree.getroot()

    measurements = root.find("./measurements/primaryData")
    if measurements is None:
        raise ValueError(
            "Could not find ./measurements/primaryData in the VCX file; "
            "the structure may differ from the sample export."
        )

    rows = []
    for elem in measurements:
        if elem.tag != "spd":
            # Future proofing: ignore non-speed elements if they appear.
            continue

        ts_raw: Optional[str] = elem.get("ts")
        v_raw: Optional[str] = elem.get("v")

        if ts_raw is None or v_raw is None:
            continue

        # Timestamps are ISO-8601 with trailing Z for UTC.
        try:
            ts = dt.datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
        except ValueError:
            # Fall back to naive parsing if the format ever changes slightly.
            ts = dt.datetime.fromisoformat(ts_raw.replace("Z", ""))

        try:
            speed = float(v_raw)
        except ValueError:
            continue

        rows.append({"timestamp": ts, "speed": speed})

    if not rows:
        raise ValueError("No <spd> elements with ts/v attributes were found in the file.")

    df = pd.DataFrame(rows).sort_values("timestamp").reset_index(drop=True)
    return df


def print_basic_summary(df: pd.DataFrame) -> None:
    speeds = df["speed"]
    t_min = df["timestamp"].min()
    t_max = df["timestamp"].max()

    print("=== Basic measurement summary ===")
    print(f"Number of measurements: {len(df):,}")
    print(f"Time range          : {t_min}  →  {t_max}")
    print()
    print("Speed statistics (assuming km/h unless configured otherwise):")
    print(f"  Min   : {speeds.min():6.2f}")
    print(f"  Mean  : {speeds.mean():6.2f}")
    print(f"  Median: {speeds.median():6.2f}")
    print(f"  85th  : {speeds.quantile(0.85):6.2f}")
    print(f"  Max   : {speeds.max():6.2f}")
    print()


def plot_time_series(df: pd.DataFrame, out_path: Path) -> None:
    plt.figure(figsize=(12, 4))
    plt.plot(df["timestamp"], df["speed"], linewidth=0.4)
    plt.xlabel("Time")
    plt.ylabel("Speed")
    plt.title("Speed over time")
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_speed_histogram(df: pd.DataFrame, out_path: Path) -> None:
    plt.figure(figsize=(6, 4))
    plt.hist(df["speed"], bins=40, edgecolor="black")
    plt.xlabel("Speed")
    plt.ylabel("Count")
    plt.title("Speed distribution")
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_hourly_profile(df: pd.DataFrame, out_path: Path) -> None:
    df = df.copy()
    df["hour"] = df["timestamp"].dt.hour
    hourly = df.groupby("hour")["speed"].mean()

    plt.figure(figsize=(6, 4))
    plt.plot(hourly.index, hourly.values, marker="o")
    plt.xticks(range(0, 24))
    plt.xlabel("Hour of day")
    plt.ylabel("Average speed")
    plt.title("Average speed by hour of day")
    plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def main() -> None:
    args = parse_args()
    df = load_vcx_speeds(args.file)
    print_basic_summary(df)

    output_dir = Path("visualizations")
    output_dir.mkdir(exist_ok=True)

    # Basic visualizations to get an intuition for the data.
    plot_time_series(df, output_dir / "time_series.png")
    plot_speed_histogram(df, output_dir / "speed_histogram.png")
    plot_hourly_profile(df, output_dir / "hourly_profile.png")

    print(f"Saved plots to: {output_dir.resolve()}")


if __name__ == "__main__":
    main()

