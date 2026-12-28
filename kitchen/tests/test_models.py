from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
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

    def test_cook_experience_validators(self):
        for invalid_value in (-1, 71):
            cook = get_user_model()(
                username=f"chef_{invalid_value}",
                password="StrongChefPass2026!",
                years_of_experience=invalid_value,
            )
            with self.assertRaises(ValidationError) as ctx:
                cook.full_clean()
            self.assertIn("years_of_experience", ctx.exception.message_dict)

        for valid_value in (0, 70):
            cook = get_user_model()(
                username=f"chef_valid_{valid_value}",
                password="StrongChefPass2026!",
                years_of_experience=valid_value,
            )
            cook.full_clean()

    def test_dish_price_validator(self):
        dish_type = DishType.objects.create(name="Desserts")
        for invalid_price in (Decimal("0.00"), Decimal("-5.00")):
            dish = Dish(
                name="Cake",
                description="Chocolate cake.",
                price=invalid_price,
                dish_type=dish_type,
            )
            with self.assertRaises(ValidationError) as ctx:
                dish.full_clean()
            self.assertIn("price", ctx.exception.message_dict)

        valid_dish = Dish(
            name="Cookie",
            description="Warm vanilla cookie.",
            price=Decimal("0.01"),
            dish_type=dish_type,
        )
        valid_dish.full_clean()
