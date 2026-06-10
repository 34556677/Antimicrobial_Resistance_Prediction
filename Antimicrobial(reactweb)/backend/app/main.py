from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import user, prediction, compare, auth
from app.database.init_db import init_db
from app.routers import lab_test
from app.routers import prediction_input
from app.routers import admin
from app.core.security import hash_password
from app.routers.report import router as report_router





app = FastAPI(title="ML Prediction Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    init_db()

app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(user.router, prefix="/users", tags=["Users"])
app.include_router(compare.router, prefix="/compare", tags=["Compare"])
app.include_router(lab_test.router)
app.include_router(prediction_input.router)
app.include_router(admin.router)
app.include_router(prediction.router)
app.include_router(report_router)




@app.get("/")
def root():
    return {"message": "Backend running successfully"}
