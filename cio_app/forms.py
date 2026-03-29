from django import forms
from .models import Club, Officers, CustomUser, ApplicationQuestion, Tag


class ClubForm(forms.ModelForm):
    officer_position = forms.CharField(max_length=100, required=True, label="Officer Position")
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Tags",
    )

    class Meta:
        model = Club
        fields = ['name', 'description', 'club_image', 'tags']

    def save(self, commit=True):
        club = super().save(commit=False)
        if commit:
            club.save()

        return club
    
class EditClubForm(forms.ModelForm):
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Tags",
    )
    class Meta:
        model = Club
        fields = ['name', 'description', 'club_image', 'tags']

# Form for editing a user's profile
class EditProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['user_image']

class ApplicationSettingsForm(forms.ModelForm):
    class Meta:
        model = Club
        fields = ['applications_enabled']


class ApplicationQuestionForm(forms.ModelForm):
    class Meta:
        model = ApplicationQuestion
        fields = ['question_text', 'required', 'order']