from django.apps import AppConfig
import sys


class PropertiesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'properties'

    def ready(self):
        # SQLite compatibility for decimal fields stored as text in legacy test schema
        if 'test' in sys.argv:
            try:
                from django.db.backends.sqlite3.operations import DatabaseOperations
                _orig_get_decimal = DatabaseOperations.get_decimalfield_converter
                def _safe_get_decimalfield_converter(self, expression):
                    conv = _orig_get_decimal(self, expression)
                    def _safe_converter(value, expr, conn):
                        if value is not None and isinstance(value, (str, bytes)):
                            try:
                                value = float(value)
                            except (ValueError, TypeError):
                                pass
                        return conv(value, expr, conn)
                    return _safe_converter
                DatabaseOperations.get_decimalfield_converter = _safe_get_decimalfield_converter
            except Exception:
                pass
