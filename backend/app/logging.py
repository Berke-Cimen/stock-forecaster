import logging
import sys
from .config import get_settings

settings = get_settings()

def setup_logging():
    logging.basicConfig(
        level=logging.DEBUG if settings.debug else logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)]
    )

    # Reduce noise from third-party libraries
    logging.getLogger("yfinance").setLevel(logging.WARNING)
    logging.getLogger("alpha_vantage").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
