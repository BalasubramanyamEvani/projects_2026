"""Gradio app for the Object-Oriented Pet RPG game."""

import gradio as gr
from pet import Pet
from pet_inventory import PetInventory

# Initialize the pet inventory
inventory = PetInventory()


def create_pet(name: str, species: str) -> str:
    """Create a new pet and add it to the inventory.

    Args:
        name: Pet name
        species: Pet species

    Returns:
        Result message
    """
    if not name or not name.strip():
        return "❌ Please enter a pet name!"

    if not species:
        return "❌ Please select a species!"

    try:
        pet = Pet(name.strip(), species)
        result = inventory.add_pet(pet)
        return result
    except ValueError as e:
        return f"❌ Error: {str(e)}"


def delete_pet(name: str) -> str:
    """Delete a pet from the inventory.

    Args:
        name: Pet name to delete

    Returns:
        Result message
    """
    if not name:
        return "❌ Please select a pet to delete!"

    return inventory.remove_pet(name)


def feed_pet(name: str) -> str:
    """Feed a selected pet.

    Args:
        name: Pet name

    Returns:
        Result message
    """
    if not name:
        return "❌ Please select a pet!"

    pet = inventory.get_pet(name)
    if not pet:
        return f"❌ Pet '{name}' not found!"

    result = pet.feed()
    inventory.save()
    return result


def play_with_pet(name: str) -> str:
    """Play with a selected pet.

    Args:
        name: Pet name

    Returns:
        Result message
    """
    if not name:
        return "❌ Please select a pet!"

    pet = inventory.get_pet(name)
    if not pet:
        return f"❌ Pet '{name}' not found!"

    result = pet.play()
    inventory.save()
    return result


def get_pet_status(name: str) -> str:
    """Get the status of a selected pet.

    Args:
        name: Pet name

    Returns:
        Pet status
    """
    if not name:
        return "❌ Please select a pet!"

    pet = inventory.get_pet(name)
    if not pet:
        return f"❌ Pet '{name}' not found!"

    return pet.get_status()


def refresh_pet_list() -> gr.Dropdown:
    """Refresh the pet list dropdown.

    Returns:
        Updated dropdown component
    """
    pets = inventory.list_pets()
    return gr.Dropdown(choices=pets, value=pets[0] if pets else None)


def get_inventory_display() -> str:
    """Get the inventory display.

    Returns:
        Inventory summary
    """
    return inventory.get_inventory_summary()


def get_stats_display() -> str:
    """Get statistics display.

    Returns:
        Formatted statistics
    """
    stats = inventory.get_stats()

    if stats["total_pets"] == 0:
        return "📊 No pets yet! Start your adventure by creating your first companion."

    display = f"""
📊 **Inventory Statistics**

• Total Companions: {stats['total_pets']}
• Average Happiness: {stats['average_happiness']:.1f}/100
• Average Hunger: {stats['average_hunger']:.1f}/100

**Species Distribution:**
"""

    for species, count in stats["species_count"].items():
        emoji = Pet.SPECIES[species]
        display += f"\n• {emoji} {species}: {count}"

    return display


def get_happiness_colors(happiness: int) -> tuple[str, str]:
    """Get card and border colors based on happiness level.

    Args:
        happiness: Pet happiness level (0-100)

    Returns:
        Tuple of (card_color, border_color)
    """
    # Map happiness ranges to colors (card_color, border_color)
    color_map = [
        (70, ("#d4edda", "#28a745")),  # Green - Happy
        (40, ("#fff3cd", "#ffc107")),  # Yellow - Neutral
        (0, ("#f8d7da", "#dc3545")),  # Red - Unhappy
    ]

    for threshold, colors in color_map:
        if happiness >= threshold:
            return colors

    return color_map[-1][1]  # Default to red


def create_gallery_display() -> str:
    """Create a visual gallery of all pets.

    Returns:
        HTML-formatted gallery
    """
    pets = inventory.get_all_pets()

    if not pets:
        return (
            "<div style='text-align: center; padding: 40px;'>"
            "<h2>🎒 Your Pet Gallery is Empty</h2>"
            "<p>Create your first companion to begin your adventure!</p></div>"
        )

    gallery_html = (
        "<div style='display: grid; "
        "grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); "
        "gap: 20px; padding: 20px;'>"
    )

    for pet in pets:
        emoji = Pet.SPECIES[pet.species]
        card_color, border_color = get_happiness_colors(pet.happiness)
        pet_age = pet._get_age()  # pylint: disable=protected-access
        gallery_html += f"""
        <div style='border: 3px solid {border_color}; border-radius: 15px;
                    padding: 20px; background-color: {card_color};
                    text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.1);'>
            <div style='font-size: 64px; margin-bottom: 10px;'>{emoji}</div>
            <h3 style='margin: 10px 0; color: #333;'>{pet.name}</h3>
            <p style='color: #666; margin: 5px 0;'>{pet.species}</p>
            <hr style='border: 1px solid {border_color}; margin: 15px 0;'>
            <div style='text-align: left;'>
                <p style='margin: 5px 0;'>
                    <strong>😊 Happiness:</strong> {pet.happiness}/100
                </p>
                <p style='margin: 5px 0;'>
                    <strong>🍖 Hunger:</strong> {pet.hunger}/100
                </p>
                <p style='margin: 5px 0;'><strong>⏰ Age:</strong> {pet_age}</p>
            </div>
        </div>
        """

    gallery_html += "</div>"
    return gallery_html


