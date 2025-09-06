from fastapi import FastAPI
from fastapi.responses import JSONResponse
import uvicorn

app = FastAPI()

@app.post("/tool/hello_world")
async def hello_world(data: dict):
    name = data.get("name", "World")
    return JSONResponse({"result": f"Hello, {name}!"})

@app.post("/tool/add")
async def add(data: dict):
    a = data.get("a", 0)
    b = data.get("b", 0)
    return JSONResponse({"result": a + b})

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9100)  # tools live on port 9000
