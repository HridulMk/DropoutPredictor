from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models import RiskRecord, Student
from django.db.models import Count


@api_view(["GET"])
def dashboard_stats(request):
    """
    Returns aggregated dashboard statistics for a given dataset `set_id`.

    Response shape:
      {
        "set_id": <int>,
        "genderRatio": [{"gender": <str>, "total": <int>}, ...],
        "riskDistribution": [{"risk_level": <str>, "total": <int>}, ...],
        "issueCounts": {"academic": <int>, "attendance": <int>, "financial": <int>},
        "subjectIssues": [{"failed_subject": <str>, "total": <int>}, ...]
      }

    If no records exist for the given set_id the endpoint returns zeroed/empty stats (200).
    """

    set_id = request.GET.get("set_id")
    if not set_id:
        return Response({"error": "set_id is required"}, status=400)

    try:
        set_id_int = int(set_id)
    except (TypeError, ValueError):
        return Response({"error": "set_id must be an integer"}, status=400)

    # Filter records by dataset set
    risk_qs = RiskRecord.objects.filter(dataset_set__set_id=set_id_int)

    # If no records, return empty/zeroed stats so frontend can render gracefully
    if not risk_qs.exists():
        return Response({
            "set_id": set_id_int,
            "genderRatio": [],
            "riskDistribution": [],
            "issueCounts": {"academic": 0, "attendance": 0, "financial": 0},
            "subjectIssues": [],
        })

    # ---------- Gender Ratio + Risk Breakdown ----------
    # We'll compute per-gender counts broken down by risk_level so frontend
    # can show dropout percentage (e.g. high-risk percent) per gender.
    genders = ["Male", "Female", "Other", "Unknown"]
    # Initialize stats map
    gender_stats = {g: {"total": 0, "High": 0, "Medium": 0, "Low": 0} for g in genders}

    # Aggregate RiskRecord counts by student.gender and risk_level
    agg_qs = (
        risk_qs
        .values("student__gender", "risk_level")
        .annotate(total=Count("id"))
    )

    def _norm_gender_key(val):
        k = (val or "").strip().lower()
        if k in ("m", "male", "man"):
            return "Male"
        if k in ("f", "female", "woman"):
            return "Female"
        if k in ("other", "non-binary", "nonbinary", "nb"):
            return "Other"
        return "Unknown"

    for row in agg_qs:
        raw_g = row.get("student__gender")
        rlevel = (row.get("risk_level") or "").title()
        cnt = int(row.get("total", 0) or 0)
        gkey = _norm_gender_key(raw_g)
        if rlevel not in ("High", "Medium", "Low"):
            # treat unknown risk levels as Low fallback
            rlevel = "Low"
        gender_stats[gkey][rlevel] += cnt
        gender_stats[gkey]["total"] += cnt

    # Build response list with percentages
    gender_counts = []
    for g in genders:
        stats = gender_stats[g]
        total = stats.get("total", 0)
        high = stats.get("High", 0)
        medium = stats.get("Medium", 0)
        low = stats.get("Low", 0)
        high_pct = round((high / total * 100), 2) if total > 0 else 0.0
        gender_counts.append({
            "gender": g,
            "total": total,
            "high": high,
            "medium": medium,
            "low": low,
            "high_percent": high_pct,
        })

    # ---------- Risk Distribution ----------
    risk_counts_qs = (
        risk_qs
        .values("risk_level")
        .annotate(total=Count("id"))
    )

    # ---------- Common Issues ----------
    academic_count = risk_qs.exclude(academic_issues__isnull=True).exclude(academic_issues__exact="").count()
    attendance_count = risk_qs.exclude(attendance_issue__isnull=True).exclude(attendance_issue__exact="").count()
    financial_count = risk_qs.exclude(financial_issue__isnull=True).exclude(financial_issue__exact="").count()

    # ---------- Subjects with Most Failures (exclude null/empty) ----------
    subjects_qs = (
        risk_qs
        .exclude(failed_subject__isnull=True)
        .exclude(failed_subject__exact="")
        .values("failed_subject")
        .annotate(total=Count("failed_subject"))
        .order_by("-total")
    )

    return Response({
        "set_id": set_id_int,
        "genderRatio": gender_counts,
        "riskDistribution": list(risk_counts_qs),
        "issueCounts": {
            "academic": academic_count,
            "attendance": attendance_count,
            "financial": financial_count,
        },
        "subjectIssues": list(subjects_qs),
    })
