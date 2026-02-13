
from fastapi import FastAPI, Request,File,UploadFile
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import time
# from routes.auth_routes import auth_router
# from routes.post_routes import postRouter
# from routes.file_handling import file_router
# from routes.todo_routers import todo_router
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os


app = FastAPI()



#Fastapi Builtin Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


#Custom Middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    print(process_time)
    response.headers["X-Process-Time"] = str(process_time)
    return response


#Global exception handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        errors.append({
            "field":".".join(map(str, error["loc"])),
            "message":error["msg"],
            "type":error["type"]
        })
    return JSONResponse(status_code=400, content={"status": "error","message": "validation Failed","errors": errors})
