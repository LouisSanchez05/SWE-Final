from django.http import HttpResponse
from django.db.models import Q, Max
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .models import Club, Officers, CustomUser, Application, ApplicationQuestion, ApplicationAnswer, Tag, Message, Conversation, Bookmark
from .forms import ClubForm, EditClubForm, EditProfileForm, ApplicationSettingsForm, ApplicationQuestionForm
from django.contrib.auth.models import Group

from django.contrib.auth.decorators import login_required

# View and sort clubs, prioritizing bookmarked ones
@login_required
def club_list(request):
    if request.user.groups.filter(name="User Administrator").exists():
        return redirect("user_admin")

    query = request.GET.get("q")
    selected_tag = request.GET.get("tag")

    clubs = Club.objects.all()
    tags = Tag.objects.all()

    if query:
        clubs = clubs.filter(name__icontains=query)

    if selected_tag:
        clubs = clubs.filter(tags__id=selected_tag)

    clubs = clubs.distinct()

    bookmarked_club_ids = set(
        Bookmark.objects.filter(user=request.user).values_list('club_id', flat=True)
    )

    bookmarked = [c for c in clubs if c.id in bookmarked_club_ids]
    not_bookmarked = [c for c in clubs if c.id not in bookmarked_club_ids]
    clubs_sorted = bookmarked + not_bookmarked

    return render(request, "cio_app/club_list.html", {
        "clubs": clubs_sorted,
        "query": query,
        "tags": tags,
        "selected_tag": selected_tag,
        "bookmarked_club_ids": bookmarked_club_ids,
    })

# Create Club Page - Officers Only 
@login_required
def create_club(request):

    # User Admins are redirected back to user admin page
    if request.user.groups.filter(name="User Administrator").exists():
        return redirect("user_admin")

    # Non-officers are redirected back to profile page
    if not request.user.groups.filter(name="Officer").exists():
        return redirect("profile")

    if request.method == "POST":
        # adding files for image storage
        form = ClubForm(request.POST, request.FILES)

        if form.is_valid():
            club = form.save(commit=False)
            club.pub_date = timezone.now()
            club.save()
            form.save_m2m()

            officer_position = form.cleaned_data['officer_position']
            Officers.objects.create(club=club, user=request.user, position=officer_position)

            is_officer = Officers.objects.filter(club=club, user=request.user).exists()
            has_applied = Application.objects.filter(club=club, applicant=request.user).exists()
            return render(request, "cio_app/view_club.html", {
                "club": club,
                "is_officer": is_officer,
                "has_applied": has_applied,
            })
    else:
        form = ClubForm() #changed to ClubForm

    return render(request, "cio_app/create_club.html", {"form": form})

# Edit Club Page - Officers Only
@login_required
def edit_club(request, club_id):

    # User Admins are redirected back to user admin page
    if request.user.groups.filter(name="User Administrator").exists():
        return redirect("user_admin")
    
    # Non-officers are redirected back to profile page
    if not request.user.groups.filter(name="Officer").exists():
        return redirect("profile")
    
    club = get_object_or_404(Club, id=club_id)

    if request.method == "POST":
        form = EditClubForm(request.POST, request.FILES, instance=club)
        if form.is_valid():
            form.save()

            is_officer = Officers.objects.filter(club=club, user=request.user).exists()
            has_applied = Application.objects.filter(club=club, applicant=request.user).exists()
            return render(request, "cio_app/view_club.html", {
                "club": club,
                "is_officer": is_officer,
                "has_applied": has_applied,
            })
    else:
        form = EditClubForm(instance=club)

    return render(request, "cio_app/edit_club.html", {"form": form, "club": club})

# View One Club Page
@login_required
def view_club(request, club_id):

    # User Admins are redirected back to user admin page
    if request.user.groups.filter(name="User Administrator").exists():
        return redirect("user_admin")
    
    club = get_object_or_404(Club, id=club_id)
    is_officer = Officers.objects.filter(club=club, user=request.user).exists()
    has_applied = Application.objects.filter(club=club, applicant=request.user).exists()

    return render(request, "cio_app/view_club.html", {
        "club": club,
        "is_officer": is_officer,
        "has_applied": has_applied,
    })

