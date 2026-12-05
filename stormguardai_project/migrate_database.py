from sqlalchemy import inspect, text
from app import create_app, db


def migrate_database():
    app = create_app()

    with app.app_context():
        # Show the database that Flask is actually using
        database_url = db.engine.url

        print("\nDatabase migration started.")
        print("Database:", database_url)

        # Check that the existing users table exists
        inspector = inspect(db.engine)
        existing_tables = inspector.get_table_names()

        if "users" not in existing_tables:
            raise RuntimeError(
                "The users table was not found. "
                "Stopping to avoid modifying the wrong database."
            )

        # Add only columns that do not already exist
        existing_columns = {
            column["name"]
            for column in inspector.get_columns("users")
        }

        new_columns = {
            "latitude": "FLOAT",
            "longitude": "FLOAT",
            "location_updated_at": "DATETIME",
            "location_source": "VARCHAR(30)",
            "phone_number": "VARCHAR(20)",
            "sms_alerts_enabled": "BOOLEAN NOT NULL DEFAULT 0",
            "push_alerts_enabled": "BOOLEAN NOT NULL DEFAULT 1",
        }

        with db.engine.begin() as connection:
            for column_name, column_type in new_columns.items():
                if column_name not in existing_columns:
                    sql = (
                        f"ALTER TABLE users "
                        f"ADD COLUMN {column_name} {column_type}"
                    )

                    connection.execute(text(sql))
                    print(f"Added column: users.{column_name}")
                else:
                    print(f"Already exists: users.{column_name}")

        # Create any new tables defined in app/models.py.
        # Existing tables and their data are not recreated.
        db.create_all()

        # Verify the result
        inspector = inspect(db.engine)

        print("\nUsers table columns:")
        for column in inspector.get_columns("users"):
            print(" -", column["name"])

        print("\nDatabase tables:")
        for table_name in inspector.get_table_names():
            print(" -", table_name)

        print("\nMigration completed successfully!")


if __name__ == "__main__":
    migrate_database()