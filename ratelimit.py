from accounts import Account
from logger import get_logger

logger = get_logger("ratelimit")

def inspect_response(status_code: int, headers: dict, account: Account):
    """
    Update account state based on HTTP response status and headers.
    Returns (should_retry, cooldown_seconds)
    """
    # Convert header keys to lowercase for case-insensitive lookup
    headers_lower = {k.lower(): v for k, v in headers.items()}
    
    if status_code == 429 or status_code == 401:
        # 429 Too Many Requests or 401 Unauthorized (invalid/expired token)
        retry_after = headers_lower.get("retry-after", "60")
        cooldown = int(retry_after) if retry_after.isdigit() else 60
        logger.warning(f"Account {account.id} encountered {status_code}. Cooldown: {cooldown}s.")
        return True, cooldown
    
    # Track remaining requests if headers are present
    remaining = headers_lower.get("x-ratelimit-remaining-requests") or headers_lower.get("x-ratelimit-remaining")
    if remaining is not None and remaining.isdigit():
        account.remaining_requests = int(remaining)
        if account.remaining_requests <= 0:
            logger.warning(f"Account {account.id} rate limit exhausted based on headers.")
            return True, 60
            
    return False, 0
