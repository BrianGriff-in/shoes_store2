#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate accounts
python manage.py migrate
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='$ADMIN_USERNAME').exists():
    u = User.objects.create_user(
        username='$ADMIN_USERNAME',
        password='$ADMIN_PASSWORD',
        role='admin',
        is_super=True,
        is_staff=True,
        is_superuser=True,
    )
    print('Super admin created:', u.username)
else:
    print('Admin already exists, skipping.')
"