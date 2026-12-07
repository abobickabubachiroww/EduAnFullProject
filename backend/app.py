import os
from contextlib import asynccontextmanager
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from typing import Annotated, Literal
from zipfile import BadZipFile, ZipFile

import joblib
import pandas as pd
from fastapi import FastAPI, File, Header, HTTPException, Query, Request, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from dataset import DEFAULT_DATA, STUDENT_COLUMNS, feature_frame, student_records
from storage import DeleteSelection, ImportConflict, StudentStore
from student_schema import Department, RiskZone, Student, StudentFeatures, risk_zone


MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_ROWS = 50_000
SemesterFilter = Annotated[Literal["all", "1", "2", "3", "4"] | None, Query()]
DepartmentFilter = Annotated[Department | Literal["all"] | None, Query()]


class RiskScore(BaseModel):
    risk_zone: RiskZone
    risk_percent: float = Field(ge=0, le=100)


class RiskFactor(BaseModel):
    feature: str
    effect_pp: float


class PredictionInput(StudentFeatures):
    Student_ID: str | None = Field(default=None, min_length=1, max_length=100)


class Prediction(RiskScore):
    dropout_probability: float = Field(ge=0, le=1)
    dropout_predicted: bool
    risk_factors: list[RiskFactor]


class ScoredStudent(Student, RiskScore):
    pass


class StudentPage(BaseModel):
    total: int
    students: list[ScoredStudent]


class DepartmentSummary(BaseModel):
    department: Department
    total: int
    at_risk: int


class DashboardIndicators(BaseModel):
    average_stress_index: float | None
    average_attendance_rate: float | None
    average_semester_gpa: float | None
    average_cgpa: float | None
    average_assignment_delay_days: float | None
    average_study_hours_per_day: float | None
    part_time_job_percent: float | None


class Dashboard(BaseModel):
    total_students: int
    normal_students: int
    risk_students: int
    critical_students: int
    indicators: DashboardIndicators
    departments: list[DepartmentSummary]


class DatasetImport(BaseModel):
    id: int
    filename: str
    imported_at: str
    rows_total: int
    rows_inserted: int
    rows_updated: int


class ImportPage(BaseModel):
    total: int
    imports: list[DatasetImport]


class ImportResult(BaseModel):
    imported: int


class DeleteResult(BaseModel):
    deleted: int


