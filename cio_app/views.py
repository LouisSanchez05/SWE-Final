from django.http import HttpResponse
from django.shortcuts import render

from django.contrib.auth.decorators import login_required


def test(request):
    return render(request, "test.html")

# Home profile page after a user logs in
@login_required
def profile(request):
    return render(request, "cio_app/profile.html", {"user": request.user})


