"""Pet Inventory management module for storing and managing pets."""

from typing import Any

from database import PetDatabase
from pet import Pet


class PetInventory:
    """Manages a collection of pets (companion inventory).

    Attributes:
        pets: List of Pet objects in the inventory (cached from database)
        db: PetDatabase instance for persistence
    """

    def __init__(self, db_path: str = "pets.db"):
        """Initialize the pet inventory with SQLite database.

        Args:
            db_path: Path to the SQLite database file
        """
        self.pets: list[Pet] = []
        self.db = PetDatabase(db_path)
        self.load()

    def add_pet(self, pet: Pet) -> str:
        """Add a new pet to the inventory.

        Args:
            pet: The Pet object to add

        Returns:
            Success message
        """
        # Try to add to database
        success = self.db.add_pet(pet.to_dict())

        if not success:
            return f"❌ A pet named '{pet.name}' already exists in your inventory!"

        self.pets.append(pet)
        return f"✅ {pet} has been added to your companion inventory!"

    def remove_pet(self, name: str) -> str:
        """Remove a pet from the inventory by name.

        Args:
            name: The name of the pet to remove

        Returns:
            Success or error message
        """
        # Try to remove from database
        success = self.db.remove_pet(name)

        if not success:
            return f"❌ No pet named '{name}' found in your inventory."

        # Remove from cached list
        for i, pet in enumerate(self.pets):
            if pet.name == name:
                removed_pet = self.pets.pop(i)
                return f"✅ {removed_pet} has been released from your inventory. Farewell! 👋"

        return f"❌ No pet named '{name}' found in your inventory."

    def get_pet(self, name: str) -> Pet | None:
        """Get a pet by name.

        Args:
            name: The name of the pet to retrieve

        Returns:
            The Pet object if found, None otherwise
        """
        for pet in self.pets:
            if pet.name == name:
                return pet
        return None

    def list_pets(self) -> list[str]:
        """Get a list of all pet names in the inventory.

        Returns:
            List of pet names
        """
        return [pet.name for pet in self.pets]

    def get_all_pets(self) -> list[Pet]:
        """Get all pets in the inventory.

        Returns:
            List of all Pet objects
        """
        return self.pets

    def save(self) -> None:
        """Save the current pet state to the database.

        This updates all pets in the database with their current values.
        """
        for pet in self.pets:
            self.db.update_pet(pet.name, pet.to_dict())

    def load(self) -> None:
        """Load all pets from the database."""
        pet_data_list = self.db.get_all_pets()
        self.pets = [Pet.from_dict(pet_data) for pet_data in pet_data_list]

    def get_inventory_summary(self) -> str:
        """Get a summary of the entire inventory.

        Returns:
            Formatted string with inventory summary
        """
        if not self.pets:
            return "🎒 Your companion inventory is empty. Create your first pet!"

        summary = f"🎒 **Companion Inventory** ({len(self.pets)} pets)\n\n"

        for pet in self.pets:
            emoji = Pet.SPECIES[pet.species]
            summary += f"• {emoji} **{pet.name}** ({pet.species}) - "
            summary += f"Happiness: {pet.happiness}/100, Hunger: {pet.hunger}/100\n"

        return summary

    def get_stats(self) -> dict[str, Any]:
        """Get statistics about the inventory.

        Returns:
            Dictionary with inventory statistics
        """
        total_pets = self.db.get_pet_count()

        if total_pets == 0:
            return {
                "total_pets": 0,
                "average_happiness": 0,
                "average_hunger": 0,
                "species_count": {},
            }

        total_happiness = sum(pet.happiness for pet in self.pets)
        total_hunger = sum(pet.hunger for pet in self.pets)
        species_count = self.db.get_species_counts()

        return {
            "total_pets": total_pets,
            "average_happiness": total_happiness / total_pets,
            "average_hunger": total_hunger / total_pets,
            "species_count": species_count,
        }
