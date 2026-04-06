from fastapi import FastAPI
import httpx

app = FastAPI()

@app.get("/endpoint_a")
async def endpoint_a():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8001/endpoint_b")
        return response.json()
