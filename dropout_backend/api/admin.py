from django.contrib import admin, messages
from .models import DatasetSet, Student, RiskRecord, Profile
import pandas as pd

try:
	# reuse normalization helper from upload_views
	from .views.upload_views import _normalize_columns_df
except Exception:
	_normalize_columns_df = None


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


@admin.register(DatasetSet)
class DatasetSetAdmin(admin.ModelAdmin):
	list_display = ("set_id", "uploaded_at", "attendance", "marks", "fees")
	actions = ["backfill_genders"]

	def backfill_genders(self, request, queryset):
		"""Admin action: parse attendance CSVs for selected DatasetSets and update Student.gender."""
		total_updated = 0
		total_students = 0
		for ds in queryset:
			try:
				att = pd.read_csv(ds.attendance.path)
			except Exception as e:
				self.message_user(request, f"Could not read attendance for set {ds.set_id}: {e}", level=messages.ERROR)
				continue

			# normalize columns if helper available
			if _normalize_columns_df:
				att2, _ = _normalize_columns_df(att)
			else:
				att2 = att.copy()
				att2.columns = [c.strip().lower() for c in att2.columns]

			if "studentid" not in att2.columns or "gender" not in att2.columns:
				self.message_user(request, f"Attendance for set {ds.set_id} missing 'StudentID' or 'Gender' columns.", level=messages.WARNING)
				continue

			updated = 0
			for _, row in att2.iterrows():
				sid = row.get("studentid")
				gender_raw = row.get("gender")
				if sid is None:
					continue
				norm = _normalize_gender_val(gender_raw)
				# Update existing student(s)
				qs = Student.objects.filter(student_id=str(sid))
				if qs.exists():
					# only update if empty/unknown
					for st in qs:
						cur = (st.gender or "").strip().lower()
						if cur == "" or cur == "unknown":
							st.gender = norm
							st.save(update_fields=["gender"])
							updated += 1
				total_students += 1

			total_updated += updated
			self.message_user(request, f"Set {ds.set_id}: updated {updated} students' gender.", level=messages.INFO)

		self.message_user(request, f"Backfill complete: updated {total_updated} student(s).", level=messages.SUCCESS)

	backfill_genders.short_description = "Backfill genders from attendance CSV"


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
	list_display = ("student_id", "name", "department", "year", "phone", "gender")
	search_fields = ("student_id", "name", "department")


@admin.register(RiskRecord)
class RiskRecordAdmin(admin.ModelAdmin):
	list_display = ("id", "dataset_set", "student", "risk_level", "created_at")
	list_filter = ("risk_level",)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
	list_display = ("user", "institution", "designation", "external_id")
	search_fields = ("user__username", "institution", "designation", "external_id")
