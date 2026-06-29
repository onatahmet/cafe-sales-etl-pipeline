import logging
import logging.config
import os
from datetime import datetime

LOG_LEVEL = "DEBUG"  # DEBUG | INFO | WARNING | ERROR | CRITICAL
LOG_TO_FILE = True  # dosyaya yazılsın mı?
LOG_TO_CONSOLE = True  # konsola yazılsın mı?
LOG_DIR = "logs"  # log klasörü
LOG_MAX_BYTES = 5 * 1024 * 1024  # 5 MB (rotate için)
LOG_BACKUP_COUNT = 3  # kaç yedek tutulsun

# --- Log dosyası adı  ---
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, f"uygulama_{datetime.now().strftime('%Y%m%d')}.log")

# --- Format seçenekleri ---
FORMATS = {
    "ayrintili": "[%(asctime)s] [%(levelname)-8s] [%(name)s:%(lineno)d] %(message)s",
    "kisa": "[%(asctime)s] [%(levelname)s] %(message)s",
    "sade": "%(levelname)s: %(message)s",
}
KULLANILAN_FORMAT = "ayrintili"  # buradan format seç

# --- Hangi handler'lar aktif olacak ---
aktif_handlerlar = []
if LOG_TO_CONSOLE:
    aktif_handlerlar.append("konsol")
if LOG_TO_FILE:
    aktif_handlerlar.append("dosya")

# --- dictConfig yapısı ---
LOG_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "secilen_format": {
            "format": FORMATS[KULLANILAN_FORMAT],
            "datefmt": "%Y-%m-%d %H:%M:%S",
        }
    },
    "handlers": {
        "konsol": {
            "class": "logging.StreamHandler",
            "level": LOG_LEVEL,
            "formatter": "secilen_format",
            "stream": "ext://sys.stdout",
        },
        "dosya": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": LOG_LEVEL,
            "formatter": "secilen_format",
            "filename": LOG_FILE,
            "maxBytes": LOG_MAX_BYTES,
            "backupCount": LOG_BACKUP_COUNT,
            "encoding": "UTF-8",
        },
    },
    "root": {
        "level": LOG_LEVEL,
        "handlers": aktif_handlerlar,
    },
}

# --- Config'i uygula ---


def setup_logging():
    """Bu fonksiyon çağrildiği an tüm projede  log ayarlari aktif olur."""
    logging.config.dictConfig(LOG_CONFIG)
