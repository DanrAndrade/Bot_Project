import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'plataforma_robotica.settings')
django.setup()

from django.contrib.auth.models import User

# List all users
users = User.objects.all()
if not users.exists():
    print("Nenhum usuário encontrado. Criando superusuário...")
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("Superusuário 'admin' com senha 'admin123' criado.")
else:
    found_superuser = False
    for user in users:
        print(f"Usuário: {user.username}, Is Superuser: {user.is_superuser}")
        if user.is_superuser:
            found_superuser = True
    
    if not found_superuser:
        print("Nenhum superusuário encontrado. Criando 'admin'...")
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("Superusuário 'admin' com senha 'admin123' criado.")
