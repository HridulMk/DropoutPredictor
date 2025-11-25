# api/views.py
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response

from .models import DatasetSet, Student, RiskRecord
import pandas as pd
from django.shortcuts import get_object_or_404
import math

# ==========================================================
# REQUIRED COLUMNS FOR VALIDATION (case-insensitive)
# ==========================================================
REQUIRED_ATTENDANCE_COLS = ["StudentID", "Name", "Department", "Year", "Phone", "Attendance"]
REQUIRED_FEES_COLS = ["StudentID", "Total_Fees", "Fees_Paid"]
# Long-format marks table (one row per student-subject)
REQUIRED_MARKS_COLS = [
    "StudentID", "subject", "latest_marks", "max_marks",
    "attempt_no", "total_attempts", "pass_mark", "status"
]


# ==========================================================
# UTILS
# ==========================================================
def _normalize_columns_df(df):
    """
    Trim column names and return (df2, mapping)
    mapping: lowercase_name -> ORIGINAL_column_name
    """
    df2 = df.copy()
    mapping = {}
    for c in list(df2.columns):
        normalized = c.strip()
        mapping[normalized.lower()] = c
        if normalized != c:
            df2.rename(columns={c: normalized}, inplace=True)
    return df2, mapping


# ==========================================================
# FILE UPLOAD + RISK PROCESSING
# ==========================================================
@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def upload_files(request):
    """
    Accept multipart uploads:
      - attendance  (StudentID, Name, Department, Year, Phone, Attendance, ...)
      - marks       (StudentID, subject, latest_marks, max_marks, attempt_no, total_attempts, pass_mark, status)
      - fees        (StudentID, Total_Fees, Fees_Paid, ...)
    """
    attendance = request.FILES.get("attendance")
    marks = request.FILES.get("marks")
    fees = request.FILES.get("fees")

    if not attendance or not marks or not fees:
        return Response({"error": "All 3 files (attendance, marks, fees) are required"}, status=400)

    # Create dataset record (generates set_id)
    dataset_set = DatasetSet.objects.create()
    dataset_set.attendance = attendance
    dataset_set.marks = marks
    dataset_set.fees = fees
    dataset_set.save()

    # --------------------------
    # LOAD CSV FILES
    # --------------------------
    try:
        att = pd.read_csv(dataset_set.attendance.path)
        mk = pd.read_csv(dataset_set.marks.path)
        fe = pd.read_csv(dataset_set.fees.path)
    except Exception as e:
        return Response({"error": f"Error reading uploaded CSVs: {str(e)}"}, status=400)

    # --------------------------
    # NORMALIZE + VALIDATE ATTENDANCE
    # --------------------------
    att2, att_map = _normalize_columns_df(att)
    missing = [c for c in REQUIRED_ATTENDANCE_COLS if c.lower() not in att_map]
    if missing:
        return Response({"error": f"Attendance CSV: Missing required columns: {', '.join(missing)}"}, status=400)

    # --------------------------
    # NORMALIZE + VALIDATE FEES
    # --------------------------
    fe2, fe_map = _normalize_columns_df(fe)
    missing = [c for c in REQUIRED_FEES_COLS if c.lower() not in fe_map]
    if missing:
        return Response({"error": f"Fees CSV: Missing required columns: {', '.join(missing)}"}, status=400)

    # --------------------------
    # NORMALIZE + VALIDATE MARKS
    # --------------------------
    mk2, mk_map = _normalize_columns_df(mk)
    missing = [c for c in REQUIRED_MARKS_COLS if c.lower() not in mk_map]
    if missing:
        return Response({"error": f"Marks CSV: Missing required columns: {', '.join(missing)}"}, status=400)

    # Ensure StudentID present in all three (case-insensitive)
    att_id_col = att_map.get("studentid")
    fe_id_col = fe_map.get("studentid")
    mk_sid_col = mk_map.get("studentid")

    if not att_id_col or not fe_id_col or not mk_sid_col:
        return Response({"error": "All CSVs must contain StudentID column"}, status=400)

    # --------------------------
    # STANDARDIZE COLUMN NAMES
    # --------------------------
    # attendance & fees: convert original names to lowercase
    att_proc = att2.rename(columns={v: k.lower() for k, v in att_map.items()})
    fe_proc = fe2.rename(columns={v: k.lower() for k, v in fe_map.items()})

    # marks: convert original names to lowercase
    mk_proc = mk2.rename(columns={v: k.lower() for k, v in mk_map.items()})

    # Explicitly rename StudentID to studentid (in all three)
    att_proc = att_proc.rename(columns={att_id_col: "studentid"})
    fe_proc = fe_proc.rename(columns={fe_id_col: "studentid"})
    mk_proc = mk_proc.rename(columns={mk_sid_col: "studentid"})

    # --------------------------
    # CLEAN / TYPECAST MARKS
    # --------------------------
    numeric_cols = ["latest_marks", "max_marks", "attempt_no", "total_attempts", "pass_mark"]
    for c in numeric_cols:
        if c in mk_proc.columns:
            mk_proc[c] = pd.to_numeric(mk_proc[c], errors="coerce").fillna(0)

    mk_proc["subject"] = mk_proc["subject"].astype(str).str.strip()
    mk_proc["status"] = mk_proc["status"].astype(str).str.strip().str.lower()

    # Weak subject flags
    mk_proc["is_failed_by_marks"] = mk_proc.apply(
        lambda r: r.get("latest_marks", 0) < r.get("pass_mark", 0), axis=1
    )
    mk_proc["is_failed_status"] = mk_proc["status"].apply(lambda s: s != "" and s != "pass")
    mk_proc["is_high_attempts"] = mk_proc["total_attempts"].fillna(0).astype(int) >= 1
    mk_proc["is_weak_subject"] = mk_proc[["is_failed_by_marks", "is_failed_status", "is_high_attempts"]].any(axis=1)

    # Per-student aggregates
    marks_summary = mk_proc.groupby("studentid").agg(
        avg_marks=("latest_marks", "mean"),
        worst_marks=("latest_marks", "min"),
        subjects_count=("subject", "nunique"),
        total_supply_attempts=("total_attempts", "sum"),
    ).reset_index()

    # Weak subject list per student
    weak_subjects = (
        mk_proc[mk_proc["is_weak_subject"]]
        .groupby("studentid")
        .apply(lambda g: list(g[["subject", "latest_marks", "pass_mark", "total_attempts", "status"]].to_dict("records")))
        .reset_index()
        .rename(columns={0: "weak_subjects"})
    )

    # Subject -> attempts dict per student
    attempts_detail = (
        mk_proc.groupby("studentid")
        .apply(lambda g: {row["subject"]: int(row.get("total_attempts", 0)) for _, row in g.iterrows()})
        .reset_index()
        .rename(columns={0: "subject_attempts"})
    )

    # --------------------------
    # MERGE ATTENDANCE + MARKS + FEES
    # --------------------------
    merged = att_proc.merge(marks_summary, on="studentid", how="left")
    merged = merged.merge(fe_proc, on="studentid", how="left")
    merged = merged.merge(weak_subjects, on="studentid", how="left")
    merged = merged.merge(attempts_detail, on="studentid", how="left")

    # Fill defaults
    merged["avg_marks"] = merged["avg_marks"].fillna(0).astype(float)
    merged["worst_marks"] = merged["worst_marks"].fillna(0).astype(float)
    merged["total_supply_attempts"] = merged["total_supply_attempts"].fillna(0).astype(int)
    merged["weak_subjects"] = merged["weak_subjects"].apply(lambda x: x if isinstance(x, list) else [])
    merged["subject_attempts"] = merged["subject_attempts"].apply(lambda x: x if isinstance(x, dict) else {})

    # --------------------------
    # EVALUATE RISK & SAVE RECORDS
    # --------------------------
    results = evaluate_risk(merged, dataset_set)

    return Response({
        "message": "Files uploaded and processed successfully.",
        "set_id": dataset_set.set_id,
        "students_at_risk": results,
    })


