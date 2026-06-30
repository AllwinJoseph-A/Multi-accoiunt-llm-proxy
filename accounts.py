import yaml
import time
from logger import get_logger

logger = get_logger("accounts")

class Account:
    def __init__(self, id, token):
        self.id = id
        self.token = token
        self.status = "active" # active, exhausted
        self.remaining_requests = 100
        self.cooldown_until = 0

    def is_available(self):
        if self.status == "exhausted" and time.time() > self.cooldown_until:
            self.status = "active"
            self.remaining_requests = 100
            logger.info(f"Account {self.id} cooldown finished. Re-enabled.")
        return self.status == "active"

class AccountManager:
    def __init__(self, config_path="config.yaml"):
        self.accounts = []
        self.current_index = 0
        self.load_config(config_path)

    def load_config(self, path):
        with open(path, "r") as f:
            config = yaml.safe_load(f)
        for acc in config.get("accounts", []):
            self.accounts.append(Account(acc["id"], acc["token"]))
        self.upstream_url = config.get("proxy", {}).get("upstream_url", "https://api.openai.com")

    def get_active_account(self):
        for _ in range(len(self.accounts)):
            acc = self.accounts[self.current_index]
            if acc.is_available():
                return acc
            self.current_index = (self.current_index + 1) % len(self.accounts)
        raise Exception("No available accounts. All accounts are exhausted.")

    def rotate(self):
        logger.info(f"Rotating from account {self.accounts[self.current_index].id}")
        self.current_index = (self.current_index + 1) % len(self.accounts)
        return self.get_active_account()
        
    def disable_current(self, cooldown_seconds=60):
        acc = self.accounts[self.current_index]
        acc.status = "exhausted"
        acc.cooldown_until = time.time() + cooldown_seconds
        logger.warning(f"Account {acc.id} exhausted. Cooldown for {cooldown_seconds}s.")
