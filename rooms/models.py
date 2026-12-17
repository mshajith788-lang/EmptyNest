from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# 1. ROOM MODEL

class Room(models.Model):
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posted_rooms'
    )

    title = models.CharField(max_length=150)
    city = models.CharField(max_length=100)
    address = models.TextField()
    description = models.TextField()

    monthly_rent = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    capacity = models.PositiveIntegerField(default=2)
    available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    @property
    def member_count(self):
        return self.members.count()

    @property
    def available_slots(self):
        return max(0, self.capacity - self.member_count)

    @property
    def rent_per_person(self):
        count = self.member_count

        if count == 0:
            return self.monthly_rent

        return self.monthly_rent / count


# 2. ROOM MEMBER MODEL

class RoomMember(models.Model):
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='members'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='room_memberships'
    )

    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['room', 'user'],
                name='unique_room_member'
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.room.title}"


# 3. EXPENSE MODEL

class Expense(models.Model):

    EXPENSE_TYPES = [
        ('Rent', 'Rent'),
        ('Electricity', 'Electricity'),
        ('Water', 'Water'),
        ('Wi-Fi', 'Wi-Fi'),
        ('Other', 'Other'),
    ]

    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='expenses'
    )

    title = models.CharField(max_length=100)

    expense_type = models.CharField(
        max_length=20,
        choices=EXPENSE_TYPES
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    month = models.DateField()

    added_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    def __str__(self):
        return self.title

    @property
    def share_per_person(self):
        count = self.room.member_count

        if count == 0:
            return self.amount

        return self.amount / count


# 4. HOUSEHOLD TASK MODEL

class HouseholdTask(models.Model):

    PRIORITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ]

    title = models.CharField(max_length=100)

    description = models.TextField(blank=True)

    assigned_to = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='assigned_household_tasks'
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_household_tasks'
    )

    due_date = models.DateTimeField()

    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='Medium'
    )

    completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_overdue(self):
        return (
            not self.completed
            and self.due_date < timezone.now()
        )

    def __str__(self):
        return self.title


# 5. ROOM PHOTO MODEL

class RoomPhoto(models.Model):

    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='photos'
    )

    image = models.ImageField(
        upload_to='rooms/%Y/%m/'
    )

    def __str__(self):
        return f"Photo of {self.room.title}"