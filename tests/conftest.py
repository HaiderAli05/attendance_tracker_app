import os

TEST_DB = os.getenv(
    "TEST_DATABASE_URL", "postgresql+asyncpg://adms:adms@localhost:5433/adms_test"
)
# Set before the app is imported. Tests never touch the real database.
os.environ["DATABASE_URL"] = TEST_DB
os.environ["ADMIN_API_KEY"] = "test-admin-key-0123456789abcdef0123"
os.environ["DEVICE_ALLOWED_NETWORKS"] = "127.0.0.0/8"
os.environ["MAX_BODY_BYTES"] = "20000"