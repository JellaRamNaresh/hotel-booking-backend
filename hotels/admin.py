from django.contrib import admin

from .models import Booking, Hotel, Room, User


admin.site.register(User)
admin.site.register(Hotel)
admin.site.register(Room)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("user", "room", "check_in", "check_out", "created_at")
