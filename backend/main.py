# main.py
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# ---- 定義一個資料模型 (給 POST 用) ----
class Item(BaseModel):
    name: str
    price: float
    description: str | None = None


# ---- 一個最簡單的 GET API ----
@app.get("/")
def read_root():
    return {"message": "Hello FastAPI!"}


# ---- 帶路徑參數的 GET API ----
@app.get("/hello/{username}")
def say_hello(username: str):
    return {"message": f"Hello, {username}!"}


# ---- 一個接 JSON Body 的 POST API ----
@app.post("/items/")
def create_item(item: Item):
    return {
        "message": "Item received!",
        "item": item,  # FastAPI 會自動轉成 JSON
    }
