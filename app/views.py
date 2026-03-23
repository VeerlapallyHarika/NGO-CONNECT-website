from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Donation, DonationRequest, Message, User


def home(request):
	return render(request, 'home.html')


def register_view(request):
	if request.method == 'POST':
		name = request.POST.get('name', '').strip()
		email = request.POST.get('email', '').strip().lower()
		password = request.POST.get('password', '')
		role = request.POST.get('role', '').strip().upper()
		location = request.POST.get('location', '').strip()

		if not all([name, email, password, role, location]):
			messages.error(request, 'Please fill in all fields.')
			return render(request, 'register.html')

		if role not in {User.ROLE_NGO, User.ROLE_DONOR}:
			messages.error(request, 'Invalid role selected.')
			return render(request, 'register.html')

		if User.objects.filter(email=email).exists():
			messages.error(request, 'An account with this email already exists.')
			return render(request, 'register.html')

		user = User.objects.create_user(
			email=email,
			password=password,
			name=name,
			role=role,
			location=location,
		)
		login(request, user)
		return redirect('dashboard')

	return render(request, 'register.html')


def login_view(request):
	if request.method == 'POST':
		email = request.POST.get('email', '').strip().lower()
		password = request.POST.get('password', '')
		user = authenticate(request, email=email, password=password)

		if user is None:
			messages.error(request, 'Invalid email or password.')
			return render(request, 'login.html')

		login(request, user)
		return redirect('dashboard')

	return render(request, 'login.html')


@login_required
def logout_view(request):
	logout(request)
	return redirect('home')


@login_required
def dashboard(request):
	if request.user.role == User.ROLE_NGO:
		return redirect('ngo_dashboard')
	return redirect('donor_dashboard')


def _ensure_role(request, role):
	if request.user.role != role:
		messages.error(request, 'You are not authorized to view this page.')
		return False
	return True


@login_required
def ngo_dashboard(request):
	if not _ensure_role(request, User.ROLE_NGO):
		return redirect('dashboard')

	created_requests = DonationRequest.objects.filter(ngo=request.user)
	incoming_offers = Donation.objects.filter(request__ngo=request.user).select_related('donor', 'request')

	context = {
		'created_requests': created_requests,
		'incoming_offers': incoming_offers,
	}
	return render(request, 'ngo_dashboard.html', context)


@login_required
def donor_dashboard(request):
	if not _ensure_role(request, User.ROLE_DONOR):
		return redirect('dashboard')

	available_requests = DonationRequest.objects.exclude(ngo=request.user).select_related('ngo')
	donation_history = Donation.objects.filter(donor=request.user).select_related('request', 'request__ngo')

	context = {
		'available_requests': available_requests[:6],
		'donation_history': donation_history,
	}
	return render(request, 'donor_dashboard.html', context)


@login_required
def create_request(request):
	if not _ensure_role(request, User.ROLE_NGO):
		return redirect('dashboard')

	if request.method == 'POST':
		item_name = request.POST.get('item_name', '').strip()
		quantity = request.POST.get('quantity', '').strip()
		description = request.POST.get('description', '').strip()
		location = request.POST.get('location', '').strip()
		deadline = request.POST.get('deadline', '').strip()

		if not all([item_name, quantity, description, location, deadline]):
			messages.error(request, 'Please fill in all fields.')
			return render(request, 'create_request.html')

		try:
			quantity_value = int(quantity)
			if quantity_value <= 0:
				raise ValueError
		except ValueError:
			messages.error(request, 'Quantity must be a positive number.')
			return render(request, 'create_request.html')

		DonationRequest.objects.create(
			ngo=request.user,
			item_name=item_name,
			quantity=quantity_value,
			description=description,
			location=location,
			deadline=deadline,
		)
		messages.success(request, 'Donation request created successfully.')
		return redirect('ngo_dashboard')

	return render(request, 'create_request.html')


@login_required
def browse_requests(request):
	if not _ensure_role(request, User.ROLE_DONOR):
		return redirect('dashboard')

	query = request.GET.get('q', '').strip()
	location = request.GET.get('location', '').strip()

	requests_qs = DonationRequest.objects.exclude(ngo=request.user).select_related('ngo')
	if query:
		requests_qs = requests_qs.filter(
			Q(item_name__icontains=query)
			| Q(description__icontains=query)
			| Q(ngo__name__icontains=query)
		)
	if location:
		requests_qs = requests_qs.filter(location__icontains=location)

	context = {
		'requests': requests_qs,
		'query': query,
		'location': location,
	}
	return render(request, 'browse_requests.html', context)


