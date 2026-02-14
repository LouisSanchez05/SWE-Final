from django.http import HttpResponse


def index(request):
    return HttpResponse("Hello, world. This is our CIO finder app!")