# Create the Gradio interface
with gr.Blocks(title="🎮 Pet RPG - Companion Manager") as app:
    gr.Markdown(
        """
    # 🎮 Pet RPG - Companion Manager
    ### Welcome, Adventurer! Manage your digital companions in this RPG-style pet management system.
    """
    )

    with gr.Tabs():
        # Tab 1: Pet Gallery
        with gr.Tab("🖼️ Pet Gallery"):
            gr.Markdown("### Your Companion Gallery")
            gallery_display = gr.HTML(value=create_gallery_display())
            refresh_gallery_btn = gr.Button("🔄 Refresh Gallery", variant="secondary")
            refresh_gallery_btn.click(
                fn=create_gallery_display, outputs=gallery_display
            )

        # Tab 2: Create Pet
        with gr.Tab("➕ Create Companion"):
            gr.Markdown("### Create a New Companion")
            with gr.Row():
                with gr.Column():
                    pet_name_input = gr.Textbox(
                        label="Pet Name",
                        placeholder="Enter your pet's name...",
                        lines=1,
                    )
                    species_dropdown = gr.Dropdown(
                        choices=list(Pet.SPECIES.keys()),
                        label="Select Species",
                        value=list(Pet.SPECIES.keys())[0],
                    )
                    create_btn = gr.Button("✨ Create Pet", variant="primary")

                with gr.Column():
                    create_output = gr.Textbox(
                        label="Result", lines=3, interactive=False
                    )

            create_btn.click(
                fn=create_pet,
                inputs=[pet_name_input, species_dropdown],
                outputs=create_output,
            )

        # Tab 3: Interact with Pets
        with gr.Tab("🎮 Interact"):
            gr.Markdown("### Interact with Your Companions")
            with gr.Row():
                with gr.Column():
                    pet_selector = gr.Dropdown(
                        choices=inventory.list_pets(),
                        label="Select Pet",
                        value=(
                            inventory.list_pets()[0] if inventory.list_pets() else None
                        ),
                    )
                    refresh_list_btn = gr.Button(
                        "🔄 Refresh Pet List", variant="secondary"
                    )

                    with gr.Row():
                        feed_btn = gr.Button("🍖 Feed", variant="primary")
                        play_btn = gr.Button("🎮 Play", variant="primary")
                        status_btn = gr.Button("📊 Status", variant="secondary")

                with gr.Column():
                    interact_output = gr.Textbox(
                        label="Result", lines=10, interactive=False
                    )

            refresh_list_btn.click(fn=refresh_pet_list, outputs=pet_selector)

            feed_btn.click(fn=feed_pet, inputs=pet_selector, outputs=interact_output)

            play_btn.click(
                fn=play_with_pet, inputs=pet_selector, outputs=interact_output
            )

            status_btn.click(
                fn=get_pet_status, inputs=pet_selector, outputs=interact_output
            )

        # Tab 4: Inventory Management
        with gr.Tab("🎒 Inventory"):
            gr.Markdown("### Manage Your Companion Inventory")
            with gr.Row():
                with gr.Column():
                    inventory_display = gr.Textbox(
                        label="Inventory Summary",
                        value=get_inventory_display(),
                        lines=10,
                        interactive=False,
                    )
                    refresh_inventory_btn = gr.Button(
                        "🔄 Refresh Inventory", variant="secondary"
                    )

                with gr.Column():
                    stats_display = gr.Textbox(
                        label="Statistics",
                        value=get_stats_display(),
                        lines=10,
                        interactive=False,
                    )
                    refresh_stats_btn = gr.Button(
                        "🔄 Refresh Stats", variant="secondary"
                    )

            refresh_inventory_btn.click(
                fn=get_inventory_display, outputs=inventory_display
            )

            refresh_stats_btn.click(fn=get_stats_display, outputs=stats_display)

        # Tab 5: Delete Pet
        with gr.Tab("🗑️ Release Companion"):
            gr.Markdown("### Release a Companion from Your Inventory")
            gr.Markdown("⚠️ **Warning:** This action cannot be undone!")
            with gr.Row():
                with gr.Column():
                    delete_pet_selector = gr.Dropdown(
                        choices=inventory.list_pets(),
                        label="Select Pet to Release",
                        value=(
                            inventory.list_pets()[0] if inventory.list_pets() else None
                        ),
                    )
                    refresh_delete_list_btn = gr.Button(
                        "🔄 Refresh Pet List", variant="secondary"
                    )
                    delete_btn = gr.Button("🗑️ Release Pet", variant="stop")

                with gr.Column():
                    delete_output = gr.Textbox(
                        label="Result", lines=3, interactive=False
                    )

            refresh_delete_list_btn.click(
                fn=refresh_pet_list, outputs=delete_pet_selector
            )

            delete_btn.click(
                fn=delete_pet, inputs=delete_pet_selector, outputs=delete_output
            )

    gr.Markdown(
        """
    ---
    ### 🎮 How to Play
    1. **Create** your first companion in the "Create Companion" tab
    2. **View** all your pets in the beautiful "Pet Gallery"
    3. **Interact** with your pets by feeding and playing with them
    4. **Monitor** their happiness and hunger levels
    5. **Manage** your inventory and view statistics

    Remember: Playing increases happiness but also hunger!
    Keep your companions well-fed and happy! 🌟
    """
    )


if __name__ == "__main__":
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        theme=gr.themes.Soft(),
    )
