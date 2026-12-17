"""Batch A: rewrite page-content assertions in apps/pages/tests.py to events."""
PATH = "/Users/mammhoud/Workspace/projects/Clients/structa.cloud/backend/apps/pages/tests.py"
src = open(PATH, encoding="utf-8").read()
edits = []


def rep(old, new, label):
    global src
    assert src.count(old) == 1, f"{label}: {src.count(old)} matches"
    src = src.replace(old, new, 1)
    edits.append(label)


rep(
    '''        expected_hero = {
            "/": b"Digital products, shipped as",
            "/about/": b"A clearer path to market",
            "/services/": b"From idea to market",
            "/products/": b"Most of what we build, shipped as",
            "/services/benefits/": b"Built to ship as",
            "/blog/": b"Ideas from real launches",
            "/pricing/": b"Pricing",
            "/contact/": b"Get in Touch",
            "/faq/": b"Frequently Asked Questions",
            "/privacy/": b"Privacy Policy",
        }''',
    '''        expected_hero = {
            "/": b"Business events, built around",
            "/about/": b"Events people remember",
            "/services/": b"Conferences, webinars and award nights",
            "/products/": b"Awards that carry the win home",
            "/services/benefits/": b"What the platform includes",
            "/conferences/": b"A single-track day worth the travel.",
            "/webinars/": b"The session, for the people who could not travel.",
            "/award-nights/": b"The night the season ends on.",
            "/courses/": b"Practical sessions between the big days",
            "/blog/": b"Ideas from real launches",
            "/pricing/": b"Pricing",
            "/contact/": b"Get in Touch",
            "/faq/": b"Frequently Asked Questions",
            "/privacy/": b"Privacy Policy",
        }''',
    "all_pages_render heroes",
)

rep(
    '''        response = self.client.get("/")
        self.assertIn(b"Digital products, shipped as", response.content)
        self.assertIn(b"A useful first release beats a noisy roadmap", response.content)''',
    '''        response = self.client.get("/")
        self.assertIn(b"Business events, built around", response.content)
        self.assertIn(b"The best rooms are the ones people come back to", response.content)''',
    "home focused hero",
)

rep(
    '''            b"Structa LMS is offered as Solo and Business",''',
    '''            b"Precis LMS is offered as Solo and Business",''',
    "about pricing marker",
)

rep(
    '''        self.assertIn("Structa LMS", pricing["description"])''',
    '''        self.assertIn("Precis LMS", pricing["description"])''',
    "about pricing api",
)

rep(
    '''            b"The people behind structa.cloud",
            b"Mahmoud",
            b"Founder &amp; CEO",
            b"Who builds what",
            b"linkedin.com/in/mammhoud",
            b"facebook.com/mammhoud",''',
    '''            b"The people in the room",
            b"Mahmoud",
            b"Founder &amp; programme lead",
            b"Who does what",
            b"linkedin.com/in/mammhoud",''',
    "team markers",
)

rep(
    '''        self.assertEqual(members[0]["name"], "Mahmoud")
        self.assertEqual(members[0]["role"], "Founder & CEO")''',
    '''        self.assertEqual(members[0]["name"], "Mahmoud")
        self.assertEqual(members[0]["role"], "Founder & programme lead")''',
    "team api role",
)

rep(
    '''            b"Mahmoud",
            b"the engineer",
            b"Founder &amp; CEO",
            b"Built on",
            b"django-fusion",
            b"Tauri 2",
            b"Ships as documents",
            b"Built in the open",''',
    '''            b"Mahmoud",
            b"Founder and programme lead",
            b"What the programme runs on",
            b"Four habits that show up in every event",
            b"Bring a question worth a room",
            b"django-fusion",''',
    "founder markers",
)

rep(
    '''        self.assertIn("Python", data.get("tech", []))''',
    '''        self.assertIn("Programme planning", data.get("tech", []))''',
    "founder api tech",
)

rep(
    '''            b"The Startup",
            b"The story",
            b"Freelance foundations",
            b"The reusable library",
            b"Open source and AI",
            b"Products and scale",
            b"The story in numbers",
            b"Six products, one repo",''',
    '''            b"The story",
            b"From one room to a season",
            b"2019–2021",
            b"2022 · The first conference",
            b"2024 · The awards",
            b"The story in numbers",''',
    "startup markers",
)

rep(
    '''        slugs = [p["slug"] for p in data.get("products", [])]
        self.assertIn("operit-pos", slugs)
        self.assertNotIn("django-bolt", slugs)
        self.assertNotIn("ceptor-ai", slugs)  # hidden products are excluded''',
    '''        slugs = [p["slug"] for p in data.get("products", [])]
        self.assertIn("champion-cup", slugs)
        self.assertIn("merit-medal", slugs)
        self.assertNotIn("structa-lms", slugs)  # retired platform products''',
    "projects redirect product slugs",
)

rep(
    '''        self.assertEqual(response["HX-Reswap"], "innerHTML")
        self.assertIn(b'id="page-content"', response.content)
        self.assertIn(b"Operit", response.content)''',
    '''        self.assertEqual(response["HX-Reswap"], "innerHTML")
        self.assertIn(b'id="page-content"', response.content)
        self.assertIn(b"Champion Cup", response.content)''',
    "products fragment marker",
)

rep(
    '''        response = self.client.get("/fragment/pages/products/", HTTP_HX_REQUEST="true")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'id="page-content"', response.content)
        self.assertIn(b"Operit", response.content)''',
    '''        response = self.client.get("/fragment/pages/products/", HTTP_HX_REQUEST="true")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'id="page-content"', response.content)
        self.assertIn(b"Champion Cup", response.content)''',
    "page fragment marker",
)

# Page list API: the awards catalogue pages replace the platform products.
rep(
    '''        slugs = {p["slug"] for p in data["pages"]}
        self.assertIn("products", slugs)
        self.assertIn("operit-pos", slugs)''',
    '''        slugs = {p["slug"] for p in data["pages"]}
        self.assertIn("products", slugs)
        self.assertIn("champion-cup", slugs)''',
    "page list slugs",
)

rep(
    '''        self.assertNotIn("privacy", {p["slug"] for p in data["pages"]})
        self.assertIn("operit-pos", {p["slug"] for p in data["pages"]})''',
    '''        self.assertNotIn("privacy", {p["slug"] for p in data["pages"]})
        self.assertIn("champion-cup", {p["slug"] for p in data["pages"]})''',
    "page list slugs 2",
)

open(PATH, "w", encoding="utf-8").write(src)
print("applied:", edits)
