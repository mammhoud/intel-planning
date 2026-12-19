# plugins.ecomm

## Purpose
E-commerce plugin (cart/order/catalog foundations).

## Owns
- `models.py`, `services.py`, `signals.py`, `views`/site integration.
- `migrations/`, templates, tests.

## URLs / namespace
- Mounted through plugin catalogue/components module (see `core/catalogue.py`).
- No root namespace by default.

## Installation
1. Keep `ecomm` enabled in `core.catalogue` / plugin state.
2. Run migrations:
   ```bash
   python3 manage.py migrate ecomm
   ```

## Separation notes
Shop business logic stays here; pages layer may call service/API but should not duplicate order/cart rules.
