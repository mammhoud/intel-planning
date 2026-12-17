"""Wagtail editor smoke tests for seeded page and settings content."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from wagtail.models import Page, Site

from apps.content.models.pages.home import HomePage
from apps.content.models.settings import SiteSettings


class AdminEditorSmokeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.user = user_model.objects.create_superuser(
            username="editor-smoke",
            email="editor-smoke@example.com",
            password="pass-1234",
        )
        root = Page.get_first_root_node()
        if root is None:
            root = Page.add_root(instance=Page(title="Root", slug="root"))
        cls.home = HomePage.objects.first()
        if cls.home is None:
            cls.home = root.add_child(
                instance=HomePage(
                    title="Home",
                    slug="home-smoke",
                    hero_heading="Evidence you can build on",
                )
            )
        site = Site.objects.first()
        if site is None:
            site = Site.objects.create(
                hostname="testserver",
                root_page=root,
                is_default_site=True,
            )
        cls.settings, _ = SiteSettings.objects.get_or_create(site=site)
        cls.settings.theme_preset = "editorial"
        cls.settings.save(update_fields=["theme_preset"])

    def test_admin_dashboard_renders(self):
        self.client.force_login(self.user)
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code, 200)

    def test_admin_page_index_renders(self):
        self.client.force_login(self.user)
        response = self.client.get("/admin/pages/")
        self.assertEqual(response.status_code, 200)

    def test_home_page_editor_renders(self):
        self.client.force_login(self.user)
        response = self.client.get(f"/admin/pages/{self.home.pk}/edit/")
        self.assertEqual(response.status_code, 200)

    def test_home_page_editor_exposes_slider_fields(self):
        fields = self.home.get_edit_handler().get_form_class().base_fields
        self.assertIn("slider_variant", fields)
        self.assertIn("slider_per_view", fields)

    def test_site_settings_editor_renders(self):
        self.client.force_login(self.user)
        response = self.client.get("/admin/settings/pages/sitesettings/", follow=True)
        self.assertEqual(response.status_code, 200)

    def test_site_settings_editor_exposes_theme_preset(self):
        def field_names(panels):
            names = set()
            for panel in panels:
                field_name = getattr(panel, "field_name", None)
                if field_name:
                    names.add(field_name)
                child_panels = getattr(panel, "children", None)
                if child_panels:
                    names.update(field_names(child_panels))
            return names

        fields = field_names(SiteSettings.panels)
        self.assertIn("theme_preset", fields)
        self.assertIn("primary_color", fields)
        self.assertIn("accent_color", fields)
