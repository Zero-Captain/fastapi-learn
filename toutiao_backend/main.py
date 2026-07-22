from fastapi import FastAPI
from routers import news, users, favorite
from fastapi.middleware.cors import CORSMiddleware

from utils.exception_handlers import register_exception_handlers

app = FastAPI()

#注册异常处理器
register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], #允许的源，开发环境允许所有源，生产环境需要指定
    allow_credentials=True, #允许凭证，如cookies
    allow_methods=["*"], #允许的HTTP方法，如GET、POST等
    allow_headers=["*"], #允许的HTTP头
)

@app.get("/")
def read_root():
    return {"Message": "Hello World"}

#挂载路由/注册路由
app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)


