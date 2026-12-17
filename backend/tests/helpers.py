"""Values and builders shared by the backend tests."""

# Nothing listens on port 1, so any query fails at once instead of needing PostgreSQL.
UNUSED_DATABASE_URL = "postgresql+psycopg://unused:unused@127.0.0.1:1/unused"