# ==========================================================
# RISK EVALUATION LOGIC
# ==========================================================
def evaluate_risk(df, dataset_set):
    results = []

    for _, row in df.iterrows():
        # row: studentid, name, department, year, phone, attendance, avg_marks, worst_marks,
        # total_supply_attempts, weak_subjects (list), subject_attempts (dict), total_fees, fees_paid

        # ----- Academic Risk -----
        avg_marks = float(row.get("avg_marks", 0) or 0)
        worst_marks = float(row.get("worst_marks", 0) or 0)
        academic_reasons = []

        weak_subs = row.get("weak_subjects", [])
        failed_subject_names = []
        critical_subjects = []

        for s in weak_subs:
            subj_name = s.get("subject")
            lm = s.get("latest_marks", 0)
            pm = s.get("pass_mark", 0)
            attempts = int(s.get("total_attempts", 0) or 0)
            status = str(s.get("status") or "").lower()

            if lm < pm or status != "pass":
                failed_subject_names.append(subj_name)

            if attempts >= 2 or status != "pass" or lm < pm:
                critical_subjects.append({
                    "subject": subj_name,
                    "latest_marks": lm,
                    "pass_mark": pm,
                    "attempts": attempts,
                    "status": status,
                })

        if avg_marks < 40:
            academic_reasons.append(f"Low average marks ({avg_marks:.1f}%)")

        if critical_subjects:
            subj_list = ", ".join([s["subject"] for s in critical_subjects])
            academic_reasons.append(f"Issues in subjects: {subj_list}")

        total_supply = int(row.get("total_supply_attempts", 0) or 0)
        if total_supply >= 2:
            academic_reasons.append(f"High total supply attempts ({total_supply})")

        # ----- Attendance Risk -----
        attendance_issue = ""
        attendance_val = None
        if "attendance" in row.index:
            try:
                attendance_val = float(row.get("attendance") or 0)
            except Exception:
                attendance_val = 0.0
            if attendance_val < 75:
                attendance_issue = f"Low attendance ({attendance_val:.1f}%)"

        # ----- Financial Risk -----
        financial_issue = ""
        pending_pct = 0.0
        if "total_fees" in row.index and "fees_paid" in row.index:
            try:
                total_fees = float(row.get("total_fees") or 0)
                fees_paid = float(row.get("fees_paid") or 0)
                if total_fees > 0:
                    pending_pct = ((total_fees - fees_paid) / total_fees) * 100
                    if pending_pct > 40:
                        financial_issue = f"High fees pending ({pending_pct:.1f}%)"
            except Exception:
                pending_pct = 0.0

        # ----- Determine Risk Level -----
        risk = "Low"
        if avg_marks < 40 or (attendance_val is not None and attendance_val < 75) or pending_pct > 40:
            risk = "High"
        elif avg_marks < 60 or pending_pct > 20 or total_supply >= 1 or len(critical_subjects) > 0:
            risk = "Medium"

        # ----- Save Student -----
        student_id = row.get("studentid") or row.get("StudentID")
        name = row.get("name") if "name" in row.index else row.get("Name") if "Name" in row.index else f"SID_{student_id}"

        student, _ = Student.objects.get_or_create(
            student_id=student_id,
            defaults={
                "name": name,
                "department": row.get("department") or row.get("Department") or "",
                "year": row.get("year") or row.get("Year") or "",
                "phone": row.get("phone") or row.get("Phone") or "",
            },
        )

        failed_sub = failed_subject_names[0] if failed_subject_names else None

        RiskRecord.objects.create(
            dataset_set=dataset_set,
            student=student,
            risk_level=risk,
            academic_issues=", ".join(academic_reasons),
            attendance_issue=attendance_issue,
            financial_issue=financial_issue,
            failed_subject=failed_sub,
        )

        results.append({
            "student_id": student_id,
            "name": student.name,
            "department": student.department,
            "year": student.year,
            "phone": student.phone,
            "risk": risk,
            "average_marks": round(avg_marks, 2),
            "worst_marks": round(worst_marks, 2),
            "total_supply_attempts": total_supply,
            "weak_subjects": weak_subs,
            "subject_attempts": row.get("subject_attempts", {}),
            "academicIssues": academic_reasons,
            "failedSubject": failed_sub,
            "attendanceIssue": attendance_issue,
            "financialIssue": financial_issue,
        })

    return results


