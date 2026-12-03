from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
FEATURES_CSV = DATA_DIR / "Section3_real_case_data.csv"
DIST_CSV = DATA_DIR / "real_case_distance_matrix.csv"
TIME_CSV = DATA_DIR / "real_case_time_matrix.csv"

DEPOT = 0
NUM_VEHICLES = 7
CAPACITY = 37000      # OR-Tools'taki araç kapasitesini buraya yaz