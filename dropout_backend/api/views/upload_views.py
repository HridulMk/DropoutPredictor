# api/views/upload_views.py
from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from ..models import DatasetSet
from .risk_views import evaluate_risk     # <-- IMPORTANT
import pandas as pd
from django.shortcuts import get_object_or_404
import math


# ==========================================================
# REQUIRED COLUMNS
# ==========================================================
REQUIRED_ATTENDANCE_COLS = ["studentid", "name", "department", "year", "phone", "attendance"]
REQUIRED_FEES_COLS = ["studentid", "total_fees", "fees_paid"]
REQUIRED_MARKS_COLS = [
    "studentid", "subject", "latest_marks", "max_marks",
    "attempt_no", "total_attempts", "pass_mark", "status"
]


# ==========================================================
# NORMALIZE COLUMNS
# ==========================================================
def _normalize_columns_df(df):
    df2 = df.copy()
    df2.columns = [c.strip().lower() for c in df2.columns]
    mapping = dict(zip(df2.columns, df.columns))
    return df2, mapping


# ==========================================================
# UPLOAD + CLEAN + MERGE + PREPARE FOR RISK ENGINE
# ==========================================================
@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
@permission_classes([IsAuthenticated])
def upload_files(request):

    attendance = request.FILES.get("attendance")
    marks = request.FILES.get("marks")
    fees = request.FILES.get("fees")

    if not attendance or not marks or not fees:
        return Response({"error": "attendance, marks and fees files are required"}, status=400)

    dataset_set = DatasetSet.objects.create()
    dataset_set.attendance = attendance
    dataset_set.marks = marks
    dataset_set.fees = fees
    dataset_set.save()

    # Read CSVs
    try:
        att = pd.read_csv(dataset_set.attendance.path)
        mk = pd.read_csv(dataset_set.marks.path)
        fe = pd.read_csv(dataset_set.fees.path)
    except Exception as e:
        return Response({"error": f"CSV read error: {str(e)}"}, status=400)

    # Normalize
    att2, _ = _normalize_columns_df(att)
    mk2, _ = _normalize_columns_df(mk)
    fe2, _ = _normalize_columns_df(fe)

    # Enforce presence of a `gender` column in the attendance CSV.
    # This prevents creating Student rows with Unknown gender and ensures
    # the dashboard and analytics have accurate gender breakdowns.
    if "gender" not in att2.columns:
        return Response({
            "error": (
                "Attendance CSV must include a 'Gender' column. "
                "Accepted values: Male/Female/Other (or M/F). "
                "Please add the column and re-upload."
            )
        }, status=400)

    # Normalize common gender tokens for consistency.
    def _normalize_gender_val(v):
        try:
            s = str(v).strip().lower()
        except Exception:
            return "Unknown"
        if s in ("m", "male", "man"):
            return "Male"
        if s in ("f", "female", "woman"):
            return "Female"
        if s in ("other", "non-binary", "nonbinary", "nb"):
            return "Other"
        if s == "":
            return "Unknown"
        return s.title()

    att2["gender"] = att2["gender"].apply(_normalize_gender_val)

    # Validate required columns
    for col in REQUIRED_ATTENDANCE_COLS:
        if col not in att2.columns:
            return Response({"error": f"Attendance file missing column: {col}"}, status=400)

    for col in REQUIRED_FEES_COLS:
        if col not in fe2.columns:
            return Response({"error": f"Fees file missing column: {col}"}, status=400)

    for col in REQUIRED_MARKS_COLS:
        if col not in mk2.columns:
            return Response({"error": f"Marks file missing column: {col}"}, status=400)

    # Convert numeric fields
    num_cols = ["latest_marks", "max_marks", "attempt_no", "total_attempts", "pass_mark"]
    for c in num_cols:
        mk2[c] = pd.to_numeric(mk2[c], errors="coerce").fillna(0)

    mk2["subject"] = mk2["subject"].astype(str).str.strip()
    mk2["status"] = mk2["status"].astype(str).str.lower().str.strip()

    # Identify weak subjects
    mk2["is_failed_mark"] = mk2["latest_marks"] < mk2["pass_mark"]
    mk2["is_failed_status"] = mk2["status"] != "pass"
    mk2["is_attempt_issue"] = mk2["total_attempts"] >= 1
    mk2["is_weak_subject"] = mk2[["is_failed_mark", "is_failed_status", "is_attempt_issue"]].any(axis=1)

    # Aggregate per student
    marks_summary = mk2.groupby("studentid").agg(
        avg_marks=("latest_marks", "mean"),
        worst_marks=("latest_marks", "min"),
        total_supply_attempts=("total_attempts", "sum"),
        subjects_count=("subject", "nunique")
    ).reset_index()

    # Weak subject list
    weak_subjects = (
        mk2[mk2["is_weak_subject"]]
        .groupby("studentid")
        .apply(lambda g: list(
            g[["subject", "latest_marks", "pass_mark", "total_attempts", "status"]].to_dict("records")
        ))
        .reset_index().rename(columns={0: "weak_subjects"})
    )

    # Subject attempts dict
    attempts_detail = (
        mk2.groupby("studentid")
        .apply(lambda g: {row["subject"]: int(row["total_attempts"]) for _, row in g.iterrows()})
        .reset_index().rename(columns={0: "subject_attempts"})
    )

    # Merge all
    merged = (
        att2
        .merge(marks_summary, on="studentid", how="left")
        .merge(fe2, on="studentid", how="left")
        .merge(weak_subjects, on="studentid", how="left")
        .merge(attempts_detail, on="studentid", how="left")
    )

    # Fill missing
    merged["weak_subjects"] = merged["weak_subjects"].apply(lambda x: x if isinstance(x, list) else [])
    merged["subject_attempts"] = merged["subject_attempts"].apply(lambda x: x if isinstance(x, dict) else {})
    merged["avg_marks"] = merged["avg_marks"].fillna(0)
    merged["worst_marks"] = merged["worst_marks"].fillna(0)
    merged["total_supply_attempts"] = merged["total_supply_attempts"].fillna(0)

    # Send to risk engine
    results = evaluate_risk(merged, dataset_set)

    return Response({
        "message": "Files uploaded & processed successfully.",
        "set_id": dataset_set.set_id,
        "students_at_risk": results
    })


