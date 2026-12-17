"""CI test suite for ctc-research.com.

Package structure:
    base/       — shared config, mixins, factories
    auth/       — login, registration, email confirmation, password reset
    admin/      — admin panel and Django Unfold access
    assets/     — static file availability
    email/      — live SMTP delivery

Run all tests:
    pytest tests/ci/ --ds=settings

Run by module:
    pytest tests/ci/auth/ --ds=settings
    pytest tests/ci/admin/ --ds=settings
    pytest tests/ci/assets/ --ds=settings

Run live SMTP tests (sends real emails):
    pytest tests/ci/email/ -m smtp --ds=settings
"""
