from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .models import Club,Officers
from .forms import ClubForm, EditClubForm


from django.contrib.auth.decorators import login_required

# Return list of clubs in database
# def club_list(request):
    # return render(request, "cio_app/club_list.html", {"clubs": clubs})
# Return list of clubs in database
@login_required
def club_list(request):
    clubs = Club.objects.all()
    return render(request, "cio_app/club_list.html", {"clubs": clubs})

@login_required
def create_club(request):
    if request.method == "POST":
        # adding files for image storage
        form = ClubForm(request.POST, request.FILES)

        if form.is_valid():
            club = form.save(commit=False)
            club.pub_date = timezone.now()
            club.save()

            officer_position = form.cleaned_data['officer_position']
            Officers.objects.create(club=club, user=request.user, position=officer_position)

            return redirect("club_list")
    else:
        form = ClubForm() #changed to ClubForm

    return render(request, "cio_app/create_club.html", {"form": form})

@login_required
def edit_club(request, club_id):
    club = get_object_or_404(Club, id=club_id)

    if not Officers.objects.filter(club=club, user=request.user).exists():
        raise PermissionError("You do not have permission to edit this club.")

    if request.method == "POST":
        form = EditClubForm(request.POST, request.FILES, instance=club)
        if form.is_valid():
            form.save()
            return redirect("club_list")
    else:
        form = EditClubForm(instance=club)

    return render(request, "cio_app/edit_club.html", {"form": form, "club": club})

@login_required
def view_club(request, club_id):
    club = get_object_or_404(Club, id=club_id)
    
    return render(request, "cio_app/view_club.html", {"club": club})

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


