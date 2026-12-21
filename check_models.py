import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_gigachat import GigaChat

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

credentials = os.getenv("GIGACHAT_CREDENTIALS")
cert = BASE_DIR / "russian_trusted_root_ca_pem.crt"

client = GigaChat(
    credentials=credentials,
    ca_bundle_file=str(cert),
    verify_ssl_certs=True,
    base_url="https://api.giga.chat/v1",
)

print("Доступные модели:")
for item in client.get_models().data:
    print(item.id_)