# ==========================================================
# GET ALL RESULTS (ALL SETS)
# ==========================================================
@api_view(["GET"])
def risk_results(request):
    data = []

    for record in RiskRecord.objects.all():
        data.append({
            "set_id": record.dataset_set.set_id,
            "name": record.student.name,
            "department": record.student.department,
            "year": record.student.year,
            "phone": record.student.phone,
            "risk": record.risk_level,
            "academicIssues": record.academic_issues,
            "attendanceIssue": record.attendance_issue,
            "financialIssue": record.financial_issue,
            "failedSubject": record.failed_subject,
            "created_at": record.created_at,
        })

    return Response(data)


# ==========================================================
# GET RESULTS FOR SPECIFIC SET
# ==========================================================
@api_view(["GET"])
def risk_results_by_set(request):
    set_id = request.GET.get("set_id")

    if not set_id:
        return Response({"error": "set_id parameter is required"}, status=400)

    records = RiskRecord.objects.filter(dataset_set__set_id=set_id)

    if not records.exists():
        return Response({"message": f"No results found for set_id {set_id}"}, status=404)

    data = []
    for record in records:
        data.append({
            "set_id": record.dataset_set.set_id,
            "name": record.student.name,
            "department": record.student.department,
            "year": record.student.year,
            "phone": record.student.phone,
            "risk": record.risk_level,
            "academicIssues": record.academic_issues,
            "attendanceIssue": record.attendance_issue,
            "financialIssue": record.financial_issue,
            "failedSubject": record.failed_subject,
            "created_at": record.created_at,
        })

    return Response(data)


