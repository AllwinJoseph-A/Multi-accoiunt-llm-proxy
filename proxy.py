import httpx
# pyrefly: ignore [missing-import]
from fastapi import Request
from fastapi.responses import StreamingResponse, Response
from accounts import AccountManager
from auth import inject_auth
from ratelimit import inspect_response
from logger import get_logger

logger = get_logger("proxy")

class ProxyEngine:
    def __init__(self, account_manager: AccountManager):
        self.account_manager = account_manager
        self.client = httpx.AsyncClient(timeout=120.0)

    async def close(self):
        await self.client.aclose()

    async def handle_request(self, request: Request, path: str):
        body = await request.body()
        max_retries = len(self.account_manager.accounts)
        
        for attempt in range(max_retries):
            account = self.account_manager.get_active_account()
            
            headers = inject_auth(dict(request.headers), account)
            url = f"{self.account_manager.upstream_url}/{path}"
            
            logger.info(f"Attempt {attempt+1}: Proxying {request.method} {url} using account {account.id}")
            
            req = self.client.build_request(
                method=request.method,
                url=url,
                headers=headers,
                content=body,
                params=request.query_params
            )
            
            # Send request using stream=True to preserve streaming chunks
            try:
                resp = await self.client.send(req, stream=True)
            except httpx.RequestError as exc:
                logger.error(f"Request error with account {account.id}: {exc}")
                self.account_manager.disable_current(cooldown_seconds=10)
                continue
            
            should_rotate, cooldown = inspect_response(resp.status_code, resp.headers, account)
            
            if should_rotate:
                logger.warning(f"Account {account.id} failed/exhausted. Rotating...")
                await resp.aclose()
                self.account_manager.disable_current(cooldown)
                continue
            
            # Prepare streaming generator
            async def stream_generator(response):
                try:
                    async for chunk in response.aiter_raw():
                        yield chunk
                finally:
                    await response.aclose()
            
            # Filter headers to remove hop-by-hop or encoding headers that break the client
            excluded_headers = ["content-encoding", "content-length", "transfer-encoding", "connection"]
            response_headers = {
                k: v for k, v in resp.headers.items() 
                if k.lower() not in excluded_headers
            }
            
            return StreamingResponse(
                stream_generator(resp),
                status_code=resp.status_code,
                headers=response_headers
            )

        logger.error("All accounts exhausted or failed.")
        return Response(content="All proxy accounts exhausted.", status_code=503)
