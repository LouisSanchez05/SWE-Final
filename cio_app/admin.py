from django.contrib import admin
from django.contrib.auth import get_user_model
from .models import Club,Officers,Tag

# Register your models here.
CustomUser = get_user_model()

admin.site.register(CustomUser)
admin.site.register(Tag)
admin.site.register(Club)
admin.site.register(Officers)
