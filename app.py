from fastapi import FastAPI, Request
from accounts import AccountManager
from proxy import ProxyEngine
from logger import get_logger
import uvicorn
import yaml
import os

logger = get_logger("app")

app = FastAPI(title="Multi-Account LLM Proxy")

# Resolve config.yaml relative to this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.yaml")

account_manager = AccountManager(CONFIG_PATH)
proxy_engine = ProxyEngine(account_manager)

@app.on_event("shutdown")
async def shutdown_event():
    await proxy_engine.close()

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"])
async def catch_all(request: Request, path: str):
    return await proxy_engine.handle_request(request, path)

if __name__ == "__main__":
    with open(CONFIG_PATH, "r") as f:
        config = yaml.safe_load(f)
    host = config.get("proxy", {}).get("host", "127.0.0.1")
    port = config.get("proxy", {}).get("port", 8000)
    logger.info(f"Starting proxy on {host}:{port}")
    uvicorn.run("app:app", host=host, port=port, reload=True)
