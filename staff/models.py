from django.db import models
import random, string

class Staff(models.Model):
    user_id = models.CharField(max_length=8, unique=True, blank=True)
    name = models.CharField(max_length=200)
    password = models.CharField(max_length=20)

    def save(self, *args, **kwargs):
        if not self.user_id:
            self.user_id = self.generate_user_id()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_user_id():
        letters = ''.join(random.choices(string.ascii_uppercase, k=3))
        digits = ''.join(random.choices(string.digits, k=3))
        
        return 'QR' + letters + digits
    
    def __str__(self):
        return self.name

class StaffAttendance(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    date_time = models.DateField(auto_now_add=True)
    action = models.CharField(max_length=20, choices=[('login', 'login'), ('logout', 'logout')])

    def __str__(self):
        return self.staff.name