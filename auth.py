from accounts import Account

def inject_auth(headers: dict, account: Account) -> dict:
    """
    Injects the Bearer token for the given account into the headers.
    """
    new_headers = headers.copy()
    
    # We must remove some headers that could break the upstream request or cause conflicts
    new_headers.pop("host", None)
    new_headers.pop("content-length", None)
    
    # Inject our account's token
    new_headers["authorization"] = f"Bearer {account.token}"
    
    return new_headers
