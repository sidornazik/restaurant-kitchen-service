from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from kitchen.models import Dish, DishType


User = get_user_model()


class PublicAccessTest(TestCase):
    def test_login_required_for_main_pages(self):
        login_url = reverse("login")
        protected_urls = [
            reverse("kitchen:index"),
            reverse("kitchen:dish-type-list"),
            reverse("kitchen:dish-type-create"),
            reverse("kitchen:dish-list"),
            reverse("kitchen:dish-create"),
            reverse("kitchen:cook-list"),
            reverse("kitchen:cook-create"),
        ]
        for url in protected_urls:
            response = self.client.get(url)
            self.assertRedirects(response, f"{login_url}?next={url}")


class AuthenticatedViewsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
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

    def test_dish_type_create_update_delete(self):
        create_response = self.client.post(
            reverse("kitchen:dish-type-create"),
            {"name": "Drinks"},
        )
        self.assertRedirects(
            create_response,
            reverse("kitchen:dish-type-list"),
        )
        new_type = DishType.objects.get(name="Drinks")

        update_response = self.client.post(
            reverse(
                "kitchen:dish-type-update",
                kwargs={"pk": new_type.pk},
            ),
            {"name": "Hot Drinks"},
        )
        self.assertRedirects(
            update_response,
            reverse("kitchen:dish-type-list"),
        )
        new_type.refresh_from_db()
        self.assertEqual(new_type.name, "Hot Drinks")

        delete_response = self.client.post(
            reverse(
                "kitchen:dish-type-delete",
                kwargs={"pk": new_type.pk},
            )
        )
        self.assertRedirects(
            delete_response,
            reverse("kitchen:dish-type-list"),
        )
        self.assertFalse(DishType.objects.filter(pk=new_type.pk).exists())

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

    def test_dish_create_update_delete(self):
        create_response = self.client.post(
            reverse("kitchen:dish-create"),
            {
                "name": "Caesar Salad",
                "description": "Lettuce with chicken and parmesan.",
                "price": "13.50",
                "dish_type": self.dish_type.pk,
                "cooks": [self.user.pk],
            },
        )
        self.assertRedirects(create_response, reverse("kitchen:dish-list"))
        new_dish = Dish.objects.get(name="Caesar Salad")
        self.assertIn(self.user, new_dish.cooks.all())

        update_response = self.client.post(
            reverse("kitchen:dish-update", kwargs={"pk": new_dish.pk}),
            {
                "name": "Greek Salad",
                "description": "Tomatoes, cucumbers, olives, feta.",
                "price": "11.00",
                "dish_type": self.dish_type.pk,
                "cooks": [self.user.pk],
            },
        )
        self.assertRedirects(update_response, reverse("kitchen:dish-list"))
        new_dish.refresh_from_db()
        self.assertEqual(new_dish.name, "Greek Salad")
        self.assertEqual(new_dish.price, Decimal("11.00"))

        delete_response = self.client.post(
            reverse("kitchen:dish-delete", kwargs={"pk": new_dish.pk})
        )
        self.assertRedirects(delete_response, reverse("kitchen:dish-list"))
        self.assertFalse(Dish.objects.filter(pk=new_dish.pk).exists())

    def test_cook_list_search_and_me_badge(self):
        other_cook = User.objects.create_user(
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

    def test_cook_create_view(self):
        response = self.client.post(
            reverse("kitchen:cook-create"),
            {
                "username": "chef_petro",
                "first_name": "Petro",
                "last_name": "Boyko",
                "years_of_experience": 6,
                "password1": "StrongChefPass2026!",
                "password2": "StrongChefPass2026!",
            },
        )
        self.assertRedirects(response, reverse("kitchen:cook-list"))
        created = User.objects.get(username="chef_petro")
        self.assertEqual(created.years_of_experience, 6)

    def test_cook_cannot_update_or_delete_other_cook(self):
        other_cook = User.objects.create_user(
            username="chef_maria",
            password="StrongChefPass2026!",
            years_of_experience=4,
        )
        update_url = reverse(
            "kitchen:cook-update",
            kwargs={"pk": other_cook.pk},
        )
        delete_url = reverse(
            "kitchen:cook-delete",
            kwargs={"pk": other_cook.pk},
        )

        detail_response = self.client.get(
            reverse("kitchen:cook-detail", kwargs={"pk": other_cook.pk})
        )
        self.assertNotContains(detail_response, update_url)
        self.assertNotContains(detail_response, delete_url)

        self.assertEqual(self.client.get(update_url).status_code, 403)
        self.assertEqual(
            self.client.post(
                update_url,
                {"years_of_experience": 20},
            ).status_code,
            403,
        )
        other_cook.refresh_from_db()
        self.assertEqual(other_cook.years_of_experience, 4)

        self.assertEqual(self.client.get(delete_url).status_code, 403)
        self.assertEqual(self.client.post(delete_url).status_code, 403)
        self.assertTrue(User.objects.filter(pk=other_cook.pk).exists())

    def test_cook_can_update_and_delete_self(self):
        update_url = reverse(
            "kitchen:cook-update",
            kwargs={"pk": self.user.pk},
        )
        delete_url = reverse(
            "kitchen:cook-delete",
            kwargs={"pk": self.user.pk},
        )

        detail_response = self.client.get(
            reverse("kitchen:cook-detail", kwargs={"pk": self.user.pk})
        )
        self.assertContains(detail_response, update_url)
        self.assertContains(detail_response, delete_url)

        update_response = self.client.post(
            update_url,
            {"years_of_experience": 9},
        )
        self.assertRedirects(update_response, reverse("kitchen:cook-list"))
        self.user.refresh_from_db()
        self.assertEqual(self.user.years_of_experience, 9)

        delete_response = self.client.post(delete_url)
        self.assertRedirects(
            delete_response,
            reverse("kitchen:cook-list"),
            fetch_redirect_response=False,
        )
        self.assertFalse(User.objects.filter(pk=self.user.pk).exists())

    def test_staff_can_update_and_delete_other_cook(self):
        staff = User.objects.create_user(
            username="chef_staff",
            password="StrongChefPass2026!",
            years_of_experience=12,
            is_staff=True,
        )
        other_cook = User.objects.create_user(
            username="chef_oleh",
            password="StrongChefPass2026!",
            years_of_experience=2,
        )
        self.client.force_login(staff)

        update_url = reverse(
            "kitchen:cook-update",
            kwargs={"pk": other_cook.pk},
        )
        delete_url = reverse(
            "kitchen:cook-delete",
            kwargs={"pk": other_cook.pk},
        )

        detail_response = self.client.get(
            reverse("kitchen:cook-detail", kwargs={"pk": other_cook.pk})
        )
        self.assertContains(detail_response, update_url)
        self.assertContains(detail_response, delete_url)

        update_response = self.client.post(
            update_url,
            {"years_of_experience": 7},
        )
        self.assertRedirects(update_response, reverse("kitchen:cook-list"))
        other_cook.refresh_from_db()
        self.assertEqual(other_cook.years_of_experience, 7)

        delete_response = self.client.post(delete_url)
        self.assertRedirects(delete_response, reverse("kitchen:cook-list"))
        self.assertFalse(User.objects.filter(pk=other_cook.pk).exists())
