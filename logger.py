import logging
import re

class SensitiveFormatter(logging.Formatter):
    def format(self, record):
        original = super().format(record)
        # Redact Bearer tokens
        redacted = re.sub(r'(Bearer\s+)[^\s"\'}]+', r'\1***REDACTED***', original, flags=re.IGNORECASE)
        # Redact keys that start with sk-
        redacted = re.sub(r'(sk-[a-zA-Z0-9_-]+)', r'***REDACTED***', redacted)
        return redacted

def get_logger(name="proxy"):
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        ch = logging.StreamHandler()
        formatter = SensitiveFormatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        ch.setFormatter(formatter)
        logger.addHandler(ch)
    return logger
