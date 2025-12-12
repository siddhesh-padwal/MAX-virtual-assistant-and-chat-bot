from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.backends import ModelBackend

def signup_page(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        password2 = request.POST.get("password2")

        if password != password2:
            error = "Passwords do not match"
            return render(request, "signup.html", {"error": error})

        if User.objects.filter(username=username).exists():
            error = "Username already exists"
            return render(request, "signup.html", {"error": error})

        user = User.objects.create_user(username=username, password=password)
        user.save()

        # Specify backend explicitly
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')

        return redirect("home")

    return render(request, "signup.html")



def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password")
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')
