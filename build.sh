#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate

python manage.py shell << 'EOF'
import os
from django.contrib.auth import get_user_model

User = get_user_model()
username = os.environ.get("DEMO_USERNAME")
password = os.environ.get("DEMO_PASSWORD")

if username and password and not User.objects.filter(username=username).exists():
    User.objects.create_user(
        username=username,
        password=password,
        first_name="Demo",
        last_name="Cook",
        years_of_experience=2,
    )
EOF