@login_required
@require_POST
def donate_to_request(request, request_id):
	if not _ensure_role(request, User.ROLE_DONOR):
		return redirect('dashboard')

	donation_request = get_object_or_404(DonationRequest, id=request_id)
	offered_item = request.POST.get('offered_item', '').strip() or donation_request.item_name
	quantity = request.POST.get('quantity', '').strip() or '1'
	note = request.POST.get('note', '').strip()

	try:
		quantity_value = int(quantity)
		if quantity_value <= 0:
			raise ValueError
	except ValueError:
		messages.error(request, 'Quantity must be a positive number.')
		return redirect('browse_requests')

	donation, created = Donation.objects.get_or_create(
		donor=request.user,
		request=donation_request,
		defaults={
			'offered_item': offered_item,
			'quantity': quantity_value,
			'note': note,
		},
	)

	if not created:
		donation.offered_item = offered_item
		donation.quantity = quantity_value
		donation.note = note
		donation.status = Donation.STATUS_PENDING
		donation.save()

	messages.success(request, 'Donation offer submitted to the NGO.')
	return redirect('donor_dashboard')


@login_required
@require_POST
def update_donation_status(request, donation_id):
	if not _ensure_role(request, User.ROLE_NGO):
		return redirect('dashboard')

	donation = get_object_or_404(Donation, id=donation_id, request__ngo=request.user)
	new_status = request.POST.get('status')

	if new_status not in {Donation.STATUS_ACCEPTED, Donation.STATUS_REJECTED, Donation.STATUS_COMPLETED}:
		messages.error(request, 'Invalid status update.')
		return redirect('ngo_dashboard')

	if donation.status == Donation.STATUS_PENDING and new_status not in {
		Donation.STATUS_ACCEPTED,
		Donation.STATUS_REJECTED,
	}:
		messages.error(request, 'Only pending offers can be accepted or rejected.')
		return redirect('ngo_dashboard')

	if donation.status == Donation.STATUS_ACCEPTED and new_status != Donation.STATUS_COMPLETED:
		messages.error(request, 'Accepted offers can only be marked as completed.')
		return redirect('ngo_dashboard')

	if donation.status in {Donation.STATUS_REJECTED, Donation.STATUS_COMPLETED}:
		messages.error(request, 'This donation is already finalized.')
		return redirect('ngo_dashboard')

	donation.status = new_status
	donation.save()

	if new_status == Donation.STATUS_ACCEPTED:
		donation.request.status = DonationRequest.STATUS_ACCEPTED
	elif new_status == Donation.STATUS_COMPLETED:
		donation.request.status = DonationRequest.STATUS_COMPLETED
	elif new_status == Donation.STATUS_REJECTED:
		has_active_offer = donation.request.donations.exclude(id=donation.id).filter(
			status__in=[Donation.STATUS_ACCEPTED, Donation.STATUS_COMPLETED]
		).exists()
		if not has_active_offer:
			donation.request.status = DonationRequest.STATUS_REQUESTED
	donation.request.save()

	messages.success(request, 'Donation status updated.')
	return redirect('ngo_dashboard')


@login_required
def chat_view(request, donation_id):
	donation = get_object_or_404(Donation.objects.select_related('donor', 'request', 'request__ngo'), id=donation_id)

	if request.user not in [donation.donor, donation.request.ngo]:
		messages.error(request, 'You are not part of this donation conversation.')
		return redirect('dashboard')

	if donation.status not in {Donation.STATUS_ACCEPTED, Donation.STATUS_COMPLETED}:
		messages.error(request, 'Chat is available only after an offer is accepted.')
		return redirect('dashboard')

	if request.user == donation.donor:
		receiver = donation.request.ngo
	else:
		receiver = donation.donor

	if request.method == 'POST':
		text = request.POST.get('message', '').strip()
		if text:
			Message.objects.create(
				sender=request.user,
				receiver=receiver,
				donation=donation,
				message=text,
			)
			return redirect('chat', donation_id=donation.id)

	messages_qs = Message.objects.filter(donation=donation).select_related('sender', 'receiver')
	context = {
		'donation': donation,
		'messages': messages_qs,
	}
	return render(request, 'chat.html', context)


@login_required
@require_POST
def mark_request_completed(request, request_id):
	donation_request = get_object_or_404(DonationRequest, id=request_id, ngo=request.user)
	donation_request.status = DonationRequest.STATUS_COMPLETED
	donation_request.save(update_fields=['status'])
	Donation.objects.filter(request=donation_request, status=Donation.STATUS_ACCEPTED).update(
		status=Donation.STATUS_COMPLETED,
		updated_at=timezone.now(),
	)
	messages.success(request, 'Request marked as completed.')
	return redirect('ngo_dashboard')
