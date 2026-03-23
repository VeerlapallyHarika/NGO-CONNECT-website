from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models


class UserManager(BaseUserManager):
	use_in_migrations = True

	def _create_user(self, email, password, **extra_fields):
		if not email:
			raise ValueError('Email is required')
		email = self.normalize_email(email)
		user = self.model(email=email, **extra_fields)
		user.set_password(password)
		user.save(using=self._db)
		return user

	def create_user(self, email, password=None, **extra_fields):
		extra_fields.setdefault('is_staff', False)
		extra_fields.setdefault('is_superuser', False)
		return self._create_user(email, password, **extra_fields)

	def create_superuser(self, email, password, **extra_fields):
		extra_fields.setdefault('is_staff', True)
		extra_fields.setdefault('is_superuser', True)

		if extra_fields.get('is_staff') is not True:
			raise ValueError('Superuser must have is_staff=True.')
		if extra_fields.get('is_superuser') is not True:
			raise ValueError('Superuser must have is_superuser=True.')

		return self._create_user(email, password, **extra_fields)


class User(AbstractUser):
	ROLE_NGO = 'NGO'
	ROLE_DONOR = 'DONOR'
	ROLE_CHOICES = (
		(ROLE_NGO, 'NGO'),
		(ROLE_DONOR, 'Donor'),
	)

	username = None
	name = models.CharField(max_length=120)
	email = models.EmailField(unique=True)
	role = models.CharField(max_length=10, choices=ROLE_CHOICES)
	location = models.CharField(max_length=120)
	objects = UserManager()

	USERNAME_FIELD = 'email'
	REQUIRED_FIELDS = ['name', 'role', 'location']

	def __str__(self):
		return f"{self.name} ({self.role})"


class DonationRequest(models.Model):
	STATUS_REQUESTED = 'REQUESTED'
	STATUS_ACCEPTED = 'ACCEPTED'
	STATUS_COMPLETED = 'COMPLETED'
	STATUS_CHOICES = (
		(STATUS_REQUESTED, 'Requested'),
		(STATUS_ACCEPTED, 'Accepted'),
		(STATUS_COMPLETED, 'Completed'),
	)

	ngo = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_requests')
	item_name = models.CharField(max_length=120)
	quantity = models.PositiveIntegerField()
	description = models.TextField()
	location = models.CharField(max_length=120)
	deadline = models.DateField()
	status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_REQUESTED)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['-created_at']

	def __str__(self):
		return f"{self.item_name} - {self.ngo.name}"


class Donation(models.Model):
	STATUS_PENDING = 'PENDING'
	STATUS_ACCEPTED = 'ACCEPTED'
	STATUS_REJECTED = 'REJECTED'
	STATUS_COMPLETED = 'COMPLETED'
	STATUS_CHOICES = (
		(STATUS_PENDING, 'Pending'),
		(STATUS_ACCEPTED, 'Accepted'),
		(STATUS_REJECTED, 'Rejected'),
		(STATUS_COMPLETED, 'Completed'),
	)

	donor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='donation_offers')
	request = models.ForeignKey(DonationRequest, on_delete=models.CASCADE, related_name='donations')
	offered_item = models.CharField(max_length=120)
	quantity = models.PositiveIntegerField()
	note = models.TextField(blank=True)
	status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['-created_at']
		unique_together = ('donor', 'request')

	def __str__(self):
		return f"{self.donor.name} -> {self.request.item_name} ({self.status})"


class Message(models.Model):
	sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
	receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
	donation = models.ForeignKey(Donation, on_delete=models.CASCADE, related_name='messages', null=True, blank=True)
	message = models.TextField()
	timestamp = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['timestamp']

	def __str__(self):
		return f"{self.sender.email} -> {self.receiver.email}"
