# Vendored ceptor-ai models — these imports stay commented out on purpose.
# unittest discovery imports every package directory it walks (a directory
# with __init__.py is imported to probe for load_tests), so re-enabling any
# of these would register unmigrated models (Address/Branch/Country/City have
# no migrations here) — the test DB has no tables for them, and any
# User.delete() collector would fail with "no such table: ...".
# from .address import *
# from .branch import *
# from .city import *