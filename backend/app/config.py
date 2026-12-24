from pathlib import Path

# config.py is in backend/app/, so the backend folder is two levels up
BACKEND_FOLDER = Path(__file__).parent.parent
# The whole database is one file, in backend/data/ (ignored by Git)
DATABASE_PATH = BACKEND_FOLDER / "data" / "klaro.db"
# The uploaded PDFs, one file per document named after its id (3.pdf), also in backend/data/
PDF_FOLDER = BACKEND_FOLDER / "data" / "pdfs"

# The address of the Angular page, the only one allowed to call the API
FRONTEND_URL = "http://localhost:4200"
