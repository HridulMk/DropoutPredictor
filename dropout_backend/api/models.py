import os
from django.db import models

def dataset_folder_path(instance, filename):
    # folder name like: datasets/set_3/
    return f"datasets/set_{instance.set_id}/{filename}"


class DatasetSet(models.Model):
    set_id = models.AutoField(primary_key=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    # files saved inside datasets/set_<id>/
    attendance = models.FileField(upload_to=dataset_folder_path)
    marks = models.FileField(upload_to=dataset_folder_path)
    fees = models.FileField(upload_to=dataset_folder_path)

    def __str__(self):
        return f"Dataset Set {self.set_id}"



class Student(models.Model):
    student_id = models.CharField(max_length=20)
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    year = models.CharField(max_length=20)
    phone = models.CharField(max_length=20)
    gender = models.CharField(max_length=20, default="Unknown")

    def __str__(self):
        return self.name


class RiskRecord(models.Model):
    dataset_set = models.ForeignKey(DatasetSet, on_delete=models.CASCADE, null=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    risk_level = models.CharField(max_length=10)   # High / Medium / Low

    academic_issues = models.TextField(null=True, blank=True)
    attendance_issue = models.CharField(max_length=200, null=True, blank=True)
    financial_issue = models.CharField(max_length=200, null=True, blank=True)
    failed_subject = models.CharField(max_length=100, null=True, blank=True)
    
    gender = models.CharField(max_length=20, default="Unknown")

    created_at = models.DateTimeField(auto_now_add=True)


class Profile(models.Model):
    """Optional profile attached to Django User for storing extra registration details."""
    from django.contrib.auth import get_user_model
    User = get_user_model()

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    institution = models.CharField(max_length=200, null=True, blank=True)
    designation = models.CharField(max_length=120, null=True, blank=True)
    external_id = models.CharField(max_length=120, null=True, blank=True)

    def __str__(self):
        return f"Profile: {self.user.username}"




# class DatasetSet(models.Model):
#     set_id = models.AutoField(primary_key=True)
#     attendance = models.FileField(upload_to='datasets/')
#     marks = models.FileField(upload_to='datasets/')
#     fees = models.FileField(upload_to='datasets/')
#     uploaded_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"Dataset {self.set_id}"
