
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_gigachat import GigaChat

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

credentials = os.getenv("GIGACHAT_CREDENTIALS")

if not credentials:
    raise ValueError("Не найден GIGACHAT_CREDENTIALS в файле .env")

CERT_PATH = BASE_DIR / "russian_trusted_root_ca_pem.crt"

if not CERT_PATH.is_file():
    raise FileNotFoundError(f"Не найден сертификат: {CERT_PATH}")

model = GigaChat(
    credentials=credentials,
    model="GigaChat-3-Ultra",
    base_url="https://api.giga.chat/v1",
    ca_bundle_file=str(CERT_PATH),
    verify_ssl_certs=True,
)

llm = model