# ==========================================================
# FULL MERGED DATASET VIEW
# ==========================================================
@api_view(["GET"])
def full_dataset(request):
    set_id = request.GET.get("set_id")
    if not set_id:
        return Response({"error": "set_id is required"}, status=400)

    ds = get_object_or_404(DatasetSet, set_id=set_id)

    try:
        att = pd.read_csv(ds.attendance.path)
        mk = pd.read_csv(ds.marks.path)
        fe = pd.read_csv(ds.fees.path)
    except Exception as e:
        return Response({"error": f"Read error: {str(e)}"}, status=400)

    att2, _ = _normalize_columns_df(att)
    mk2, _ = _normalize_columns_df(mk)
    fe2, _ = _normalize_columns_df(fe)

    merged = att2.merge(mk2, on="studentid", how="left").merge(fe2, on="studentid", how="left")

    # Pagination
    page = int(request.GET.get("page", 1))
    per = int(request.GET.get("per_page", 50))

    total = len(merged)
    start = (page - 1) * per
    end = start + per

    slice_df = merged.iloc[start:end]

    return Response({
        "set_id": ds.set_id,
        "total_rows": total,
        "page": page,
        "per_page": per,
        "rows": slice_df.to_dict(orient="records"),
        "columns": list(merged.columns),
    })

# ==========================================================
# DATASET UPLOAD HISTORY
# ==========================================================
@api_view(["GET"])
def dataset_history(request):
    from ..models import DatasetSet

    sets = DatasetSet.objects.all().order_by("-uploaded_at")

    data = []
    for s in sets:
        data.append({
            "set_id": s.set_id,
            "uploaded_at": s.uploaded_at,
            "attendance": s.attendance.url,
            "marks": s.marks.url,
            "fees": s.fees.url,
        })

    return Response(data)
