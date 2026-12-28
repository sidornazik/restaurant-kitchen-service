#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate

python manage.py shell << 'EOF'
import os
from decimal import Decimal
from django.contrib.auth import get_user_model
from kitchen.models import Dish, DishType

User = get_user_model()
username = os.environ.get("DEMO_USERNAME")
password = os.environ.get("DEMO_PASSWORD")

demo_user = None
if username and password:
    demo_user = User.objects.filter(username=username).first()
    if not demo_user:
        demo_user = User.objects.create_user(
            username=username,
            password=password,
            first_name="Demo",
            last_name="Cook",
            years_of_experience=2,
        )

soup, _ = DishType.objects.get_or_create(name="Soup")
main, _ = DishType.objects.get_or_create(name="Main Course")
salad, _ = DishType.objects.get_or_create(name="Salad")
dessert, _ = DishType.objects.get_or_create(name="Dessert")

cook_maria = User.objects.filter(username="chef_maria").first()
if not cook_maria:
    cook_maria = User.objects.create_user(
        username="chef_maria",
        password=None,
        first_name="Maria",
        last_name="Koval",
        email="maria@example.com",
        years_of_experience=9,
    )

cook_taras = User.objects.filter(username="chef_taras").first()
if not cook_taras:
    cook_taras = User.objects.create_user(
        username="chef_taras",
        password=None,
        first_name="Taras",
        last_name="Bondar",
        email="taras@example.com",
        years_of_experience=5,
    )

dishes_data = [
    (
        "Borsch",
        "Traditional Ukrainian beetroot soup with sour cream.",
        Decimal("12.50"),
        soup,
        [cook_maria],
    ),
    (
        "Grilled Salmon",
        "Salmon fillet served with lemon butter and roasted vegetables.",
        Decimal("24.00"),
        main,
        [cook_maria, cook_taras],
    ),
    (
        "Chicken Kyiv",
        "Crispy breaded chicken fillet stuffed with herb butter.",
        Decimal("18.50"),
        main,
        [cook_taras],
    ),
    (
        "Caesar Salad",
        "Romaine lettuce with grilled chicken, parmesan, and croutons.",
        Decimal("11.00"),
        salad,
        [cook_taras],
    ),
    (
        "Syrnyky",
        "Pan-fried cottage cheese pancakes with honey and berries.",
        Decimal("9.50"),
        dessert,
        [cook_maria],
    ),
]

for name, description, price, dish_type, cooks in dishes_data:
    dish, _ = Dish.objects.get_or_create(
        name=name,
        dish_type=dish_type,
        defaults={
            "description": description,
            "price": price,
        },
    )
    dish.cooks.add(*cooks)
    if demo_user and name == "Borsch":
        dish.cooks.add(demo_user)
EOF
