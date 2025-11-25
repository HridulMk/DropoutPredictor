# api/views/risk_views.py

from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models import Student, RiskRecord


# ==========================================================
# RISK EVALUATION ENGINE
# ==========================================================
def evaluate_risk(df, dataset_set):
    results = []

    for _, row in df.iterrows():

        avg_marks = float(row.get("avg_marks", 0))
        total_supply = int(row.get("total_supply_attempts", 0))
        weak_subs = row.get("weak_subjects", [])

        # ------------------------------------------------------
        # Detect failed subjects
        # ------------------------------------------------------
        failed_subjects = []
        high_attempt_subjects = []

        for s in weak_subs:
            sub = s.get("subject")
            latest = s.get("latest_marks", 0)
            pass_mark = s.get("pass_mark", 0)
            attempts = int(s.get("total_attempts", 0))
            status = s.get("status", "").lower()

            # fail by marks or status
            if latest < pass_mark or status != "pass":
                failed_subjects.append(sub)

            # subject with >=3 attempts
            if attempts >= 3:
                high_attempt_subjects.append(sub)

        # ------------------------------------------------------
        # Attendance evaluation
        # ------------------------------------------------------
        attendance_val = float(row.get("attendance", 0))
        attendance_issue = ""
        if attendance_val < 75:
            attendance_issue = f"Low attendance ({attendance_val}%)"

        # ------------------------------------------------------
        # Fee evaluation
        # ------------------------------------------------------
        financial_issue = ""
        total_fees = float(row.get("total_fees", 0))
        fees_paid = float(row.get("fees_paid", 0))

        pending_pct = ((total_fees - fees_paid) / total_fees * 100) if total_fees else 0

        if pending_pct > 50:
            financial_issue = f"High fees pending ({pending_pct:.1f}%)"
        elif pending_pct > 0:
            financial_issue = f"Pending fees ({pending_pct:.1f}%)"

        # ------------------------------------------------------
        # RISK LEVEL LOGIC (UPDATED)
        # ------------------------------------------------------
        if (
            attendance_val < 30 or
            len(high_attempt_subjects) > 0 or
            pending_pct > 50
        ):
            risk = "High"

        elif (
            attendance_val < 75 or
            avg_marks < 60 or
            total_supply >= 1 or
            len(failed_subjects) > 0
        ):
            risk = "Medium"

        else:
            risk = "Low"

        # ------------------------------------------------------
        # Save Student if not exists
        # ------------------------------------------------------
        student_id = row.get("studentid")
        student_name = row.get("name") or f"SID_{student_id}"

        # Normalize incoming gender and ensure Student record has it set.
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

        incoming_gender = _normalize_gender_val(row.get("gender") or row.get("Gender"))

        student, created = Student.objects.get_or_create(
            student_id=student_id,
            defaults={
                "name": student_name,
                "department": row.get("department", ""),
                "year": row.get("year", ""),
                "phone": row.get("phone", ""),
                "gender": incoming_gender,
            }
        )

        # If student existed but gender was missing/unknown, update it from incoming data
        try:
            if not created:
                current_gender = (student.gender or "").strip()
                if (current_gender == "" or current_gender.lower() == "unknown") and incoming_gender and incoming_gender.lower() != "unknown":
                    student.gender = incoming_gender
                    student.save(update_fields=["gender"])
        except Exception:
            # guard against unexpected DB errors - do not block processing
            pass

        failed_subject = failed_subjects[0] if failed_subjects else None

        # ------------------------------------------------------
        # Save risk record
        # ------------------------------------------------------
        RiskRecord.objects.create(
            dataset_set=dataset_set,
            student=student,
            risk_level=risk,
            academic_issues=", ".join(failed_subjects) if failed_subjects else "",
            attendance_issue=attendance_issue,
            financial_issue=financial_issue,
            failed_subject=failed_subject
        )

        # Prepare JSON response row
        results.append({
            "student_id": student.student_id,
            "name": student.name,
            "gender": student.gender,  # <-- ADDED
            "department": student.department,
            "year": student.year,
            "phone": student.phone,
            "risk": risk,
            "average_marks": avg_marks,
            "weak_subjects": weak_subs,
            "failed_subjects": failed_subjects,
            "high_attempt_subjects": high_attempt_subjects,
            "attendanceIssue": attendance_issue,
            "financialIssue": financial_issue
        })

    return results


# ==========================================================
# GET ALL RESULTS
# ==========================================================
@api_view(["GET"])
def risk_results(request):
    data = []
    for r in RiskRecord.objects.all():
        data.append({
            "set_id": r.dataset_set.set_id,
            "name": r.student.name,
            "gender": r.student.gender,       # <-- ADDED
            "department": r.student.department,
            "year": r.student.year,
            "phone": r.student.phone,
            "risk": r.risk_level,
            "academicIssues": r.academic_issues,
            "attendanceIssue": r.attendance_issue,
            "financialIssue": r.financial_issue,
            "failedSubject": r.failed_subject,
            "created_at": r.created_at
        })
    return Response(data)


# ==========================================================
# GET RESULTS BY SET
# ==========================================================
@api_view(["GET"])
def risk_results_by_set(request):
    set_id = request.GET.get("set_id")

    if not set_id:
        return Response({"error": "set_id required"}, status=400)

    records = RiskRecord.objects.filter(dataset_set__set_id=set_id)

    if not records.exists():
        return Response({"message": "No results found"}, status=404)

    data = []
    for r in records:
        data.append({
            "set_id": r.dataset_set.set_id,
            "name": r.student.name,
            "gender": r.student.gender,       # <-- ADDED
            "department": r.student.department,
            "year": r.student.year,
            "phone": r.student.phone,
            "risk": r.risk_level,
            "academicIssues": r.academic_issues,
            "attendanceIssue": r.attendance_issue,
            "financialIssue": r.financial_issue,
            "failedSubject": r.failed_subject,
            "created_at": r.created_at
        })

    return Response(data)
