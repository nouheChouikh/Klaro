from pathlib import Path

# config.py is in Klaro/backend/app/, so the project folder is three levels up
PROJECT_FOLDER = Path(__file__).parent.parent.parent
# The whole database is one file, in Klaro/data/ (ignored by Git)
DATABASE_PATH = PROJECT_FOLDER / "data" / "klaro.db"
