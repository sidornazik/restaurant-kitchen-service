from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from kitchen.models import Dish, DishType


class ModelsTest(TestCase):
    def test_dish_type_str(self):
        dish_type = DishType.objects.create(name="Desserts")
        self.assertEqual(str(dish_type), "Desserts")

    def test_cook_str_and_experience(self):
        cook = get_user_model().objects.create_user(
            username="chef_olga",
            first_name="Olga",
            last_name="Koval",
            password="StrongChefPass2026!",
            years_of_experience=8,
        )
        self.assertEqual(str(cook), "chef_olga (Olga Koval)")
        self.assertEqual(cook.years_of_experience, 8)

    def test_dish_str(self):
        dish_type = DishType.objects.create(name="Salads")
        dish = Dish.objects.create(
            name="Caesar",
            description="Romaine lettuce with chicken and parmesan.",
            price=Decimal("14.50"),
            dish_type=dish_type,
        )
        self.assertEqual(str(dish), "Caesar")
