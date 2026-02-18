from django.shortcuts import render


def home(request):
    """Página principal con el modelo 3D de Spline."""
    return render(request, 'games/home.html')
