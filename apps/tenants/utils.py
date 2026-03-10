from django.db import connection


def get_current_tenant():
    """Get the current tenant from the connection."""
    return connection.tenant


def get_current_schema():
    """Get the current schema name."""
    return connection.schema_name