# User Profile Page
@login_required
def profile(request):

    # User Admins are redirected back to user admin page
    if request.user.groups.filter(name="User Administrator").exists():
        return redirect("user_admin")
    
    clubs = Club.objects.all()
    officer_roles = Officers.objects.filter(user=request.user) 
    bookmarks = Bookmark.objects.filter(user=request.user).select_related('club')
    applications = Application.objects.filter(applicant=request.user).select_related('club')

    is_officer = request.user.groups.filter(name="Officer").exists()

    return render(request, "cio_app/profile.html", {
        "user": request.user,
        "clubs": clubs,
        "officer_roles": officer_roles,
        "is_officer": is_officer,
        "bookmarks": bookmarks,
        "applications": applications
    })

# Edit User Profile Page
@login_required
def edit_profile(request):

    # User Admins are redirected back to user admin page
    if request.user.groups.filter(name="User Administrator").exists():
        return redirect("user_admin")
    
    user = request.user # Always show the edit page associated with the requesting user

    if request.method == "POST":
        form = EditProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            return redirect("profile")
    else:
        form = EditProfileForm(instance=user)

    return render(request, "cio_app/edit_profile.html", {"form": form})

# User Administrator Page
@login_required
def user_admin(request):
    
    # All other users redirected to profile
    if not request.user.groups.filter(name="User Administrator").exists():
        return redirect("profile")

    users = CustomUser.objects.all()

    # Handle form to change user roles
    if request.method == "POST":
        user_id = request.POST.get("user_id")
        new_role = request.POST.get("role")

        user = CustomUser.objects.get(id=user_id)

        # # Only allow Basic / Officer
        # if new_role not in ["Basic", "Officer"]:
        #     return HttpResponseForbidden("Invalid role.")

        user.groups.clear()
        group = Group.objects.get(name=new_role)
        user.groups.add(group)

        return redirect("user_admin")

    return render(request, "cio_app/user_admin.html", {"users": users})

# Apply to Club Page
@login_required
def apply_to_club(request, club_id):
    club = get_object_or_404(Club, id=club_id)

    if not club.applications_enabled:
        return HttpResponse("Applications are not enabled for this club.")

    if Officers.objects.filter(club=club, user=request.user).exists():
        return HttpResponse("Officers cannot apply to their own club.")

    if Application.objects.filter(club=club, applicant=request.user).exists():
        return HttpResponse("You have already applied to this club.")

    questions = club.application_questions.all()

    if request.method == "POST":
        application = Application.objects.create(
            club=club,
            applicant=request.user
        )

        for question in questions:
            answer_text = request.POST.get(f"question_{question.id}", "").strip()

            if question.required and not answer_text:
                application.delete()
                # return HttpResponse(f"Question '{question.question_text}' is required.")
                return render(request, "cio_app/apply_to_club.html", {
                    "club": club,
                    "questions": questions,
                    "error": f"Question '{question.question_text}' is required."
                })
            ApplicationAnswer.objects.create(
                application=application,
                question=question,
                answer_text=answer_text
            )

        return redirect("view_club", club_id=club.id)

    return render(request, "cio_app/apply_to_club.html", {
        "club": club,
        "questions": questions,
    })

# Manage Application Settings for Club (Officer Only)
@login_required
def manage_application_settings(request, club_id):
    club = get_object_or_404(Club, id=club_id)

    if not Officers.objects.filter(club=club, user=request.user).exists():
        return HttpResponse("You do not have permission to manage applications for this club.")

    if request.method == "POST":
        settings_form = ApplicationSettingsForm(request.POST, instance=club)
        question_form = ApplicationQuestionForm(request.POST)

        if "save_settings" in request.POST and settings_form.is_valid():
            settings_form.save()
            return redirect("manage_application_settings", club_id=club.id)

        if "add_question" in request.POST and question_form.is_valid():
            question = question_form.save(commit=False)
            question.club = club
            question.save()
            return redirect("manage_application_settings", club_id=club.id)

    else:
        settings_form = ApplicationSettingsForm(instance=club)
        question_form = ApplicationQuestionForm()

    questions = club.application_questions.all()

    return render(request, "cio_app/manage_application_settings.html", {
        "club": club,
        "settings_form": settings_form,
        "question_form": question_form,
        "questions": questions,
    })

