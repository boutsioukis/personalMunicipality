## aiMapMonitoring

Simple tools to inspect and visualize raw speed measurements exported from VIAtraffic viacloud as `.vcx` (XML) files, as described in the system manual (`file:///home/boutsioukis/coding/aiMapMonitoring/VIATraffic_system_manual_en.pdf`).

### Requirements

- Python 3.9 or newer
- Recommended Python packages:
  - `pandas`
  - `matplotlib`

### Installation

Install the required packages (for example with `pip`):

```bash
pip install pandas matplotlib
```

### Usage

From the project root, run:

```bash
python main.py
```

By default this reads `Export_SID_Edenstraat_LM22_29sep25_all-records.vcx` in the project root. To use another export file:

```bash
python main.py -f path/to/your_export.vcx
```

The script prints a brief summary (number of measurements, time range, basic speed statistics) and saves three plots into the `visualizations` folder:

- `time_series.png` – speed over time
- `speed_histogram.png` – distribution of speed measurements
- `hourly_profile.png` – average speed per hour of day


