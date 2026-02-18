# GameScout

Proyecto Django - GameScout

## Configuración inicial

### 1. Entorno virtual

El entorno virtual se creó pero **pip** puede no estar instalado debido a restricciones. Si al activar el venv `pip` no funciona, ejecuta en tu consola (fuera de Cursor):

```powershell
cd C:\Users\jerev_2mxaifm\GameScout

# Opción A: Recrear el venv completo (recomendado)
Remove-Item -Recurse -Force venv
py -3 -m venv venv

# Activar el entorno
.\venv\Scripts\Activate.ps1
```

### 2. Instalar dependencias

```powershell
pip install -r requirements.txt
```

### 3. Crear proyecto Django

```powershell
django-admin startproject gamescout .
python manage.py migrate
python manage.py runserver
```
