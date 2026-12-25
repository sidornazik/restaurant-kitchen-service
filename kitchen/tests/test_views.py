from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from kitchen.models import Dish, DishType


class PublicAccessTest(TestCase):
    def test_login_required_for_main_pages(self):
        login_url = reverse("login")
        protected_urls = [
            reverse("kitchen:index"),
            reverse("kitchen:dish-type-list"),
            reverse("kitchen:dish-list"),
            reverse("kitchen:cook-list"),
        ]
        for url in protected_urls:
            response = self.client.get(url)
            self.assertRedirects(response, f"{login_url}?next={url}")


class AuthenticatedViewsTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="chef_admin",
            password="StrongChefPass2026!",
            years_of_experience=5,
        )
        self.client.force_login(self.user)
        self.dish_type = DishType.objects.create(name="Soup")
        self.dish = Dish.objects.create(
            name="Borsch",
            description="Traditional Ukrainian beetroot soup.",
            price=Decimal("12.00"),
            dish_type=self.dish_type,
        )

    def test_index_view_counts_and_visits(self):
        response = self.client.get(reverse("kitchen:index"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "kitchen/index.html")
        self.assertEqual(response.context["num_dish_types"], 1)
        self.assertEqual(response.context["num_dishes"], 1)
        self.assertEqual(response.context["num_cooks"], 1)
        self.assertEqual(response.context["num_visits"], 1)

        second_response = self.client.get(reverse("kitchen:index"))
        self.assertEqual(second_response.context["num_visits"], 2)

    def test_dish_type_list_pagination(self):
        for idx in range(1, 7):
            DishType.objects.create(name=f"Type {idx}")

        response = self.client.get(reverse("kitchen:dish-type-list"))
        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(len(response.context["dish_type_list"]), 5)

        page_two = self.client.get(
            reverse("kitchen:dish-type-list"),
            {"page": 2},
        )
        self.assertEqual(len(page_two.context["dish_type_list"]), 2)

    def test_dish_type_search(self):
        DishType.objects.create(name="Salad")
        response = self.client.get(
            reverse("kitchen:dish-type-list"),
            {"name": "sou"},
        )
        self.assertEqual(
            list(response.context["dish_type_list"]),
            [self.dish_type],
        )

    def test_dish_list_pagination_and_search(self):
        for idx in range(1, 7):
            Dish.objects.create(
                name=f"Pasta {idx}",
                description="Fresh handmade pasta.",
                price=Decimal("15.00"),
                dish_type=self.dish_type,
            )

        response = self.client.get(
            reverse("kitchen:dish-list"),
            {"name": "Pasta"},
        )
        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(len(response.context["dish_list"]), 5)
        self.assertNotIn(self.dish, response.context["dish_list"])

        page_two = self.client.get(
            reverse("kitchen:dish-list"),
            {"name": "Pasta", "page": 2},
        )
        self.assertEqual(len(page_two.context["dish_list"]), 1)

    def test_pagination_preserves_search_query(self):
        for idx in range(1, 7):
            Dish.objects.create(
                name=f"Pasta {idx}",
                description="Fresh handmade pasta.",
                price=Decimal("15.00"),
                dish_type=self.dish_type,
            )

        response = self.client.get(
            reverse("kitchen:dish-list"),
            {"name": "Pasta"},
        )
        self.assertContains(response, "name=Pasta")
        self.assertContains(response, "page=2")

    def test_dish_detail_and_toggle_assign(self):
        detail_url = reverse(
            "kitchen:dish-detail",
            kwargs={"pk": self.dish.id},
        )
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Assign me to this dish")

        toggle_url = reverse(
            "kitchen:toggle-dish-assign",
            kwargs={"pk": self.dish.id},
        )
        self.client.post(toggle_url)
        self.assertIn(self.user, self.dish.cooks.all())

        self.client.post(toggle_url)
        self.assertNotIn(self.user, self.dish.cooks.all())

    def test_cook_list_search_and_me_badge(self):
        other_cook = get_user_model().objects.create_user(
            username="chef_anna",
            password="StrongChefPass2026!",
            years_of_experience=3,
        )
        full_list = self.client.get(reverse("kitchen:cook-list"))
        self.assertContains(full_list, "(Me)")

        filtered = self.client.get(
            reverse("kitchen:cook-list"),
            {"username": "anna"},
        )
        self.assertEqual(
            list(filtered.context["cook_list"]),
            [other_cook],
        )