# ==========================================================
# GET UPLOAD HISTORY
# ==========================================================
@api_view(["GET"])
def dataset_history(request):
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


# ==========================================================
# FULL DATASET (MERGED VIEW) – for debugging/inspection
# ==========================================================
@api_view(["GET"])
def full_dataset(request):
    """
    Returns merged dataset for a dataset set OR for three provided file paths.

    Query params:
      - set_id=<int>                      (preferred)
    OR
      - attendance_path=<path>
      - marks_path=<path>
      - fees_path=<path>

    Optional:
      - page (default 1)
      - per_page (default 50)
    """
    set_id = request.GET.get("set_id")
    attendance_path = request.GET.get("attendance_path")
    marks_path = request.GET.get("marks_path")
    fees_path = request.GET.get("fees_path")

    # Resolve paths
    try:
        if set_id:
            ds = get_object_or_404(DatasetSet, set_id=set_id)
            att_path = ds.attendance.path
            mk_path = ds.marks.path
            fe_path = ds.fees.path
        elif attendance_path and marks_path and fees_path:
            att_path = attendance_path
            mk_path = marks_path
            fe_path = fees_path
        else:
            return Response({"error": "Provide either set_id or attendance_path,marks_path,fees_path"}, status=400)
    except Exception as e:
        return Response({"error": f"Error locating files: {str(e)}"}, status=400)

    # Read CSVs
    try:
        att = pd.read_csv(att_path)
        mk = pd.read_csv(mk_path)
        fe = pd.read_csv(fe_path)
    except Exception as e:
        return Response({"error": f"Error reading CSVs: {str(e)}"}, status=400)

    # Basic StudentID presence check
    if not any(c.lower() == "studentid" for c in att.columns):
        return Response({"error": "attendance CSV missing required column StudentID"}, status=400)
    if not any(c.lower() == "studentid" for c in fe.columns):
        return Response({"error": "fees CSV missing required column StudentID"}, status=400)
    if not any(c.lower() == "studentid" for c in mk.columns):
        return Response({"error": "marks CSV missing required column StudentID"}, status=400)

    # Normalize columns
    att2, att_map = _normalize_columns_df(att)
    fe2, fe_map = _normalize_columns_df(fe)
    mk2, mk_map = _normalize_columns_df(mk)

    # Standardize IDs
    att_id_col = att_map.get("studentid")
    fe_id_col = fe_map.get("studentid")
    mk_id_col = mk_map.get("studentid")

    att2 = att2.rename(columns={att_id_col: "studentid"})
    fe2 = fe2.rename(columns={fe_id_col: "studentid"})
    mk2 = mk2.rename(columns={mk_id_col: "studentid"})

    # Lowercase names
    att2 = att2.rename(columns={v: k.lower() for k, v in att_map.items()})
    fe2 = fe2.rename(columns={v: k.lower() for k, v in fe_map.items()})
    mk2 = mk2.rename(columns={v: k.lower() for k, v in mk_map.items()})

    # Aggregate marks per student for summary view
    marks_summary = mk2.groupby("studentid").agg(
        avg_marks=("latest_marks", "mean"),
        subjects_count=("subject", "nunique"),
        total_supply_attempts=("total_attempts", "sum"),
    ).reset_index()

    try:
        merged = att2.merge(marks_summary, on="studentid", how="inner").merge(fe2, on="studentid", how="inner")
    except Exception as e:
        return Response({"error": f"Error merging CSVs: {str(e)}"}, status=400)

    # Pagination
    try:
        page = int(request.GET.get("page", "1"))
        per_page = int(request.GET.get("per_page", "50"))
    except ValueError:
        page = 1
        per_page = 50

    total = len(merged)
    if per_page <= 0:
        per_page = total
    total_pages = math.ceil(total / per_page) if per_page > 0 else 1

    start = (page - 1) * per_page
    end = start + per_page
    slice_df = merged.iloc[start:end]

    columns = list(merged.columns)
    rows = slice_df.to_dict(orient="records")

    return Response({
        "set_id": int(set_id) if set_id else None,
        "total_rows": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
        "columns": columns,
        "rows": rows,
    })
