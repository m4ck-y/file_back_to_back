from fastapi import FastAPI

app = FastAPI()

@app.get("/endpoint_b")
async def endpoint_b():
    return {"status": "success", "message": "Endpoint B called successfully"}
