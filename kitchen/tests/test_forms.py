from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from kitchen.forms import (
    CookCreationForm,
    CookExperienceUpdateForm,
    DishForm,
)
from kitchen.models import DishType


class FormsTest(TestCase):
    def setUp(self):
        self.dish_type = DishType.objects.create(name="Main")

    def test_cook_creation_form_valid(self):
        form_data = {
            "username": "chef_john",
            "first_name": "John",
            "last_name": "Smith",
            "years_of_experience": 4,
            "password1": "StrongChefPass2026!",
            "password2": "StrongChefPass2026!",
        }
        form = CookCreationForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)

    def test_cook_experience_out_of_range(self):
        for invalid_value in (-1, 71):
            form = CookExperienceUpdateForm(
                data={"years_of_experience": invalid_value}
            )
            self.assertFalse(form.is_valid())
            self.assertIn("years_of_experience", form.errors)

    def test_cook_experience_update_form_valid(self):
        form = CookExperienceUpdateForm(data={"years_of_experience": 10})
        self.assertTrue(form.is_valid(), form.errors)

    def test_dish_form_price_must_be_positive(self):
        form_data = {
            "name": "Tomato Soup",
            "description": "Warm fresh tomato soup.",
            "price": Decimal("0.00"),
            "dish_type": self.dish_type.id,
        }
        form = DishForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("price", form.errors)

    def test_dish_form_valid(self):
        cook = get_user_model().objects.create_user(
            username="chef_anna",
            password="StrongChefPass2026!",
            years_of_experience=6,
        )
        form_data = {
            "name": "Pasta Carbonara",
            "description": "Classic pasta with eggs and pecorino.",
            "price": Decimal("16.99"),
            "dish_type": self.dish_type.id,
            "cooks": [cook.id],
        }
        form = DishForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)
