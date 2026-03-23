from django.contrib import admin

from .models import Donation, DonationRequest, Message, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
	list_display = ('id', 'name', 'email', 'role', 'location')
	search_fields = ('name', 'email', 'location')
	list_filter = ('role',)


@admin.register(DonationRequest)
class DonationRequestAdmin(admin.ModelAdmin):
	list_display = ('id', 'item_name', 'ngo', 'quantity', 'status', 'deadline')
	search_fields = ('item_name', 'ngo__name', 'location')
	list_filter = ('status',)


@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
	list_display = ('id', 'donor', 'request', 'offered_item', 'quantity', 'status')
	search_fields = ('donor__name', 'request__item_name', 'offered_item')
	list_filter = ('status',)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
	list_display = ('id', 'sender', 'receiver', 'donation', 'timestamp')
	search_fields = ('sender__name', 'receiver__name', 'message')
