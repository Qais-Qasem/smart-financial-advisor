from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RAW_CSV = DATA_DIR / "transactions.csv"
DB_PATH = DATA_DIR / "transactions.db"
INDEX_PATH = DATA_DIR / "transactions.faiss"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
