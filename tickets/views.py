from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from .forms import LoginForm, SignupForm, FlightSearchForm, FlightForm
from .models import Flight, Booking
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.db import transaction


def home(request):
    return render(request, 'home.html')


def user_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('flight_search')
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})



def user_signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = SignupForm()
    return render(request, 'signup.html', {'form': form})


@login_required
def flight_search(request):
    form = FlightSearchForm(request.POST or None)

    
    flights = Flight.objects.all().order_by('departure_time')

    if request.method == 'POST' and form.is_valid():
        date = form.cleaned_data.get('date')
        time = form.cleaned_data.get('time')
        if date:
            flights = flights.filter(departure_time__date=date)
        

    return render(request, 'flight_search.html', {'form': form, 'flights': flights})



@login_required
def book_flight(request, flight_id):
    # Use transaction to avoid race conditions when multiple users book simultaneously
    with transaction.atomic():
        flight = Flight.objects.select_for_update().get(id=flight_id)

        if request.method == 'POST':
            seat_number = request.POST.get('seat_number')
            if not seat_number:
                messages.error(request, 'Укажите номер места.')
                return redirect('book_flight', flight_id=flight.id)
            seat_number = int(seat_number)
            # Check seats availability
            if flight.seat_count <= 0:
                messages.error(request, 'Мест больше нет.')
                return redirect('flight_search')
            if seat_number < 1 or seat_number > (flight.seat_count + Booking.objects.filter(flight=flight).count()):
                # allow seat numbers up to originally available + booked (best-effort)
                messages.error(request, 'Неверный номер места.')
                return redirect('book_flight', flight_id=flight.id)
            if Booking.objects.filter(flight=flight, seat_number=seat_number).exists():
                messages.error(request, 'Это место уже занято. Выберите другое.')
                return redirect('book_flight', flight_id=flight.id)

            # Create booking and decrement remaining seats
            booking = Booking(user=request.user, flight=flight, seat_number=seat_number)
            booking.save()
            # Decrement seat_count (remaining seats)
            flight.seat_count = max(0, flight.seat_count - 1)
            flight.save()
            messages.success(request, 'Бронь успешно создана.')
            return redirect('my_bookings')

    return render(request, 'book_flight.html', {'flight': flight})



@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user)
    return render(request, 'my_bookings.html', {'bookings': bookings})



@login_required
def cancel_booking(request):
    if request.method == 'POST':
        booking_id = request.POST.get('booking_id')
        if booking_id:
            try:
                with transaction.atomic():
                    booking = Booking.objects.select_for_update().get(id=booking_id, user=request.user)
                    flight = booking.flight
                    booking.delete()
                    # increment available seats
                    flight.seat_count = flight.seat_count + 1
                    flight.save()
                    messages.success(request, 'Бронь успешно отменена.')
            except Booking.DoesNotExist:
                messages.error(request, 'Бронь не найдена или недоступна для удаления.')
    return redirect('my_bookings')


@login_required
@staff_member_required
def add_flight(request):
    if request.method == 'POST':
        form = FlightForm(request.POST)
        if form.is_valid():
            flight = form.save()
            messages.success(request, 'Рейс успешно добавлен.')
            return redirect('flight_search')
        else:
            
            return render(request, 'add_flight.html', {'form': form})

    
    form = FlightForm()
    return render(request, 'add_flight.html', {'form': form})


@login_required
@staff_member_required
def remove_flight(request, flight_id):
    flight = Flight.objects.get(id=flight_id)
    
    return redirect('flight_search')



@login_required
@staff_member_required
def view_bookings(request, flight_id):
    flight = Flight.objects.get(id=flight_id)
    bookings = Booking.objects.filter(flight=flight)
    return render(request, 'view_bookings.html', {'flight': flight, 'bookings': bookings})



def user_logout(request):
    logout(request)
    return redirect('login')
