from django.http import HttpResponse
from django.shortcuts import render
from .models import Club,Officers


from django.contrib.auth.decorators import login_required

# Return list of clubs in database
# def club_list(request):
    # return render(request, "cio_app/club_list.html", {"clubs": clubs})
# Return list of clubs in database
@login_required
def club_list(request):
    clubs = Club.objects.all()
    return render(request, "cio_app/club_list.html", {"clubs": clubs})

# Render a test page
def test(request):
    return render(request, "test.html")

# Home profile page after a user logs in
@login_required
def profile(request):
    clubs = Club.objects.all()
    officer_roles = Officers.objects.filter(user=request.user) 
    return render(request, "cio_app/profile.html", {
        "user": request.user,
        "clubs": clubs,
        "officer_roles": officer_roles,
    })


