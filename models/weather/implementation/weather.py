"""Expose the original weather model without duplicating formulas."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from normalize_wtr import nasa, noaa, wtr, join_tee_times
