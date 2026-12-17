"""Theme preset and CMS variant contract tests."""

from django.test import Client, TestCase

from apps.content.models.pages.home import HomePage
from apps.content.models.settings import THEME_PRESETS, build_theme_context


class ThemeContextTests(TestCase):
    def test_default_preset_uses_clinical_colors(self):
        context = build_theme_context()
        self.assertEqual(context["preset"], "clinical")
        self.assertEqual(context["primary_color"], THEME_PRESETS["clinical"]["primary"])
        self.assertIn("--fu-link", context["light_vars"])
        self.assertIn("--fu-mark", context["dark_vars"])

    def test_brand_overrides_win_over_preset(self):
        context = build_theme_context("editorial", "#123456", "#abcdef")
        self.assertEqual(context["preset"], "editorial")
        self.assertEqual(context["primary_color"], "#123456")
        self.assertEqual(context["accent_color"], "#abcdef")
        self.assertNotEqual(
            context["light_vars"]["--fu-link"],
            build_theme_context("editorial")["light_vars"]["--fu-link"],
        )

    def test_theme_is_exposed_by_site_settings_api(self):
        response = Client().get("/apis/site/settings/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertIn("theme_preset", payload)
        self.assertIn("theme_css_light", payload)
        self.assertIn("theme_css_dark", payload)
        self.assertIn("--fu-link", payload["theme_css_light"])

    def test_homepage_slider_defaults_and_api_shape(self):
        self.assertEqual(HomePage._meta.get_field("slider_variant").default, "editorial")
        self.assertEqual(HomePage._meta.get_field("slider_per_view").default, 1)

    def test_site_settings_api_exposes_outcome_framework(self):
        response = Client().get("/apis/site/settings/")
        self.assertEqual(response.status_code, 200)
        framework = response.json().get("outcome_framework")
        self.assertIsInstance(framework, dict)
        self.assertEqual(framework["title"], "Our Outcome Framework")
        self.assertEqual(framework["subtitle"], "How we measure what matters.")
        self.assertIsInstance(framework["outcomes"], list)


class BlockVariantTests(TestCase):
    def test_reusable_blocks_expose_variants(self):
        from apps.content.models.blocks.cms import (
            ContactMethodsBlock,
            CtaBlock,
            FaqGroupsBlock,
            HeroBlock,
            RichSectionBlock,
            SliderBlock,
            StatsBlock,
        )

        for block_class in (
            HeroBlock,
            SliderBlock,
            StatsBlock,
            RichSectionBlock,
            CtaBlock,
            FaqGroupsBlock,
            ContactMethodsBlock,
        ):
            self.assertIn("variant", block_class().child_blocks, block_class.__name__)
