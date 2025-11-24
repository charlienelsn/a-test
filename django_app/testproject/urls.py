from django.http import JsonResponse
from django.urls import path

def home(request):
    return JsonResponse({"message": "Hello Orbit from Django!"})

urlpatterns = [
    path('', home),
]

