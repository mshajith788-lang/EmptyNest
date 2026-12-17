from django.contrib import admin
from .models import Room, RoomMember, Expense

admin.site.register(Room)
admin.site.register(RoomMember)
admin.site.register(Expense)

from .models import HouseholdTask
admin.site.register(HouseholdTask)