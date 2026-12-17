"""The LMS table-drop command must refuse while the course app is installed.

The merged product keeps ``apps.learning`` (courses) alongside the event
product, so dropping ``lms_*`` tables would destroy live course data. The
command previews and refuses in that state; these tests pin the safety gate
rather than the destructive path.
"""

from __future__ import annotations

import io

from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.test import TransactionTestCase


class DropLmsTablesCommandTest(TransactionTestCase):
    def setUp(self):
        with connection.cursor() as cursor:
            cursor.execute("CREATE TABLE lms_probe (id integer primary key)")

    def tearDown(self):
        with connection.cursor() as cursor:
            cursor.execute("DROP TABLE IF EXISTS lms_probe")

    def test_dry_run_refuses_while_learning_is_installed(self):
        with self.assertRaisesMessage(CommandError, "apps.learning is still installed"):
            call_command("drop_lms_tables", "--dry-run", stdout=io.StringIO())

        self.assertIn("lms_probe", connection.introspection.table_names())

    def test_missing_confirm_refuses_and_keeps_tables(self):
        with self.assertRaisesMessage(CommandError, "apps.learning is still installed"):
            call_command("drop_lms_tables", stdout=io.StringIO())

        self.assertIn("lms_probe", connection.introspection.table_names())

    def test_confirm_refuses_and_keeps_tables(self):
        with self.assertRaisesMessage(CommandError, "apps.learning is still installed"):
            call_command("drop_lms_tables", "--confirm", stdout=io.StringIO())

        self.assertIn("lms_probe", connection.introspection.table_names())
