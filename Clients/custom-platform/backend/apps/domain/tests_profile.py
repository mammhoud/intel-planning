"""Tests for the tabbed account profile surface.

Covers the two defects this surface fixed: the dead ``handlers:profile``
reverse and the unserved ``/profile/settings/`` URL — plus the tab contract,
the HTMX fragment road, and that the details form actually persists.
"""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.domain.models import Person
from apps.domain.site.views.profile import PROFILE_TABS
from plugins.learning.models import Course, Enrollment

User = get_user_model()


class ProfileSurfaceTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="learner",
            email="learner@example.com",
            password="pw-12345",
        )
        self.person = Person.objects.create(
            user=self.user,
            first_name="Layla",
            last_name="Hassan",
            full_name="Layla Hassan",
            job_title="Engineer",
            company="Custom Platforms",
        )

    # ── Routes exist at all (the two live defects) ───────────────────────

    def test_profile_routes_require_login(self):
        for url in (
            "/profile/",
            "/profile/settings/",
            "/profile/settings/details/",
        ):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302, url)
            self.assertIn("/accounts/login/", response["Location"])

    def test_profile_url_names_resolve(self):
        """The names the app reverses must exist in the mounted namespace."""
        self.assertEqual(reverse("pages:profile"), "/profile/")
        self.assertEqual(reverse("pages:profile_settings"), "/profile/settings/")
        self.assertEqual(
            reverse("pages:profile_settings_tab", kwargs={"tab": "blog"}),
            "/profile/settings/blog/",
        )

    def test_legacy_profile_page_redirects_to_profile(self):
        """``apps.domain.site.profile_page`` used to raise NoReverseMatch."""
        from django.test import RequestFactory

        from apps.domain.site import profile_page

        response = profile_page(RequestFactory().get("/profile/"))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/profile/")

    # ── Tab contract ─────────────────────────────────────────────────────

    def test_settings_page_renders_every_tab(self):
        self.client.force_login(self.user)
        response = self.client.get("/profile/settings/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="profile-panel"')
        for slug, _label in PROFILE_TABS:
            self.assertContains(response, f'href="/profile/settings/{slug}/"')

    def test_unknown_tab_is_404(self):
        self.client.force_login(self.user)
        response = self.client.get("/profile/settings/not-a-tab/")
        self.assertEqual(response.status_code, 404)

    def test_each_tab_renders(self):
        self.client.force_login(self.user)
        for slug, _label in PROFILE_TABS:
            response = self.client.get(f"/profile/settings/{slug}/")
            self.assertEqual(response.status_code, 200, slug)
            self.assertContains(response, f'data-profile-tab="{slug}"')

    # ── HTMX fragment road ───────────────────────────────────────────────

    def test_tab_over_htmx_returns_the_panel_only(self):
        self.client.force_login(self.user)
        response = self.client.get(
            "/profile/settings/learning/", HTTP_HX_REQUEST="true"
        )
        self.assertEqual(response.status_code, 200)
        # The panel partial — not a whole document.
        self.assertNotContains(response, "<html")
        self.assertContains(response, 'data-profile-tab="learning"')
        # Same URL both roads, and the address bar stays on the tab URL.
        self.assertEqual(response["HX-Push-Url"], "/profile/settings/learning/")

    # ── Form tabs persist ────────────────────────────────────────────────

    def test_first_profile_visit_creates_the_person_row(self):
        """A fresh allauth account can edit a profile without support."""
        fresh = User.objects.create_user(
            username="fresh",
            email="fresh@example.com",
            password="pw-12345",
            first_name="Fresh",
            last_name="Account",
        )
        self.assertFalse(Person.objects.filter(user=fresh).exists())
        self.client.force_login(fresh)
        response = self.client.get("/profile/settings/")
        self.assertEqual(response.status_code, 200)
        person = Person.objects.get(user=fresh)
        self.assertEqual(person.email, "fresh@example.com")
        self.assertEqual(person.full_name, "Fresh Account")
        self.assertTrue(person.is_registered)

    def test_details_form_saves_to_the_person(self):
        self.client.force_login(self.user)
        response = self.client.post(
            "/profile/settings/details/",
            {
                "first_name": "Layla",
                "last_name": "Hassan",
                "full_name": "Layla H. Hassan",
                # Matches PHONE_VALIDATOR (^\+?1?\d{9,15}$) — no spaces.
                "phone_number": "+442079460000",
                "job_title": "Principal Engineer",
                "company": "Custom Platforms",
            },
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.person.refresh_from_db()
        self.assertEqual(self.person.job_title, "Principal Engineer")
        self.assertEqual(self.person.full_name, "Layla H. Hassan")
        self.assertContains(response, "Saved.")

    def test_details_form_queues_a_confirmation_for_a_new_email(self):
        """A new sign-in address is confirmed, never adopted straight from POST.

        Anyone holding a session could otherwise claim an address they do not
        control, so ``User.email`` keeps the verified address until the signed
        allauth link is followed; the profile row records what was asked for
        and the panel says the confirmation is on its way.
        """
        self.client.force_login(self.user)
        response = self.client.post(
            "/profile/settings/details/",
            {
                "email": "layla.new@example.com",
                "first_name": "Layla",
                "last_name": "Hassan",
                "full_name": "Layla Hassan",
                "company": "Custom Platforms",
            },
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Saved.")
        self.assertContains(response, "confirmation link")
        self.assertContains(response, "layla.new@example.com")

        self.person.refresh_from_db()
        self.user.refresh_from_db()
        self.assertEqual(self.person.email, "layla.new@example.com")
        # Sign-in identity unchanged until the address is proven.
        self.assertEqual(self.user.email, "learner@example.com")

        from allauth.account.models import EmailAddress

        pending = EmailAddress.objects.get(user=self.user, email="layla.new@example.com")
        self.assertFalse(pending.verified)
        self.assertFalse(
            EmailAddress.objects.filter(user=self.user, verified=True)
            .exclude(email="learner@example.com")
            .exists()
        )

    def test_details_form_rejects_an_email_owned_by_another_account(self):
        User.objects.create_user(
            username="taken", email="taken@example.com", password="pw-12345"
        )
        self.client.force_login(self.user)
        response = self.client.post(
            "/profile/settings/details/",
            {"email": "taken@example.com", "full_name": "Layla Hassan"},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already belongs to another account")
        self.user.refresh_from_db()
        self.assertNotEqual(self.user.email, "taken@example.com")

    def test_security_tab_changes_the_password_without_signing_out(self):
        self.client.force_login(self.user)
        response = self.client.post(
            "/profile/settings/security/",
            {
                "old_password": "pw-12345",
                "new_password1": "new-password-456",
                "new_password2": "new-password-456",
            },
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Password updated.")
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("new-password-456"))
        self.assertEqual(self.client.get("/profile/").status_code, 200)

    def test_rejects_invalid_photo_and_keeps_the_profile_usable(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        self.client.force_login(self.user)
        response = self.client.post(
            "/profile/settings/photo/",
            {"profile_image": SimpleUploadedFile("bad.txt", b"not an image")},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.person.refresh_from_db()
        self.assertFalse(self.person.profile_image)

    def test_photo_upload_writes_the_existing_image_field(self):
        import shutil
        import tempfile

        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings

        media_root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, media_root, True)
        gif = (
            b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01"
            b"\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
        )
        with override_settings(MEDIA_ROOT=media_root):
            self.client.force_login(self.user)
            response = self.client.post(
                "/profile/settings/photo/",
                {"profile_image": SimpleUploadedFile("avatar.gif", gif, content_type="image/gif")},
                HTTP_HX_REQUEST="true",
            )
        self.assertEqual(response.status_code, 200)
        self.person.refresh_from_db()
        self.assertTrue(self.person.profile_image.name)
        self.assertContains(response, "Saved.")

    def test_details_form_rejects_invalid_input(self):
        self.client.force_login(self.user)
        response = self.client.post(
            "/profile/settings/details/",
            {"full_name": "x" * 500},  # exceeds the model's max_length
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.person.refresh_from_db()
        self.assertNotEqual(self.person.full_name, "x" * 500)

    def test_photo_tab_offers_an_upload_for_the_existing_field(self):
        """Photo tab edits Person.profile_image — an existing field."""
        self.client.force_login(self.user)
        response = self.client.get("/profile/settings/photo/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'type="file"')
        self.assertContains(response, 'enctype="multipart/form-data"')

    def test_read_only_tabs_have_no_form(self):
        self.client.force_login(self.user)
        for slug in ("overview", "learning", "orders", "blog"):
            response = self.client.get(f"/profile/settings/{slug}/")
            self.assertNotContains(response, "Save changes", msg_prefix=slug)

        security = self.client.get("/profile/settings/security/")
        self.assertContains(security, "Update password")
        self.assertContains(security, 'name="new_password1"')

    def test_notification_preferences_are_editable(self):
        self.client.force_login(self.user)
        response = self.client.post(
            "/profile/settings/notifications/",
            {
                "email_notifications": "on",
                "newsletter_notifications": "on",
                "course_updates_notifications": "on",
                "notification_frequency": "weekly",
            },
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.person.refresh_from_db()
        self.assertTrue(self.person.email_notifications)
        self.assertFalse(self.person.marketing_emails)
        self.assertEqual(self.person.notification_frequency, "weekly")
        self.assertContains(response, "Saved.")

    def test_overview_exposes_stats_and_roles(self):
        from plugins.blog.models import Article
        from plugins.ecomm.models import Order
        from plugins.learning.models import Course, Enrollment

        course = Course.objects.create(
            title="Profile stats course",
            slug="profile-stats-course",
            instructor=self.user,
            is_published=True,
        )
        Enrollment.objects.create(user=self.user, course=course)
        Article.objects.create(
            title="Profile stats article",
            slug="profile-stats-article",
            author=self.user,
        )
        Order.objects.create(user=self.user, email=self.user.email, total="42.00")
        self.client.force_login(self.user)
        response = self.client.get("/profile/settings/")
        self.assertEqual(response.status_code, 200)
        stats = response.context["profile_stats"]
        self.assertEqual(stats["courses"], 1)
        self.assertEqual(stats["articles"], 1)
        self.assertEqual(stats["orders"], 1)
        self.assertGreater(stats["completion"], 0)
        self.assertContains(response, "profile__stats")

    def test_moderation_tab_is_role_gated(self):
        self.client.force_login(self.user)
        normal = self.client.get("/profile/settings/")
        self.assertNotContains(normal, 'href="/profile/settings/moderation/"')
        self.assertEqual(
            self.client.get("/profile/settings/moderation/").status_code, 404
        )

        self.user.is_staff = True
        self.user.save(update_fields=["is_staff"])
        staff = self.client.get("/profile/settings/moderation/")
        self.assertEqual(staff.status_code, 200)
        self.assertContains(staff, 'data-profile-tab="moderation"')

    def test_order_queue_and_crud_are_denied_to_members_and_allowed_to_editors(self):
        from django.contrib.auth.models import Group

        from plugins.ecomm.models import Order

        order = Order.objects.create(user=None, email="queue@example.com", total="19.00")
        self.client.force_login(self.user)
        self.assertEqual(self.client.get("/components/ecomm/order/").status_code, 403)
        self.assertEqual(
            self.client.get(f"/components/ecomm/order/{order.pk}/change/").status_code,
            403,
        )

        editor = Group.objects.get_or_create(name="Editor Group")[0]
        self.user.groups.add(editor)
        self.assertEqual(self.client.get("/components/ecomm/order/").status_code, 200)
        self.assertEqual(
            self.client.get(f"/components/ecomm/order/{order.pk}/change/").status_code,
            200,
        )

    def test_orders_tab_lists_only_the_users_orders(self):
        from plugins.ecomm.models import Order

        mine = Order.objects.create(user=self.user, email=self.user.email, total="19.00")
        Order.objects.create(user=None, email="other@example.com", total="99.00")
        self.client.force_login(self.user)
        response = self.client.get("/profile/settings/orders/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f"/components/ecomm/orders/{mine.pk}/")
        self.assertNotContains(response, "99.00")

    # ── Cross-module tabs ────────────────────────────────────────────────

    def test_learning_tab_lists_the_users_enrollments(self):
        from plugins.learning.models import Course, Enrollment

        course = Course.objects.create(
            title="Shipping with Django",
            slug="shipping",
            instructor=self.user,
            is_published=True,
        )
        Enrollment.objects.create(user=self.user, course=course)
        self.client.force_login(self.user)
        response = self.client.get("/profile/settings/learning/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Shipping with Django")

    def test_blog_tab_lists_the_users_articles(self):
        from plugins.blog.models import Article

        Article.objects.create(
            title="My first post", slug="my-first-post", author=self.user
        )
        self.client.force_login(self.user)
        response = self.client.get("/profile/settings/blog/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My first post")


class PublicProfileCardTests(TestCase):
    """The public member card and the private-tab cache contract (register C6).

    One partial (``pages/partials/profile_card.html``) and one payload builder
    (``apps.domain.services.profiles``) serve every member card, so a privacy
    choice made in a private tab is what the public card obeys.
    """

    def setUp(self):
        self.host = User.objects.create_user(
            username="layla",
            email="layla@example.com",
            password="pw-12345",
        )
        self.person = Person.objects.create(
            user=self.host,
            first_name="Layla",
            last_name="Hassan",
            full_name="Layla Hassan",
            display_name="Layla",
            job_title="Events lead",
            company="Custom Platforms",
            bio="Runs the room.",
            website="https://layla.example.com",
            linkedin_url="https://linkedin.example.com/in/layla",
            profile_visibility="public",
            registration_date=timezone.now(),
        )
        self.member = User.objects.create_user(
            username="member", email="member@example.com", password="pw-12345"
        )
        self.url = "/people/layla/"

    # ── Visibility ────────────────────────────────────────────────────

    def test_public_card_is_open_to_anyone_and_cacheable(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Cache-Control"], "public, max-age=300")
        self.assertContains(response, "Layla")
        self.assertContains(response, "Events lead")
        self.assertContains(response, "linkedin.example.com/in/layla")
        self.assertContains(response, 'data-visibility="public"')

    def test_members_only_card_is_denied_to_anonymous_and_private_to_members(self):
        self.person.profile_visibility = "members"
        self.person.save(update_fields=["profile_visibility"])

        anon = self.client.get(self.url)
        self.assertEqual(anon.status_code, 200)
        # The collapsed shell carries no private data, so it stays
        # shared-cacheable — the response content decides, not the setting.
        self.assertEqual(anon["Cache-Control"], "public, max-age=300")
        self.assertContains(anon, 'data-visibility="private"')
        self.assertNotContains(anon, "Events lead")
        self.assertNotContains(anon, "linkedin.example.com/in/layla")
        self.assertContains(anon, "keeps their profile private")

        self.client.force_login(self.member)
        member_view = self.client.get(self.url)
        self.assertEqual(member_view["Cache-Control"], "private, max-age=60")
        self.assertContains(member_view, "Events lead")
        self.assertContains(member_view, 'data-visibility="public"')

    def test_private_card_hides_everything_from_others(self):
        self.person.profile_visibility = "private"
        self.person.save(update_fields=["profile_visibility"])
        response = self.client.get(self.url)
        self.assertEqual(response["Cache-Control"], "private, no-store, max-age=0")
        self.assertEqual(response["X-Robots-Tag"], "noindex")
        self.assertContains(response, "Layla")  # the shell stays public
        self.assertNotContains(response, "Events lead")
        self.assertNotContains(response, "Runs the room.")

        # The owner still sees their own card in full.
        self.client.force_login(self.host)
        own = self.client.get(self.url)
        self.assertContains(own, "Events lead")

    def test_unknown_account_is_a_404(self):
        self.assertEqual(self.client.get("/people/does-not-exist/").status_code, 404)

    # ── The two roads over one URL ────────────────────────────────────

    def test_htmx_request_returns_only_the_card(self):
        response = self.client.get(self.url, HTTP_HX_REQUEST="true")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="profile-card"')
        self.assertNotContains(response, "<html")
        self.assertEqual(response["HX-Push-Url"], self.url)

    def test_account_overview_renders_the_same_card(self):
        self.client.force_login(self.host)
        response = self.client.get("/profile/settings/")
        self.assertContains(response, 'class="profile-card"')
        self.assertContains(response, "Events lead")
        self.assertContains(response, "data-profile-card")

    # ── The private-tab cache contract ────────────────────────────────

    def test_profile_tabs_are_never_stored_by_a_shared_cache(self):
        self.client.force_login(self.host)
        for tab in ("", "details/", "orders/", "security/"):
            response = self.client.get(f"/profile/settings/{tab}")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(
                response["Cache-Control"], "private, no-store, max-age=0", tab
            )
            self.assertIn("Cookie", response["Vary"])

        panel = self.client.get("/profile/settings/orders/", HTTP_HX_REQUEST="true")
        self.assertEqual(panel["Cache-Control"], "private, no-store, max-age=0")
        self.assertIn("HX-Request", panel["Vary"])

    # ── The shared payload ────────────────────────────────────────────

    def test_card_payload_never_carries_contact_details(self):
        from apps.domain.services.profiles import card_for_user

        card = card_for_user(self.host, self.member)
        self.assertEqual(card["name"], "Layla")
        self.assertEqual(card["profile"]["avatar"], "")
        # Email/phone are deliberately absent — they live behind private tabs.
        self.assertNotIn("email", card)
        self.assertNotIn("phone_number", card)
        self.assertEqual(card["member_since"], str(timezone.now().year))

    def test_user_without_a_person_row_still_gets_a_shell(self):
        from apps.domain.services.profiles import card_for_user

        card = card_for_user(self.member, self.member)
        self.assertEqual(card["username"], "member")
        self.assertIsNone(card["profile"])


class ProfileDataTableTests(TestCase):
    """The profile's data tabs render through django-fusion components.

    ``{% comp "fusion/components/table.html" %}`` (explicit headers/rows mode)
    is the
    single table surface for subscriptions, orders and articles, and the
    pause/resume controls post back into the same panel — a profile control is
    never a client-side-only affordance.
    """

    def setUp(self):
        self.user = User.objects.create_user(
            username="subscriber",
            email="subscriber@example.com",
            password="pw-12345",
        )
        self.person = Person.objects.create(
            user=self.user,
            full_name="Nadia Saleh",
            profile_visibility="public",
            registration_date=timezone.now(),
        )
        self.course = Course.objects.create(
            title="Profile table session",
            slug="profile-table-session",
            instructor=self.user,
            is_published=True,
        )
        self.enrollment = Enrollment.objects.create(
            user=self.user, course=self.course
        )

    def test_learning_tab_renders_the_fusion_table_with_controls(self):
        self.client.force_login(self.user)
        response = self.client.get("/profile/settings/learning/")
        self.assertEqual(response.status_code, 200)
        # The component resolves and renders its table shell.
        self.assertContains(response, "<table")
        self.assertContains(response, "Profile table session")
        self.assertContains(response, 'data-profile-tab="learning"')
        # Controls post to the HTML road, not the JSON island endpoint.
        self.assertContains(
            response,
            f'hx-post="/profile/settings/learning/enrollment/{self.enrollment.pk}/cancelled/"',
        )
        self.assertContains(response, 'hx-target="#profile-panel"')

    def test_pause_control_rerenders_the_panel(self):
        self.client.force_login(self.user)
        response = self.client.post(
            f"/profile/settings/learning/enrollment/{self.enrollment.pk}/cancelled/",
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.enrollment.refresh_from_db()
        self.assertEqual(self.enrollment.status, Enrollment.Status.CANCELLED)
        self.assertEqual(response["Cache-Control"], "private, no-store, max-age=0")
        self.assertContains(response, 'data-profile-tab="learning"')
        # The paused row now offers Resume.
        self.assertContains(
            response,
            f'hx-post="/profile/settings/learning/enrollment/{self.enrollment.pk}/active/"',
        )

    def test_control_rejects_another_accounts_enrollment(self):
        other = User.objects.create_user(
            username="intruder", email="intruder@example.com", password="pw-12345"
        )
        self.client.force_login(other)
        self.assertEqual(
            self.client.post(
                f"/profile/settings/learning/enrollment/{self.enrollment.pk}/cancelled/"
            ).status_code,
            404,
        )
        self.enrollment.refresh_from_db()
        self.assertEqual(self.enrollment.status, Enrollment.Status.ACTIVE)

    def test_control_rejects_an_unknown_status(self):
        self.client.force_login(self.user)
        self.assertEqual(
            self.client.post(
                f"/profile/settings/learning/enrollment/{self.enrollment.pk}/wizard/"
            ).status_code,
            404,
        )

    def test_orders_and_blog_tabs_render_rows(self):
        from plugins.blog.models import Article
        from plugins.ecomm.models import Order

        Order.objects.create(
            user=self.user, email=self.user.email, total="19.00"
        )
        Article.objects.create(
            title="Profile table article",
            slug="profile-table-article",
            author=self.user,
            status=Article.PUBLISHED,
        )
        self.client.force_login(self.user)
        orders = self.client.get("/profile/settings/orders/")
        self.assertEqual(orders.status_code, 200)
        self.assertContains(orders, "<table")
        self.assertContains(orders, "19.00")

        blog = self.client.get("/profile/settings/blog/")
        self.assertContains(blog, "Profile table article")
        self.assertContains(blog, "Published")

    def test_controls_require_login(self):
        response = self.client.post(
            f"/profile/settings/learning/enrollment/{self.enrollment.pk}/cancelled/"
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])
