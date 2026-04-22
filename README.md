# NHS Hospital Admissions Heatmap Visualization

Research Methods Coursework 2 - University of Nottingham

## Overview

This project visualizes NHS Hospital Episode Statistics (HES) data from 2019-2023 to reveal the impact of COVID-19 lockdown on hospital admissions across different diagnosis categories.

## Visualization

The heatmap displays:
- **X-axis**: Years (2019-20, 2020-21, 2021-22, 2022-23)
- **Y-axis**: Top 20 diagnosis categories by admission volume
- **Color**: Number of hospital admissions (Yellow = low, Orange = medium, Red = high)

## Key Findings

1. **Significant decreases in 2020-21**: 15-40% drops in injury/trauma and elective procedures
2. **Maintained services**: Essential emergency services continued throughout
3. **Recovery pattern**: Gradual return to pre-pandemic levels in 2021-22 and 2022-23

## Data Source

NHS Hospital Episode Statistics (HES), official datasets for 2019-20 through 2022-23

## Requirements

```
pandas
matplotlib
seaborn
openpyxl
xlrd
```

## Installation

```bash
pip install pandas matplotlib seaborn openpyxl xlrd
```

## Usage

1. Download NHS HES data files
2. Update `DATA_DIR` in the script to point to your data directory
3. Run the script:

```bash
python nhs_heatmap_visualization.py
```

## Output

- `nhs_heatmap_final.png`: High-resolution heatmap visualization (300 DPI)

## Author

Student submission for COMP4037 Research Methods, April 2026

## License

Academic use only - University of Nottingham
