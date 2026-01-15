"""Database module for pet storage using SQLite."""

import sqlite3
from contextlib import contextmanager
from typing import Any


class PetDatabase:
    """Manages SQLite database for pet storage.

    Attributes:
        db_path: Path to the SQLite database file
    """

    def __init__(self, db_path: str = "pets.db"):
        """Initialize the database connection.

        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self._initialize_database()

    @contextmanager
    def _get_connection(self):
        """Context manager for database connections.

        Yields:
            SQLite connection object
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def _initialize_database(self) -> None:
        """Create the pets table if it doesn't exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS pets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    species TEXT NOT NULL,
                    hunger INTEGER NOT NULL,
                    happiness INTEGER NOT NULL,
                    created_at REAL NOT NULL
                )
            """
            )

    def add_pet(self, pet_data: dict[str, Any]) -> bool:
        """Add a new pet to the database.

        Args:
            pet_data: Dictionary containing pet information

        Returns:
            True if successful, False if pet name already exists
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO pets (name, species, hunger, happiness, created_at)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (
                        pet_data["name"],
                        pet_data["species"],
                        pet_data["hunger"],
                        pet_data["happiness"],
                        pet_data["created_at"],
                    ),
                )
                return True
        except sqlite3.IntegrityError:
            # Pet with this name already exists
            return False

    def remove_pet(self, name: str) -> bool:
        """Remove a pet from the database.

        Args:
            name: Name of the pet to remove

        Returns:
            True if pet was removed, False if not found
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM pets WHERE name = ?", (name,))
            return cursor.rowcount > 0

    def get_pet(self, name: str) -> dict[str, Any] | None:
        """Get a pet by name.

        Args:
            name: Name of the pet to retrieve

        Returns:
            Dictionary with pet data or None if not found
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT name, species, hunger, happiness, created_at
                FROM pets WHERE name = ?
            """,
                (name,),
            )
            row = cursor.fetchone()

            if row:
                return {
                    "name": row["name"],
                    "species": row["species"],
                    "hunger": row["hunger"],
                    "happiness": row["happiness"],
                    "created_at": row["created_at"],
                }
            return None

    def get_all_pets(self) -> list[dict[str, Any]]:
        """Get all pets from the database.

        Returns:
            List of dictionaries containing pet data
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT name, species, hunger, happiness, created_at
                FROM pets
                ORDER BY created_at DESC
            """
            )
            rows = cursor.fetchall()

            return [
                {
                    "name": row["name"],
                    "species": row["species"],
                    "hunger": row["hunger"],
                    "happiness": row["happiness"],
                    "created_at": row["created_at"],
                }
                for row in rows
            ]

    def update_pet(self, name: str, pet_data: dict[str, Any]) -> bool:
        """Update a pet's information.

        Args:
            name: Name of the pet to update
            pet_data: Dictionary containing updated pet information

        Returns:
            True if successful, False if pet not found
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE pets
                SET hunger = ?, happiness = ?
                WHERE name = ?
            """,
                (pet_data["hunger"], pet_data["happiness"], name),
            )
            return cursor.rowcount > 0

    def get_pet_count(self) -> int:
        """Get the total number of pets.

        Returns:
            Number of pets in the database
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as count FROM pets")
            row = cursor.fetchone()
            return row["count"]

    def get_species_counts(self) -> dict[str, int]:
        """Get count of pets by species.

        Returns:
            Dictionary mapping species to count
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT species, COUNT(*) as count
                FROM pets
                GROUP BY species
            """
            )
            rows = cursor.fetchall()
            return {row["species"]: row["count"] for row in rows}

    def clear_all_pets(self) -> None:
        """Delete all pets from the database (use with caution!)."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM pets")
