from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from .models import Flight


class LoginForm(forms.Form):
    username = forms.CharField(max_length=150, label='Имя пользователя')
    password = forms.CharField(widget=forms.PasswordInput, label='Пароль')

class SignupForm(UserCreationForm):
    username = forms.CharField(
        label='Имя пользователя',
        widget=forms.TextInput(attrs={'placeholder': 'Введите имя пользователя'})
    )
    password1 = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Пароль'})
    )
    password2 = forms.CharField(
        label='Подтвердите пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Подтвердите пароль'})
    )

    class Meta:
        model = get_user_model()
        fields = ('username', 'password1', 'password2')


class FlightSearchForm(forms.Form):
    date = forms.DateField(label='Дата', widget=forms.DateInput(attrs={'placeholder': 'ДД/ММ/ГГГГ'}))
    time = forms.TimeField(label='Время (необязательно)', widget=forms.TimeInput(attrs={'placeholder': 'ЧЧ:ММ'}), required=False)

class FlightForm(forms.ModelForm):
    flight_number = forms.CharField(
        label='Номер рейса',
        widget=forms.TextInput(attrs={'placeholder': 'Например: SU123'})
    )
    departure_city = forms.CharField(
        label='Город вылета',
        widget=forms.TextInput(attrs={'placeholder': 'Москва'})
    )
    destination_city = forms.CharField(
        label='Город прибытия',
        widget=forms.TextInput(attrs={'placeholder': 'Санкт-Петербург'})
    )
    departure_time = forms.DateTimeField(
        label='Время вылета',
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'})
    )
    arrival_time = forms.DateTimeField(
        label='Время прибытия',
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'})
    )
    seat_count = forms.IntegerField(
        label='Кол-во мест',
        min_value=1,
        widget=forms.NumberInput(attrs={'placeholder': 'Количество мест'})
    )

    class Meta:
        model = Flight
        fields = ('flight_number', 'departure_city', 'destination_city', 'departure_time', 'arrival_time', 'seat_count')