# View Submitted Applications for Club (Officer Only)
@login_required
def view_club_applications(request, club_id):
    club = get_object_or_404(Club, id=club_id)

    if not Officers.objects.filter(club=club, user=request.user).exists():
        return HttpResponse("You do not have permission to view applications for this club.")

    applications = club.applications.all().order_by("-submitted_at")

    return render(request, "cio_app/club_applications.html", {
        "club": club,
        "applications": applications,
    })

# Change Status of Application (Officer Only)
@login_required
def update_application_status(request, application_id, status):
    application = get_object_or_404(Application, id=application_id)

    if not Officers.objects.filter(club=application.club, user=request.user).exists():
        return HttpResponse("You do not have permission to update this application.")

    if status not in ["approved", "rejected", "pending"]:
        return HttpResponse("Invalid status.")

    application.status = status
    application.save()

    return redirect("view_club_applications", club_id=application.club.id)

# Messages Home Page
@login_required
def chat_home(request, club_id=None):
    if club_id:
        # CLUB VIEW: show all conversations for this club
        club = get_object_or_404(Club, pk=club_id)
        # only allow club officers
        if not Officers.objects.filter(club=club, user=request.user).exists():
            raise PermissionError("You do not have permission to edit this club.")
        conversations = Conversation.objects.filter(club=club) \
            .annotate(last_msg=Max('message__timestamp')) \
            .order_by('-last_msg') \
            .select_related("user")
        context_type = "club"
    else:
        # USER VIEW: show conversations the current user started
        conversations = Conversation.objects.filter(user=request.user) \
            .annotate(last_msg=Max('message__timestamp')) \
            .order_by('-last_msg') \
            .select_related("club")
        context_type = "user"

    return render(request, "cio_app/chat_home.html", {
        "conversations": conversations,
        "context_type": context_type,
        "club_id": club_id,
    })

# Load Message
@login_required
def load_chat(request, convo_id):
    convo = Conversation.objects.get(id=convo_id)

    messages = Message.objects.filter(
        conversation=convo
    ).order_by("timestamp")

    return render(request, "cio_app/chat_panel.html", {
        "conversation": convo,
        "messages": messages
    })

# Load List of Messages
@login_required
def message_list(request, convo_id):
    messages = Message.objects.filter(
        conversation_id=convo_id
    ).order_by("timestamp")

    return render(request, "cio_app/partials/messages.html", {
        "messages": messages
    })

# Send a Message
@login_required
def send_message(request, convo_id):
    convo = Conversation.objects.get(id=convo_id)

    if request.method == "POST":
        Message.objects.create(
            conversation=convo,
            sender=request.user,
            content=request.POST["content"]
        )

    messages = Message.objects.filter(
        conversation=convo
    ).order_by("timestamp")

    return render(request, "cio_app/partials/messages.html", {
        "messages": messages
    })

# Begin a Conversation (from Club page)
@login_required
def start_conversation(request, club_id):
    club = get_object_or_404(Club, pk=club_id)
    if request.method == "POST":
        content = request.POST.get("content", "").strip()
        if content:
            convo, created = Conversation.objects.get_or_create(
                user=request.user,
                club=club
            )
            Message.objects.create(conversation=convo, sender=request.user, content=content)
    return redirect("chat_home")

# Begin a Conversation (from Application page)
@login_required
def start_conversation_applicant(request, club_id, user_id):
    club = get_object_or_404(Club, pk=club_id)
    user = get_object_or_404(CustomUser, pk=user_id)

    if request.method == "POST":
        content = request.POST.get("content", "").strip()
        if content:
            convo, created = Conversation.objects.get_or_create(
                user=user,
                club=club,
            )
            Message.objects.create(conversation=convo, sender=request.user, content=content)
    return redirect("club_chat_home", club_id=club.id)

# Toggle bookmark for a club (add if not bookmarked, remove if already bookmarked)
@login_required
def toggle_bookmark(request, club_id):
    club = get_object_or_404(Club, id=club_id)

    bookmark = Bookmark.objects.filter(user=request.user, club=club)

    if bookmark.exists():
        bookmark.delete()
    else:
        Bookmark.objects.create(user=request.user, club=club)

    return redirect("club_list")