# import requests

# BASE_URL = "https://api.frankfurter.app/latest"


# def fetch_exchange_rate(base: str, target: str, timeout: int = 5) -> float | None:
#     """Fetch live exchange rate from base -> target currency. Returns None on failure."""
#     params = {"from": base, "to": target}

#     try:
#         response = requests.get(BASE_URL, params=params, timeout=timeout)
#         response.raise_for_status()  # Triggers an error on 4xx / 5xx status codes

#         data = response.json()
#         return float(data["rates"][target])
#     except requests.exceptions.Timeout:
#         print(f"[ERROR] Request timed out for {base}->{target}")
#     except requests.exceptions.RequestException as err:
#         print(f"[ERROR] API request failed for {base}->{target}: {err}")
#     except (KeyError, ValueError) as err:
#         print(f"[ERROR] Unexpected API response format for {base}->{target}: {err}")

#     return None




import logging
import requests
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from src.config import API_BASE_URL, API_TIMEOUT_SECONDS

logger = logging.getLogger(__name__)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    retry=retry_if_exception_type(requests.exceptions.RequestException),
    reraise=True,
)
def _get_json_with_retry(params: dict) -> dict:
    response = requests.get(API_BASE_URL, params=params, timeout=API_TIMEOUT_SECONDS)
    response.raise_for_status()
    return response.json()


def fetch_exchange_rate(base: str, target: str) -> float | None:
    """Fetch live exchange rate with automatic retries. Returns None on failure."""
    try:
        data = _get_json_with_retry({"from": base, "to": target})
        rate = float(data["rates"][target])
        logger.debug("Fetched %s->%s = %.4f", base, target, rate)
        return rate
    except requests.exceptions.RequestException as err:
        logger.error("API failed after retries for %s->%s: %s", base, target, err)
    except (KeyError, ValueError) as err:
        logger.error("Unexpected API response for %s->%s: %s", base, target, err)

    return None