ImportKey = Annotated[str | None, Header(alias="Idempotency-Key", min_length=1, max_length=128)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    model_path = Path(os.environ.get("MODEL_PATH", "artifacts/model_v3.joblib"))
    if not model_path.is_file():
        raise RuntimeError(f"Model missing at {model_path}. Run python train.py first.")
    bundle = joblib.load(model_path)
    app.state.model = bundle["model"]
    app.state.reference = bundle["reference"]
    app.state.students = StudentStore(Path(os.environ.get("STUDENT_DB_PATH", "artifacts/students.sqlite3")))
    app.state.students.initialize(Path(os.environ.get("STUDENT_SEED_PATH", DEFAULT_DATA)))
    yield


app = FastAPI(title="Student Dropout Demo API", version="0.2.0", lifespan=lifespan)

cors_origins = [
    origin.strip()
    for origin in os.environ.get(
        "CORS_ORIGINS", "http://localhost:8081,http://127.0.0.1:9000",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "Idempotency-Key"],
    expose_headers=["Location"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/predict")
def predict_query(student: Annotated[StudentFeatures, Query()], request: Request) -> Prediction:
    return predict_student(student, request)


@app.post("/predict")
def predict(student: PredictionInput, request: Request) -> Prediction:
    return predict_student(student, request)


def predict_student(student: StudentFeatures, request: Request) -> Prediction:
    state = request.app.state
    observed = feature_frame(pd.DataFrame([student.model_dump(mode="json")]))
    scenarios = [observed.iloc[0].to_dict()]
    for column, reference in state.reference.items():
        scenarios.append({**scenarios[0], column: reference})
    probabilities = state.model.predict_proba(pd.DataFrame(scenarios))[:, 1]
    probability = float(probabilities[0])
    zone = risk_zone(probability)
    factors = sorted(
        [RiskFactor(feature=column, effect_pp=round(100 * (probability - float(alternative)), 3))
         for column, alternative in zip(state.reference, probabilities[1:])],
        key=lambda factor: factor.effect_pp,
        reverse=True,
    )
    return Prediction(
        risk_zone=zone,
        risk_percent=probability * 100,
        dropout_probability=probability,
        dropout_predicted=zone != RiskZone.normal,
        risk_factors=[factor for factor in factors if factor.effect_pp > 0][:3],
    )


def cohort_filters(semester: str | None, department: Department | Literal["all"] | None):
    return (
        int(semester) if semester not in (None, "all") else None,
        department if isinstance(department, Department) else None,
    )


def score_students(request: Request, students: list[Student]):
    data = pd.DataFrame([student.model_dump(mode="json") for student in students], columns=STUDENT_COLUMNS)
    model = request.app.state.model
    data["probability"] = model.predict_proba(feature_frame(data))[:, 1] if students else []
    data["risk_zone"] = data["probability"].map(risk_zone)
    return data


@app.get("/dashboard", response_model=Dashboard)
def dashboard(request: Request, semester: SemesterFilter = None, department: DepartmentFilter = None):
    students, indicators = request.app.state.students.dashboard_data(*cohort_filters(semester, department))
    data = score_students(request, students)
    counts = data["risk_zone"].value_counts()
    cohorts = [
        {
            "department": name,
            "total": len(group),
            "at_risk": int(group["risk_zone"].ne(RiskZone.normal).sum()),
        }
        for name, group in data.groupby("Department", sort=True)
    ]
    return {
        "total_students": len(data),
        "normal_students": int(counts.get(RiskZone.normal, 0)),
        "risk_students": int(counts.get(RiskZone.risk, 0)),
        "critical_students": int(counts.get(RiskZone.critical, 0)),
        "indicators": indicators,
        "departments": cohorts,
    }


def student_page(data: pd.DataFrame, offset: int, limit: int) -> StudentPage:
    rows = data.sort_values(["probability", "Student_ID"], ascending=[False, True])
    rows = rows.iloc[offset:offset + limit]
    return StudentPage(total=len(data), students=[
        ScoredStudent(
            **{column: None if pd.isna(row[column]) else row[column] for column in STUDENT_COLUMNS},
            risk_zone=row["risk_zone"], risk_percent=100 * row["probability"],
        )
        for row in rows.to_dict("records")
    ])


@app.get("/students")
def students(
    request: Request, semester: SemesterFilter = None, department: DepartmentFilter = None,
    zone: RiskZone | Literal["all"] = "all", offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
) -> StudentPage:
    rows = request.app.state.students.list_students(*cohort_filters(semester, department))
    data = score_students(request, rows)
    if zone != "all":
        data = data[data["risk_zone"].eq(zone)]
    return student_page(data, offset, limit)


@app.get("/risks")
def risks(
    request: Request, semester: SemesterFilter = None, department: DepartmentFilter = None,
    offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=1000),
) -> StudentPage:
    rows = request.app.state.students.list_students(*cohort_filters(semester, department))
    data = score_students(request, rows)
    return student_page(data[data["risk_zone"].ne(RiskZone.normal)], offset, limit)


@app.delete("/students/{student_id:path}", status_code=204)
def delete_student(student_id: str, request: Request):
    delete_from_store(request, "student_id", student_id)
    return Response(status_code=204)


@app.post("/students/delete", response_model=DeleteResult)
def delete_students(selection: DeleteSelection, request: Request):
    selectors = [
        ("student_id", selection.Student_ID),
        ("department", selection.Department),
        ("semester", selection.Semester),
    ]
    specified = [(column, value) for column, value in selectors if value is not None]
    if len(specified) != 1:
        raise HTTPException(422, "Specify exactly one of Student_ID, Department, Semester.")
    column, value = specified[0]
    return {"deleted": delete_from_store(request, column, value)}


def delete_from_store(
    request: Request, column: Literal["student_id", "department", "semester"], value: str | int,
) -> int:
    deleted = request.app.state.students.delete(column, value)
    if column == "student_id" and deleted == 0:
        raise HTTPException(404, "Student not found.")
    return deleted


@app.get("/datasets/imports", response_model=ImportPage)
def dataset_imports(request: Request, offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=1000)):
    return request.app.state.students.list_imports(offset, limit)


@app.get("/datasets/imports/{import_id}", response_model=DatasetImport)
def dataset_import(import_id: int, request: Request):
    record = request.app.state.students.get_import(import_id)
    if record is None:
        raise HTTPException(404, "Import not found.")
    return record


@app.post("/datasets/imports", response_model=DatasetImport, status_code=201,
          responses={200: {"model": DatasetImport}})
def create_dataset_import(
    request: Request, response: Response, file: Annotated[UploadFile, File()], key: ImportKey = None,
):
    record, created = save_dataset_import(request, file, key)
    response.headers["Location"] = str(request.url_for("dataset_import", import_id=record["id"]).path)
    if not created:
        response.status_code = 200
    return record


@app.post("/datasets/import", response_model=ImportResult)
def import_dataset(request: Request, file: Annotated[UploadFile, File()], key: ImportKey = None):
    record, _ = save_dataset_import(request, file, key)
    return {"imported": record["rows_total"]}


def save_dataset_import(request: Request, file: UploadFile, key: str | None):
    filename = Path((file.filename or "").replace("\\", "/")).name
    suffix = Path(filename).suffix.lower()
    if suffix not in {".csv", ".xlsx"}:
        raise HTTPException(415, "Upload a .csv or .xlsx file.")
    contents = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Maximum upload size is 10 MiB.")
    stream = BytesIO(contents)
    try:
        if suffix == ".xlsx":
            with ZipFile(stream) as archive:
                if sum(member.file_size for member in archive.infolist()) > 60 * 1024 * 1024:
                    raise HTTPException(413, "Workbook is too large when decompressed.")
            frame = pd.read_excel(stream, engine="openpyxl", dtype={"Student_ID": str}, nrows=MAX_ROWS + 1)
        else:
            frame = pd.read_csv(stream, dtype={"Student_ID": str}, nrows=MAX_ROWS + 1)
        if len(frame) > MAX_ROWS:
            raise HTTPException(413, "Maximum import size is 50,000 rows.")
        records = student_records(frame, generate_ids=True)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except (BadZipFile, KeyError, OSError, SyntaxError) as exc:
        raise HTTPException(422, "Could not read the spreadsheet.") from exc
    retry = None
    if key is not None:
        fingerprint = sha256(filename.encode("utf-8") + b"\0" + contents).hexdigest()
        retry = (key, fingerprint)
    try:
        return request.app.state.students.import_students(filename, records, retry)
    except ImportConflict as exc:
        raise HTTPException(409, "Idempotency-Key already used for a different file.") from exc
