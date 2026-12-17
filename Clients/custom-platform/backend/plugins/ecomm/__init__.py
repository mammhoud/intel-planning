"""Ecomm plugin — cart, checkout and the order queue.

Scope per plan: catalog browsing already exists (``ProductPage`` stays under
the ``pages`` app label so no applied migration is rewritten); this plugin
owns the *transactional* side — session/account cart, checkout that captures
``Order(status="pending")`` (payments stop there), and the fulfilment
queue surface. Products are referenced by FK to ``content.Product``.
"""
