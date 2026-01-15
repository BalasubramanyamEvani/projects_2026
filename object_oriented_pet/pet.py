"""Pet class module for the Object-Oriented Pet RPG game."""

import time
from typing import Any


class Pet:
    """Represents a digital pet with personality and needs.

    Attributes:
        name: The pet's name
        species: The pet's species (emoji representation)
        hunger: Hunger level (0-100, higher means more hungry)
        happiness: Happiness level (0-100, higher means happier)
        created_at: Timestamp when pet was created
    """

    # Available pet species with their emojis
    SPECIES = {
        "Rat": "🐀",
        "Hamster": "🐹",
        "Rabbit": "🐰",
        "Bunny": "🐇",
        "Service Dog": "🐕‍🦺",
        "Bird": "🐦",
        "Turtle": "🐢",
        "Snake": "🐍",
        "Fish": "🐟",
        "Tropical Fish": "🐠",
        "Spider": "🕷️",
        "Black Cat": "🐈‍⬛",
        "Parrot": "🦜",
        "Dog": "🐶",
        "Hound": "🐕",
        "Poodle": "🐩",
        "Cat": "🐱",
        "Lizard": "🦎",
        "Guide Dog": "🦮",
        "House Cat": "🐈",
        "Horse": "🐴",
        "Racehorse": "🐎",
        "Mouse": "🐭",
    }

    def __init__(self, name: str, species: str):
        """Initialize a new Pet.

        Args:
            name: The pet's name
            species: The pet's species (must be in SPECIES dict)

        Raises:
            ValueError: If species is not valid
        """
        if species not in self.SPECIES:
            raise ValueError(
                f"Invalid species. Choose from: {list(self.SPECIES.keys())}"
            )

        self.name = name
        self.species = species
        self.hunger = 50  # Start at moderate hunger
        self.happiness = 50  # Start at moderate happiness
        self.created_at = time.time()

    def feed(self) -> str:
        """Feed the pet to reduce hunger and increase happiness.

        Returns:
            A message describing the result of feeding
        """
        if self.hunger <= 10:
            return f"{self.name} is not hungry right now! 😊"

        self.hunger = max(0, self.hunger - 30)
        self.happiness = min(100, self.happiness + 10)

        return (
            f"{self.name} enjoyed the meal! "
            f"Hunger: {self.hunger}, Happiness: {self.happiness} 🍽️"
        )

    def play(self) -> str:
        """Play with the pet to increase happiness but also hunger.

        Returns:
            A message describing the result of playing
        """
        if self.happiness >= 95:
            return f"{self.name} is already very happy! 🎉"

        self.happiness = min(100, self.happiness + 20)
        self.hunger = min(100, self.hunger + 15)

        return f"{self.name} had fun playing! Hunger: {self.hunger}, Happiness: {self.happiness} 🎮"

    def get_status(self) -> str:
        """Get the current status of the pet.

        Returns:
            A formatted string with the pet's current status
        """
        emoji = self.SPECIES[self.species]

        # Determine mood based on happiness
        if self.happiness >= 80:
            mood = "Ecstatic 😄"
        elif self.happiness >= 60:
            mood = "Happy 😊"
        elif self.happiness >= 40:
            mood = "Content 😐"
        elif self.happiness >= 20:
            mood = "Sad 😢"
        else:
            mood = "Miserable 😭"

        # Determine hunger status
        if self.hunger >= 80:
            hunger_status = "Starving 🍖"
        elif self.hunger >= 60:
            hunger_status = "Very Hungry 🍕"
        elif self.hunger >= 40:
            hunger_status = "Hungry 🍞"
        elif self.hunger >= 20:
            hunger_status = "Satisfied 👍"
        else:
            hunger_status = "Full 🤤"

        status = f"""
╔══════════════════════════════════════╗
║  {emoji} {self.name} the {self.species}
╠══════════════════════════════════════╣
║  Mood: {mood}
║  Hunger: {hunger_status} ({self.hunger}/100)
║  Happiness: {self.happiness}/100
║  Age: {self._get_age()}
╚══════════════════════════════════════╝
"""
        return status

    def _get_age(self) -> str:
        """Calculate the pet's age since creation.

        Returns:
            A formatted string representing the pet's age
        """
        age_seconds = time.time() - self.created_at
        age_minutes = int(age_seconds / 60)

        if age_minutes < 1:
            return f"{int(age_seconds)} seconds"
        if age_minutes < 60:
            return f"{age_minutes} minutes"
        hours = age_minutes // 60
        return f"{hours} hours"

    def to_dict(self) -> dict[str, Any]:
        """Convert pet to dictionary for serialization.

        Returns:
            Dictionary representation of the pet
        """
        return {
            "name": self.name,
            "species": self.species,
            "hunger": self.hunger,
            "happiness": self.happiness,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Pet":
        """Create a Pet instance from a dictionary.

        Args:
            data: Dictionary containing pet data

        Returns:
            A new Pet instance
        """
        pet = cls(data["name"], data["species"])
        pet.hunger = data["hunger"]
        pet.happiness = data["happiness"]
        pet.created_at = data["created_at"]
        return pet

    def __str__(self) -> str:
        """String representation of the pet."""
        return f"{self.SPECIES[self.species]} {self.name}"

    def __repr__(self) -> str:
        """Developer-friendly representation of the pet."""
        return f"Pet(name='{self.name}', species='{self.species}')"
