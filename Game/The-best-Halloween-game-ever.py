#DIR
from pathlib import Path
import os
import sys
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
SAVE_DIR = Path(os.environ["LOCALAPPDATA"] or str(Path.home() / "AppData" / "Local")) / "TheBestHalloweenGameEver"
SAVE_DIR.mkdir(parents=True, exist_ok=True)

#Modules required
from PIL import Image
from typing import TypedDict, cast
import numpy as np
import json
import random
import math
import pygame

#Initialisation
pygame.init()
pygame.font.init()
ASSETS_DIR = BASE_DIR / "Assets"
screen_size = (800, 600)
screen = pygame.display.set_mode(screen_size)
pygame.display.set_caption("The best Halloween game ever")
clock = pygame.time.Clock()
dt: float = 0.0
pygame.mixer.set_num_channels(32)

#Settings
Settings = TypedDict("Settings", {
    "Checked tickboxes": list[int],
    "Epilepsy safety": bool,
    "FPS": int,
    "Death sfx off": bool
})
SETTINGS_FILE = SAVE_DIR / "settings.json"
bootstrap_settings: Settings = {
    "Checked tickboxes": [],
    "Epilepsy safety": False,
    "FPS": 60,
    "Death sfx off": True
}

def save_settings(settings: Settings) -> None:
    with open(SETTINGS_FILE, "w") as file:
        json.dump(settings, file, indent=4)
def load_settings() -> Settings:
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r") as file:
                return cast(Settings, {**bootstrap_settings, **json.load(file)})
        except (json.JSONDecodeError, OSError):
            pass
    settings = bootstrap_settings.copy()
    save_settings(settings)
    return settings

#Unlocking levels
LEVELS_UNLOCKED = SAVE_DIR / "levels_unlocked.json"
bootstrap_levels_unlocked = {
    "Chapter 1": True,
    "Chapter 2": False,
    "Chapter 3": False
}

def unlock_level(levels: dict[str, bool]) -> None:
    with open(LEVELS_UNLOCKED, "w") as file:
        json.dump(levels, file, indent=4)
def load_levels() -> dict[str, bool]:
    if os.path.exists(LEVELS_UNLOCKED):
        try:
            with open(LEVELS_UNLOCKED, "r") as file:
                return {**bootstrap_levels_unlocked, **json.load(file)}
        except (json.JSONDecodeError, OSError):
            pass
    levels = bootstrap_levels_unlocked.copy()
    unlock_level(levels)
    return levels

#Achievements
ACHIEVEMENTS = SAVE_DIR / "achievements.json"
bootstrap_achievements = {
    "Beat Chapter 1": False,
    "Beat Chapter 2": False,
    "Beat Chapter 3": False,
    "TechnoBlade never dies": False,
    "thechickenistasty": False,
    "BOOOOOOOOOOOO...": False,
    "I wanna run away...": False,
    "I'm not hungry": False,
    "Can't fit through": False
}
def unlock_achievement(achievements: dict[str, bool]) -> None:
    with open(ACHIEVEMENTS, "w") as file:
        json.dump(achievements, file, indent=4)
def load_achievements() -> dict[str, bool]:
    if os.path.exists(ACHIEVEMENTS):
        try:
            with open(ACHIEVEMENTS, "r") as file:
                return {**bootstrap_achievements, **json.load(file)}
        except (json.JSONDecodeError, OSError):
            pass
    achievements = bootstrap_achievements.copy()
    unlock_achievement(achievements)
    return achievements
        

#Loading fonts and text objects
menu_font = pygame.font.SysFont("Retro Pixel", 60)
small_menu_font = pygame.font.SysFont("Retro Pixel", 40)
instruction_font = pygame.font.SysFont("Retro Pixel", 30)
dialogue_font = pygame.font.SysFont("Retro Pixel", 25)
title_font = pygame.font.SysFont("Retro Pixel", 95)
text_font = pygame.font.SysFont("Retro Pixel", 30)
splash_text_font = pygame.font.SysFont("Retro Pixel", 20)
timer_font = pygame.font.SysFont("Retro Pixel", 50)

title_text_one = title_font.render("THE BEST HALLOWEEN", False, (255, 255, 255))
title_text_one_rect = title_text_one.get_rect(topleft = (18, 50))
title_text_two = title_font.render("GAME EVER", False, (255, 255, 255))
title_text_two_rect = title_text_two.get_rect(topleft = (200, 110))

level_one_text = menu_font.render("Chapter One", False, (255, 255, 255))
level_two_text = menu_font.render("Not Unlocked Yet", False, (255, 255, 255))
level_three_text = menu_font.render("Not Unlocked Yet", False, (255, 255, 255))

achievement_one_text = menu_font.render("Beat Chapter 1", False, (255, 255, 255))
achievement_two_text = menu_font.render("Beat Chapter 2", False, (255, 255, 255))
achievement_three_text = menu_font.render("Beat Chapter 3", False, (255, 255, 255))
achievement_four_text = menu_font.render("TechnoBlade never dies", False, (255, 255, 255))
achievement_five_text = menu_font.render("thechickenistasty", False, (255, 255, 255))
achievement_six_text = menu_font.render("BOOOOOOOOOOOO...", False, (255, 255, 255))
achievement_seven_text = menu_font.render("I wanna run away...", False, (255, 255, 255))
achievement_eight_text = menu_font.render("I'm not hungry", False, (255, 255, 255))
achievement_nine_text = menu_font.render("Can't fit through", False, (255, 255, 255))

pause_menu_title = menu_font.render("The best Halloween game ever", False, (255, 255, 255))
pause_menu_title_rect = pause_menu_title.get_rect(topleft = (100, 125))
settings_menu_title = menu_font.render("Settings", False, (255, 255, 255))
settings_menu_title_rect = settings_menu_title.get_rect(topleft = (325, 100))

settings_text = [
    small_menu_font.render("Epilepsy Safety:", False, (255, 255, 255)),
    small_menu_font.render("Death SFX Off:", False, (255, 255, 255)),
    small_menu_font.render("FPS:", False, (255, 255, 255))
]

instruction_jump = instruction_font.render("W to jump", False, (255, 255, 255))
instruction_jump_rect = instruction_jump.get_rect(topleft = (200, 300))
instruction_move = instruction_font.render("A/D to move left/right", False, (255, 255, 255))
instruction_move_rect = instruction_move.get_rect(topleft = (200, 330))
instruction_crouch = instruction_font.render("S to crouch", False, (255, 255, 255))
instruction_crouch_rect = instruction_crouch.get_rect(topleft = (200, 360))
instruction_interact = instruction_font.render("F to interact with things", False, (255, 255, 255))
instruction_interact_rect = instruction_interact.get_rect(topleft = (200, 390))
instruction_open_inventory = instruction_font.render("E to open inventory", False, (255, 255, 255))
instruction_open_inventory_rect = instruction_open_inventory.get_rect(topleft = (200, 420))

blargh_dialogue = dialogue_font.render("Want to get out of here?", False, (255, 255, 255))
yes_dialogue = dialogue_font.render("Yeah! (1)", False, (255, 255, 255))
no_dialogue = dialogue_font.render("No (2)", False, (255, 255, 255))
blargh_dialogue_rect = pygame.Rect(150, 350, 500, 150)

level_complete = title_font.render("LEVEL COMPLETE", False, (255, 255, 255))
level_complete_rect = level_complete.get_rect(topleft = (50, 375))
escape_text = text_font.render("Press Space to exit", False, (255, 255, 255))
escape_rect = escape_text.get_rect(topleft = (50, 500))

tome_content = [
    text_font.render("The breaker box is in the basement...someone turned it off..", False, (255, 255, 255)),
    text_font.render("The kitchen floor is weird...", False, (255, 255, 255)),
    text_font.render("What's in that cabinet?", False, (255, 255, 255)),
    text_font.render("Thechickenisintheoven", False, (255, 255, 255)),
    text_font.render("Last I checked, the fireplace was empty...could do with some heat...", False, (255, 255, 255)),
    text_font.render("There has to be a fire alarm here somewhere, right?", False, (255, 255, 255)),
    text_font.render("WHY DOES THE KITCHEN NOT HAVE A FIRE ALARM??!!", False, (255, 255, 255)),
    text_font.render("BLARGH WAS HERE...he didn't get out", False, (255, 255, 255)),
    text_font.render("blargh never really liked noise...", False, (255, 255, 255))
]
tome_content_rect = pygame.Rect(25, 25, 750, 550)

inventory_title = menu_font.render("Inventory", False, (255, 255, 255))
inventory_title_rect = inventory_title.get_rect(topleft = (350, 50))

def update_text(font: pygame.font.Font, text: str, colour: tuple[int, int, int], x: int, height: float) -> tuple[pygame.Surface, pygame.Rect]:
    rendered_text = font.render(str(text), False, colour)
    return (rendered_text, rendered_text.get_rect(topleft=(x, 250 + 30*height)))

#Loading background function
def load_background(image_path: str | Path, screen_size: tuple[int, int]) -> pygame.Surface:
    try:
        img = Image.open(image_path).convert("RGBA")
        img = img.resize(screen_size, Image.Resampling.LANCZOS)
        img_bytes = img.tobytes()
        surface = pygame.image.frombuffer(img_bytes, img.size, "RGBA").copy()
        return surface
    except Exception as e:
        print(f"Error loading background: {e}")
        sys.exit(1)

#Loading backgrounds
arena_bg = load_background(ASSETS_DIR  / "Art" / "Backgrounds" / "Arena bg.png", screen_size)
basement_bg = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Basement background.png", screen_size)
bossfight_bg = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Bossfight background.jpg", screen_size)
cave_bg = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Cave background.png", screen_size)
creepy_house = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Creepy House.png", screen_size)
lightning1 = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Lightning1.png", screen_size)
lightning2 = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Lightning2.png", screen_size)
lightning3 = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Lightning3.png", screen_size)
lightning4 = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Lightning4.png", screen_size)
lightning5 = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Lightning5.png", screen_size)
lightning6 = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Lightning6.png", screen_size)
main_menu_background = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Main menu background.png", screen_size)
outside = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Outside.png", screen_size)
pumpkings_house = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Pumpking's house.png" , screen_size)
stormy_outside = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Stormy.png", screen_size)

#Scroll background
def scroll_background(surface: pygame.Surface, background_x: int, speed: int) -> int:
    background_width = surface.get_width()
    background_x = (background_x + speed) % background_width
    screen.blit(surface, (background_x - background_width, 0))
    screen.blit(surface, (background_x, 0))
    return background_x

def scroll_background_vertical(surface: pygame.Surface, background_y: int, speed: int) -> int:
    background_height = surface.get_height()
    background_y = (background_y + speed) % background_height
    screen.blit(surface, (0, background_y - background_height))
    screen.blit(surface, (0, background_y))
    return background_y

#Hue shifter
def rainbow_filter(surface: pygame.Surface, hue_shift: float) -> pygame.Surface:
    pixels = pygame.surfarray.array3d(surface)
    pixels = pixels.astype(np.float32) / 255
    r = pixels[:, :, 0]
    g = pixels[:, :, 1]
    b = pixels[:, :, 2]
    maximum = np.max(pixels, axis=2)
    minimum = np.min(pixels, axis=2)
    difference = maximum - minimum
    hue = np.zeros_like(maximum)
    mask = difference != 0
    mask_r = mask & (maximum == r)
    mask_g = mask & (maximum == g)
    mask_b = mask & (maximum == b)
    hue[mask_r] = ((g[mask_r] - b[mask_r]) / difference[mask_r]) % 6
    hue[mask_g] = ((b[mask_g] - r[mask_g]) / difference[mask_g]) + 2
    hue[mask_b] = ((r[mask_b] - g[mask_b]) / difference[mask_b]) + 4
    hue /= 6
    saturation = np.zeros_like(maximum)
    non_black = maximum != 0
    saturation[non_black] = difference[non_black] / maximum[non_black]
    value = maximum
    hue = (hue + hue_shift) % 1
    h = hue * 6
    c = value * saturation
    x = c * (1 - np.abs(h % 2 - 1))
    m = value - c
    rgb = np.zeros((*hue.shape, 3), dtype=np.float32)
    conditions = [
        (h >= 0) & (h < 1),
        (h >= 1) & (h < 2),
        (h >= 2) & (h < 3),
        (h >= 3) & (h < 4),
        (h >= 4) & (h < 5),
        (h >= 5) & (h < 6)
    ]
    choices = [
        (c, x, 0),
        (x, c, 0),
        (0, c, x),
        (0, x, c),
        (x, 0, c),
        (c, 0, x)
    ]
    for condition, choice in zip(conditions, choices):
        for channel in range(3):
            rgb[:, :, channel][condition] = choice[channel][condition] if isinstance(choice[channel], np.ndarray) else choice[channel]
    rgb += m[:, :, None]
    rgb = np.clip(rgb * 255, 0, 255).astype(np.uint8)
    return pygame.surfarray.make_surface(rgb)
hue_shift: float = 0.0

#Art
def load_art(art: str | Path) -> pygame.Surface:
    try:
        return pygame.image.load(art)
    except Exception as e:
        print(f"Error: Could not load '{art}'. {e}")
        pygame.quit()
        sys.exit()

#Loading art
#General art
crate = load_art(ASSETS_DIR / "Art" / "Objects" / "Crate.png")
ghost_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Ghost.png")
menu_ghost_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Ghost.png")
not_pressed_button_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Button (not pressed).png")
passable_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Passable crate.png")
pressed_button_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Button (pressed).png")
small_crate = load_art(ASSETS_DIR / "Art" / "Objects" / "Small crate.png")
pumpking_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Pumpking.png")

menu_other_ghost_art = pygame.transform.flip(menu_ghost_art, True, False)
other_ghost_art = pygame.transform.flip(ghost_art, True, False)
rotated_left_not_pressed_button_art = pygame.transform.rotate(not_pressed_button_art, 90)
rotated_left_pressed_button_art = pygame.transform.rotate(pressed_button_art, 90)
rotated_right_not_pressed_button_art = pygame.transform.rotate(not_pressed_button_art, -90)
rotated_right_pressed_button_art = pygame.transform.rotate(pressed_button_art, -90)

#Chapter One art
balcony_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Balcony.png")
bed_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Bed.png")
blarghs_bed = load_art(ASSETS_DIR / "Art" / "Objects" / "Blargh bed.png")
blargh_art = load_art(ASSETS_DIR / "Art" / "Objects" / "BLARGH.png")
breaker_box_off = load_art(ASSETS_DIR / "Art" / "Objects" / "Breaker box off.png")
breaker_box_on = load_art(ASSETS_DIR / "Art" / "Objects" / "Breaker box on.png")
chair_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Chair.png")
coal_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Lump of coal.png")
cobblestone_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Cobblestone.png")
cooked_chicken_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Cooked chicken.png")
cupboard_closed_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Cupboard closed.png")
cupboard_open_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Cupboard open.png")
dining_table_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Dining table.png")
door_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Door.png")
elevator_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Elevator.png")
fireplace_chimney_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Fireplace chimney.png")
fireplace_closed_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Fireplace closed.png")
fireplace_lit_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Fireplace lit.png")
fireplace_open_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Fireplace open.png")
fireplace_with_coal_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Fireplace with coal.png")
floorboard_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Floorboard.png")
light_bulb_off = load_art(ASSETS_DIR / "Art" / "Objects" / "Light bulb off.png")
light_bulb_on = load_art(ASSETS_DIR / "Art" / "Objects" / "Light bulb on.png")
lighter_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Lighter.png")
raw_chicken_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Raw chicken.png")
raw_chicken_on_tray_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Raw chicken on tray.png")
stove_closed_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Stove closed.png")
stove_cooking_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Stove cooking.png")
stove_open_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Stove open.png")
technoblade_original = load_art(ASSETS_DIR / "Art" / "Objects" / "Technoblade.png")
tome_art = load_art(ASSETS_DIR / "Art" / "Objects" / "The tome.png")

#Transforms
blargh_art = pygame.transform.flip(blargh_art, True, False)
other_chair_art = pygame.transform.flip(chair_art, True, False)
big_technoblade = pygame.transform.scale(technoblade_original, (192, 384))
technoblade_one = pygame.transform.rotozoom(technoblade_original, -22.5, random.uniform(0.5, 0.75))
technoblade_two = pygame.transform.rotozoom(technoblade_original, 22.5, random.uniform(0.75, 1))
spinning_technoblade_art = pygame.transform.scale(technoblade_original, (64, 128))
spinning_technoblade_angle = 0

#Chapter Two art
cave_block_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Cave block.png")
cave_block_wall_art = cave_block_art.copy()
cave_floor_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Cave floor.png")
cave_front_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Cave front.png")
cave_front_extra_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Cave front extra.png")
dynamite_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Dynamite.png")
dynamite_outline_art = dynamite_art.copy()
dynamite_outline_art.set_alpha(64)
employment_art = load_art(ASSETS_DIR / "Art" / "Objects" / "EMPLOYMENT.png")
employment_art = pygame.transform.rotate(employment_art, 90)
exclamation_mark_art = load_art(ASSETS_DIR / "Art" / "Objects" / "!.png")
flint_and_steel_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Flint and steel.png") #Design borrowed from Minecraft
miner_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Miner.png")
miner_art.set_alpha(128)
spike_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Spike.png")

#Transforms
cave_ceiling_art = pygame.transform.flip(cave_floor_art, False, True)
other_miner_art = pygame.transform.flip(miner_art, True, False)
other_miner_art.set_alpha(128)
upside_down_cave_block_art = pygame.transform.flip(cave_block_art, False, True)

#Chatper Three art
alt_passable_brick_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Alt passable brick.png")
brick_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Brick.png")
cake_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Cake.png")
castle_door_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Castle door.png")
fireball_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Fireball.png")
jetpack_front_bit = load_art(ASSETS_DIR / "Art" / "Objects" / "Jetpack front bit.png")
jetpack_item = load_art(ASSETS_DIR / "Art" / "Objects" / "Jetpack item.png")
jetpack_large = load_art(ASSETS_DIR / "Art" / "Objects" / "Jetpack large.png")
jetpack_medium = load_art(ASSETS_DIR / "Art" / "Objects" / "Jetpack medium.png")
jetpack_off = load_art(ASSETS_DIR / "Art" / "Objects" / "Jetpack off.png")
jetpack_small = load_art(ASSETS_DIR / "Art" / "Objects" / "Jetpack small.png")
laser_beam_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Laser beam.png")
lava_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Lava.png")
lightning_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Lightning.png")
passable_brick_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Passable brick.png")

#Transforms
fireball_art = pygame.transform.rotozoom(fireball_art, 0, 2)
other_brick_art = pygame.transform.flip(brick_art, True, False)
small_brick_art = pygame.transform.scale(brick_art, (50, 50))
small_other_brick_art = pygame.transform.flip(small_brick_art, True, False)

#Game icon
pygame.display.set_icon(ghost_art)

#Menu art
achievements_button_art = load_art(ASSETS_DIR / "Art" / "Menu stuff" / "Achievements button.png")
exit_settings_button_art = load_art(ASSETS_DIR / "Art" / "Menu stuff" / "Exit settings button.png")
exit_button_art = load_art(ASSETS_DIR / "Art" / "Menu stuff" / "Exit button.png")
play_button_art = load_art(ASSETS_DIR / "Art" / "Menu stuff" / "Play button.png")
settings_button_art = load_art(ASSETS_DIR / "Art" / "Menu stuff" / "Settings button.png")
logo_art = load_art(ASSETS_DIR / "Art" / "Menu stuff" / "4C.png")

#Transforms
main_play_button_art = pygame.transform.scale(play_button_art, (200, 200))
original_play_button_art = main_play_button_art.copy()
logo_art = pygame.transform.scale2x(logo_art)

#Loading player models and other things that look like the player
blargh_bob_art = load_art(ASSETS_DIR / "Art" / "BOB" / "Blargh_BOB.png")
default_bob_art = load_art(ASSETS_DIR / "Art" / "BOB" / "Default_BOB.png")
fat_bob_art = load_art(ASSETS_DIR / "Art" / "BOB" / "Fat_BOB.png")
GD_BOB_art = load_art(ASSETS_DIR / "Art" / "BOB" / "GD_BOB.png")
ghost_bob_art = load_art(ASSETS_DIR / "Art" / "BOB" / "Ghost_BOB.png")
gotta_go_fast_bob_art = load_art(ASSETS_DIR / "Art" / "BOB" / "Gotta go fast_BOB.png")
miner_bob_art = load_art(ASSETS_DIR / "Art" / "BOB" / "Miner_BOB.png")
pumpking_bob_art = load_art(ASSETS_DIR / "Art" / "BOB" / "Pumpking_BOB.png")
slim_bob_art = load_art(ASSETS_DIR / "Art" / "BOB" / "Slim_BOB.png")
technoblade_bob_art = load_art(ASSETS_DIR / "Art" / "BOB" / "Technoblade_BOB.png")
bobs = [default_bob_art, blargh_bob_art, technoblade_bob_art, GD_BOB_art, miner_bob_art, ghost_bob_art, gotta_go_fast_bob_art, pumpking_bob_art, slim_bob_art, fat_bob_art]
spinning_bob_art = default_bob_art.copy()
spinning_bob_angle = 0

#Transforms
crouching_arts = []
for bob in bobs:
    crouching_arts.append(pygame.transform.scale(bob, (120 if bob == fat_bob_art else 100, 50)))

bob_icons = []
for bob in bobs:
    bob_icons.append(pygame.transform.scale2x(bob))


mini_bobs = []
for bob in bobs:
    mini_bobs.append(pygame.transform.scale(bob, (90 if bob == fat_bob_art else 75, 75)))

bob_art = bobs[0]
crouching_art = crouching_arts[0]
bob_icon = bob_icons[0]

#Loading SFX
balcony_creaking_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Balcony creaking.mp3")
click_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Button clicked.mp3")
death_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Death.mp3")
easter_egg_one_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Easter egg one.mp3")
electricity_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Static.mp3")
explosion_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Explosion.mp3")
fire_alarm_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Fire alarm.mp3")
fire_crackling_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Fire crackling.mp3")
hiss_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Hiss.mp3")
jump_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Jump.mp3")
landing_grass_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Landing on grass.mp3")
landing_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Landing.mp3")
laser_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Laser.mp3")
lava_bubbling_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Lava bubbling.mp3")
nomnomnom_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Nom nom nom.mp3")
pumpkings_laugh = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Pumpking's laugh.mp3")
raining_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Raining.mp3")
running_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Running.mp3")
ready_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Ready!.mp3")
shud_down_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Shut down.mp3")
thunder_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Thunder.mp3") 
walking_grass_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Walking on grass.mp3")
walking_stone_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Walking on stone.mp3")
walking_wood_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Walking on wood.mp3")
yay_sfx = pygame.mixer.Sound(ASSETS_DIR / "Music" / "SFX" / "Yay.mp3")

#Channels
creaking_channel = pygame.mixer.Channel(1)
raining_channel = pygame.mixer.Channel(2)
electricity_channel = pygame.mixer.Channel(3)
walking_channel = pygame.mixer.Channel(4)
fire_crackling_channel = pygame.mixer.Channel(5)
lava_channel = pygame.mixer.Channel(6)
laser_channel = pygame.mixer.Channel(7)

#Settings
pause_menu = pygame.Surface((750, 550))
pause_menu.set_alpha(223)
pause_menu.fill((0, 0, 0))
pause_menu_outline = pygame.Rect(25, 25, 750, 550)
play_button = pygame.Rect(350, 250, 100, 100)
exit_button = pygame.Rect(150, 250, 100, 100)
settings_button = pygame.Rect(550, 250, 100, 100)
settings_menu = pygame.Surface((750, 550))
settings_menu.set_alpha(223)
settings_menu.fill((0, 0, 0))
settings_menu_outline = pygame.Rect(25, 25, 750, 550)
settings_exit_button = pygame.Rect(700, 50, 50, 50)
settings_checkboxes = [
    pygame.Rect(600, 150, 50, 50),
    pygame.Rect(600, 210, 50, 50)
]
settings_entries = [
    pygame.Rect(550, 270, 100, 50)
]
entry_active: list[int] = []
new_fps = ""

def open_pause_menu(cursor_pos: tuple[int, int], play_button: pygame.Rect, exit_button: pygame.Rect, settings_button: pygame.Rect, settings_exit_button: pygame.Rect, settings_checkboxes: list[pygame.Rect], settings_entries: list[pygame.Rect], entry_active: list[int]) -> None:
    global settings, game_paused, settings_open
    if game_paused:
        if play_button.collidepoint(cursor_pos):
            game_paused = False
        elif exit_button.collidepoint(cursor_pos):
            pygame.mixer.stop()
            main_menu()
            return
        elif settings_button.collidepoint(cursor_pos):
            settings_open = True

    if settings_open:
        if settings_exit_button.collidepoint(cursor_pos):
            settings_open = False
        for k in range(len(settings_checkboxes)):
            if settings_checkboxes[k].collidepoint(cursor_pos):
                if k in settings["Checked tickboxes"]:
                    settings["Checked tickboxes"].remove(k)
                else:
                    settings["Checked tickboxes"].append(k)
                if k == 0:
                    settings["Epilepsy safety"] = not settings["Epilepsy safety"]
                elif k == 1:
                    settings["Death sfx off"] = not settings["Death sfx off"]
                save_settings(settings)
        for k in range(len(settings_entries)):
            if settings_entries[k].collidepoint(cursor_pos):
                if k in entry_active:
                    entry_active.remove(k)
                else:
                    entry_active.append(k)


#Alpha fade function
def alpha_fade(surface: pygame.Surface, current_alpha: int | None, target_alpha: int, fade_speed: int) -> int:
    if current_alpha is None:
        current_alpha = 0
    
    if current_alpha < target_alpha:
        current_alpha = min(
            int(current_alpha + fade_speed * dt),
            target_alpha
        )
    elif current_alpha > target_alpha:
        current_alpha = max(
            int(current_alpha - fade_speed * dt),
            target_alpha
    )
    surface.set_alpha(int(current_alpha))
    return current_alpha

#Pusling
def pulsing(surface: pygame.Surface) -> pygame.Surface:
    pulse_duration = 0.5
    pulse_amount = 0.15

    pulse_timer = pygame.time.get_ticks() / 1000
    progress = (pulse_timer % pulse_duration) / pulse_duration

    scale = 1 + pulse_amount * (1 - progress)

    new_size = (
        int(surface.get_width() * scale),
        int(surface.get_height() * scale)
    )

    return pygame.transform.scale(surface, new_size)

#Raining function
def raining(dt: float, rain: list[list[int | float]], darkness: pygame.Surface, objects: list[pygame.Rect], transitioning: bool, current_area: str, remainder_time: int, lightning_duration: int, lightning_active: bool, lightning_end_time: int) -> tuple[int, bool, int]:
    global outside
    if not transitioning and current_area == OUTSIDE:
        darkness.set_alpha(150)
    for drop in rain:
        drop[1] += drop[2] * dt
        drop_rect = pygame.Rect(drop[0] - 3, drop[1], 4, drop[3])
        hit_block = any(
            drop_rect.colliderect(block)
            for block in objects
        )
        if hit_block or drop[1] > screen_size[1] - 100:
            drop[0] = random.randint(0, screen_size[0])
            drop[1] = random.randint(-20, -5)
        pygame.draw.line(
            screen,
            (150, 180, 220),
            (drop[0], drop[1]),
            (drop[0] - 3, drop[1] + drop[3]),
            2
        )
    #Lightning logic
    if not transitioning:
        lightning_timer = pygame.time.get_ticks()
        if lightning_timer - remainder_time >= 10000:
            lightning_strike = random.randint(0, 5)
            lightning_backgrounds = [
                lightning1, lightning2, lightning3,
                lightning4, lightning5, lightning6
            ]
            outside = lightning_backgrounds[lightning_strike]
            thunder_sfx.play()
            lightning_active = True
            if current_area not in [BASEMENT, CAVE] and not settings["Epilepsy safety"]:
                darkness.set_alpha(0)
            lightning_end_time = lightning_timer + lightning_duration
            remainder_time = lightning_timer
        if lightning_active and lightning_timer >= lightning_end_time:
            outside = stormy_outside
            lightning_active = False
            if current_area == OUTSIDE:
                darkness.set_alpha(150)
            else:
                darkness.set_alpha(240)
    return remainder_time, lightning_active, lightning_end_time

#Pre-game variables
running = True
level_select_open = False
level_menu_just_opened = False
achievements_open = False
achievements_just_opened = False
icon_kit_open = False
OUTSIDE = "Outside"
BASEMENT = "Basement"
GROUND_FLOOR = "Ground floor"
FIRST_FLOOR = "First floor"
CAVE = "Cave"
CAVE_TOP = "Cave top"
CAVE_BOTTOM = "Cave bottom"
HOUSE = "House"
TOWER = "Tower"
ARENA = "Arena"
current_area = OUTSIDE
current_sub_area = None
transitioning = False
game_paused = False
outside_background_x = 0
cave_background_x = 0
tower_background_y = 0
arena_bg_x = 0

#Inventory
class Inventory:
    def __init__(self):
        self.items = []

    def add(self, item: str) -> None:
        self.items.append(item)

    def remove(self, item: str) -> None:
        if item in self.items:
            self.items.remove(item)

    def has(self, item: str) -> bool:
        return item in self.items
def draw_inventory() -> None:
    if inventory_open:
        screen.blit(inventory_surface, inventory_rect.topleft)
        pygame.draw.rect(screen, (255, 255, 255), inventory_rect, 3)
        screen.blit(inventory_title, inventory_title_rect)
        if len(inventory.items) == 0:
            screen.blit(text_font.render("Nothing in here!", False, (255, 255, 255)), (75, 75))
        else:
            for k in range(len(inventory.items)):
                screen.blit(text_font.render(inventory.items[k], False, (255, 255, 255)), (75, 75 + 50*k))
def open_inventory(event: pygame.event.Event) -> None:
    global inventory_open
    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_e:
            inventory_open = not inventory_open

inventory = Inventory()

#Spikey spikes
class Spike:
    def __init__(self, x: int, y: int, flipped: bool) -> None:
        self.surface = pygame.Surface((100, 100), pygame.SRCALPHA)
        self.flipped = flipped

        pygame.draw.polygon(
            self.surface,
            (255, 255, 255),
            [(100, 0), (100, 100), (0, 100)]
        )

        self.rect = pygame.Rect(33 + x, 47 + y, 34, 46)
        self.image_rect = self.surface.get_rect(topleft=(x, y))
        self.mask = pygame.mask.from_surface(self.surface)

        if flipped:
            self.surface = pygame.transform.flip(self.surface, False, True)
            self.rect.y = 7 + y

#Death animation
class DisintegrationParticle:
    def __init__(self, image: pygame.Surface, x: int, y: int) -> None:
        self.image = image
        self.x = x
        self.y = y
        angle = random.uniform(0, math.tau)
        speed = random.uniform(30, 150)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.lifetime = random.uniform(0.9, 1.7)
        self.age = 0

    def update(self, dt: float) -> None:
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy -= 25 * dt
    def draw(self, screen):
        if self.age >= self.lifetime:
            return
        opacity = int(255 * (1 - self.age / self.lifetime))
        self.image.set_alpha(opacity)
        screen.blit(self.image, (self.x, self.y))
def create_disintegration(image: pygame.Surface, position: tuple[int, int]) -> list[DisintegrationParticle]:
    particles = []
    pixel_size = 4
    for y in range(0, image.get_height(), pixel_size):
        for x in range(0, image.get_width(), pixel_size):
            width = min(pixel_size, image.get_width() - x)
            height = min(pixel_size, image.get_height() - y)
            block = pygame.Surface(
                (width, height),
                pygame.SRCALPHA
            )
            block.blit(image, (0, 0), (x, y, width, height))
            if block.get_bounding_rect().width == 0:
                continue
            particles.append(
                DisintegrationParticle(
                    block,
                    position[0] + x,
                    position[1] + y,
                )
            )
    return particles

#Explosion animation
class Debris:
    def __init__(self, x: int, y: int, image: pygame.Surface) -> None:
        self.image = image
        self.x = x
        self.y = y
        angle = random.uniform(0, math.tau)
        speed = random.uniform(100, 350)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - 150
        self.gravity = 700
        self.lifetime = random.uniform(0.5, 1.2)
        self.age = 0

    def update(self, dt: float) -> None:
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt

    def draw(self, screen: pygame.Surface) -> None:
        if self.age < self.lifetime:
            screen.blit(self.image, (self.x, self.y))
def create_debris(image: pygame.Surface, position: tuple[int, int], pixel_size=4) -> list[Debris]:
    particles = []
    for y in range(0, image.get_height(), pixel_size):
        for x in range(0, image.get_width(), pixel_size):
            width = min(pixel_size, image.get_width() - x)
            height = min(pixel_size, image.get_height() - y)
            block = pygame.Surface((width, height), pygame.SRCALPHA)
            block.blit(image, (0, 0), (x, y, width, height))
            if block.get_bounding_rect().width == 0:
                continue
            particles.append(
                Debris(
                    position[0] + x,
                    position[1] + y,
                    block
                )
            )
    return particles

def ease_out(t: float) -> float:
    return 1 - (1-t) ** 3
def ease_in(t: float) -> float:
    return t ** 3
#Fireball
class Fireball:
    def __init__(self, x: int, lava_y: int, image: pygame.Surface) -> None:
        self.x = x
        self.y = lava_y + 20
        self.image = image
        self.rect = image.get_rect(center=(self.x, self.y))
        self.start_y = lava_y + 20
        self.travel = 200
        self.angle = 0
        self.stage = 0
        self.timer = 0
        self.up_duration = 0.8
        self.spin_start = 0.4
        self.down_duration = 0.5
        self.finished = False

    def update(self, dt: float) -> None:
        self.timer += dt
        if self.stage == 0:
            progress = min(self.timer / self.up_duration, 1)
            self.y = self.start_y - self.travel * ease_out(progress)
            if self.timer >= self.spin_start:
                spin_progress = min((self.timer - self.spin_start)/(self.up_duration - self.spin_start), 1)
                self.angle = -180*spin_progress
            if progress >= 1:
                self.stage = 1
                self.timer = 0
        elif self.stage == 1:
            progress = min(self.timer / self.down_duration, 1)
            self.y = self.start_y - self.travel * (1-ease_in(progress))
            if progress >= 1:
                self.finished = True
    def draw(self, screen: pygame.Surface) -> None:
        rotated_image = pygame.transform.rotate(self.image, self.angle)
        self.rect = rotated_image.get_rect(center=(self.x, self.y))
        screen.blit(rotated_image, self.rect)

#Arena attacks
class Attack:
    def __init__(self, warning_duration: float, attack_duration: float):
        self.warning_duration = warning_duration
        self.attack_duration = attack_duration
        self.timer = 0.0
        self.active = False
        self.finished = False
    def update(self, dt: float) -> None:
        if self.finished:
            return
        self.timer += dt
        if self.timer >= self.warning_duration:
            self.active = True
        if self.timer >= self.warning_duration + self.attack_duration:
            self.active = False
            self.finished = True
            self.timer = 0.0
        if self.active:
            self.update_attack(dt)
    def update_attack(self, dt: float) -> None:
        pass
    def reset(self) -> None:
        self.timer = 0.0
        self.active = False
        self.finished = False

class SphereOfDeath(Attack):
    def __init__(self, centre: tuple[int, int], radius: int, bob):
        super().__init__(0.8, 3.0)
        self.centre = centre
        self.radius = radius
        self.bob = bob
        self.warning_sphere = pygame.Surface((self.radius*2, self.radius*2), pygame.SRCALPHA)
        self.warning_sphere.set_alpha(32)
        self.danger_sphere = pygame.Surface((self.radius*2, self.radius*2), pygame.SRCALPHA)
        self.danger_sphere.set_alpha(64)
        pygame.draw.circle(self.warning_sphere, (255, 0, 0), (self.radius, self.radius), self.radius)
        pygame.draw.circle(self.danger_sphere, (255, 0, 0), (self.radius, self.radius), self.radius)

    def draw(self, screen: pygame.Surface):
        if not self.active:
            self.draw_warning(screen)
        else:
            self.draw_sphere(screen)

    def draw_warning(self, screen: pygame.Surface):
        if 0.0 <= self.timer < 0.1 or 0.4 < self.timer < 0.5:
            screen.blit(self.warning_sphere, (self.centre[0] - self.radius, self.centre[1] - self.radius))

    def draw_sphere(self, screen: pygame.Surface):
        screen.blit(self.danger_sphere, (self.centre[0] - self.radius, self.centre[1] - self.radius))

    def update_attack(self, dt: float) -> None:
        closest_x = max(self.bob.rect.left, min(self.centre[0], self.bob.rect.right))
        closest_y = max(self.bob.rect.top, min(self.centre[1], self.bob.rect.bottom))
        distance = math.hypot(self.centre[0] - closest_x, self.centre[1] - closest_y)
        if distance <= self.radius:
            self.bob.start_death()

    def follow_rect(self, rect: pygame.Rect) -> None:
        self.centre = rect.center

class Laser(Attack):
    def __init__(self, x: float, y: float, length: float, bob):
        super().__init__(0, 3)
        self.x = x
        self.y = y
        self.length = length
        self.bob = bob
        laser_width = 100
        laser_height = 20
        self.image = pygame.Surface((int(length), laser_height), pygame.SRCALPHA)
        for x_pos in range(0, int(length), laser_width):
            self.image.blit(laser_beam_art, (x_pos, 0))
        self.angle = 0.0

    def get_endpoints(self) -> tuple[pygame.Vector2, pygame.Vector2]:
        start = pygame.Vector2(self.x, self.y)
        direction = pygame.Vector2(math.cos(self.angle), math.sin(self.angle))
        end = start + direction*self.length
        return start, end

    def update_attack(self, dt: float) -> None:
        self.angle += (2*math.pi/self.attack_duration)*dt
        self.angle %= (2*math.pi)

        start, end = self.get_endpoints()
        bob_rect = self.bob.rect
        collision_rect = bob_rect.inflate(20, 20)
        if collision_rect.clipline(start, end):
            self.bob.start_death()

    def draw(self, screen: pygame.Surface) -> None:
        if not self.active:
            return
        rotated_laser = pygame.transform.rotate(self.image, -math.degrees(self.angle))
        direction = pygame.Vector2(math.cos(self.angle), math.sin(self.angle))
        laser_rect = rotated_laser.get_rect(center = (round(self.x + (self.length/2)*direction.x), round(self.y + (self.length/2)*direction.y)))
        screen.blit(rotated_laser, laser_rect)

    def reset(self) -> None:
        super().reset()
        self.angle = 0.0

def find_wall_impact_point(smasher: pygame.Rect, direction: pygame.Vector2, arena_walls: list[pygame.Rect]) -> pygame.Vector2:
    direction = direction.normalize()
    last_position = pygame.Vector2(smasher.center)
    for distance in range(1, 2000):
        position = pygame.Vector2(smasher.center) + direction*distance
        test_rect = smasher.copy()
        test_rect.center = (round(position.x), round(position.y))
        if any(test_rect.colliderect(wall) for wall in arena_walls):
            return last_position
        last_position = position
    return last_position

class Smash(Attack):
    def __init__(self, smasher: pygame.Rect, smashee: pygame.Rect, bob_is_flying: bool, arena_walls: list[pygame.Rect]):
        super().__init__(0, 2)
        self.smasher = smasher
        self.smashee = smashee.copy()
        self.startpos = pygame.Vector2(smasher.center)
        self.endpos = pygame.Vector2(smashee.center)
        if bob_is_flying:
            direction = self.endpos - self.startpos
            if direction.length_squared() > 0:
                self.endpos = find_wall_impact_point(smasher, direction, arena_walls)
        self.elapsed = 0.0

    def update_attack(self, dt: float) -> None:
        self.elapsed += dt
        half_duration = self.attack_duration/2
        if self.elapsed < half_duration:
            t = self.elapsed / half_duration
            position = self.startpos.lerp(self.endpos, ease_out(t))
        else:
            t = min((self.elapsed - half_duration) / half_duration, 1.0)
            position = self.endpos.lerp(self.startpos, ease_in(t))
        self.smasher.center = (round(position.x), round(position.y))

    def reset(self) -> None:
        super().reset()
        self.elapsed = 0.0
        self.smasher.center = (round(self.startpos.x), round(self.startpos.y))


#BOB
class BOB:
    def __init__(self, x: int, y: int) -> None:
        self.rect = pygame.Rect(x, y, 75, 100)
        self.normal_hitbox_height = 100
        self.crouch_hitbox_height = 50
        self.velocity_y = 0
        self.jump_speed = 900
        self.gravity = 2880
        self.on_ground = False
        self.isCrouching = False
        self.y = float(self.rect.y)
        self.art = bob_art
        self.jetpack_on = False
        self.jetpack_thrust = 5000
        self.jetpack_max_rise_speed = -700
        self.jetpack_max_fall_speed = 900
        self.jetpack_flame = jetpack_off
        self.dying = False
        self.death_particles = []

    def movement(self, dt: float, key: pygame.key.ScancodeWrapper, collisions: list[pygame.Rect], passable_gameplay: list[pygame.Rect], game_paused: bool, current_area: str) -> None:
        if game_paused or self.dying:
            return
        
        crouch_request = (
            key[pygame.K_s]
            and self.on_ground
            and self.velocity_y == 0
            and not self.jetpack_on
        )
        if crouch_request:
            self.isCrouching = True
        else:
            standing_box = self.rect.copy()
            standing_box.height = self.normal_hitbox_height
            standing_box.bottom = self.rect.bottom
            blocked_above = any(
                standing_box.colliderect(rect)
                for rect in collisions
            )
            if not blocked_above:
                self.isCrouching = False
        old_bottom = self.rect.bottom
        if self.isCrouching:
            self.rect.height = self.crouch_hitbox_height
        else:
            self.rect.height = self.normal_hitbox_height
        self.rect.bottom = old_bottom
        self.y = float(self.rect.y)

        if self.jetpack_on and key[pygame.K_w]:
            self.velocity_y -= self.jetpack_thrust*dt

        elif key[pygame.K_w] and self.on_ground and not self.isCrouching:
            self.velocity_y = -self.jump_speed
            self.on_ground = False
            jump_sfx.play()

        previous = self.rect.copy()
        self.velocity_y += self.gravity * dt
        if self.jetpack_on:
            self.velocity_y = max(self.jetpack_max_rise_speed, min(self.velocity_y, self.jetpack_max_fall_speed))
        self.y += self.velocity_y * dt
        if not self.jetpack_on or not key[pygame.K_w]:
            self.jetpack_flame = jetpack_off
        else:
            speed = abs(self.velocity_y)
            if speed < 250:
                self.jetpack_flame = jetpack_small
            elif speed < 500:
                self.jetpack_flame = jetpack_medium
            else:
                self.jetpack_flame = jetpack_large
        self.rect.y = round(self.y)
        was_on_ground = self.on_ground
        self.on_ground = False
        for rect in collisions:
            if not self.rect.colliderect(rect):
                continue
            if self.velocity_y >= 0 and previous.bottom <= rect.top:
                self.rect.bottom = rect.top
                self.y = float(self.rect.y)
                self.velocity_y = 0
                self.on_ground = True
            elif self.velocity_y < 0 and previous.top >= rect.bottom:
                self.rect.top = rect.bottom
                self.y = float(self.rect.y)
                self.velocity_y = 0
        if self.velocity_y >= 0:
            for rect in passable_gameplay:
                if self.rect.colliderect(rect) and previous.bottom <= rect.top:
                    self.rect.bottom = rect.top
                    self.y = float(self.rect.y)
                    self.velocity_y = 0
                    self.on_ground = True

        if self.rect.bottom >= screen_size[1] - 100 and current_area == OUTSIDE:
            self.rect.bottom = screen_size[1] - 100
            self.y = float(self.rect.y)
            self.velocity_y = 0
            self.on_ground = True

        if self.on_ground and not was_on_ground and previous.bottom < self.rect.bottom:
            landing_sfx.play()

    def draw(self, screen: pygame.Surface) -> None:
        if self.isCrouching:
            self.art = crouching_art
        else:
            self.art = bob_art
        art_x = self.rect.centerx - self.art.get_width() // 2
        art_y = self.rect.bottom - self.art.get_height()
        if self.jetpack_on:
            screen.blit(self.jetpack_flame, (art_x, art_y + 12))
        screen.blit(self.art, (art_x, art_y))
        if self.jetpack_on:
            screen.blit(jetpack_front_bit, (art_x, art_y))

    def start_death(self) -> None:
        if self.dying:
            return
        self.death_particles = create_disintegration(bob_art, self.rect.topleft)
        if settings["Death sfx off"]:
            death_sfx.play()
        self.dying = True
    def update_death(self, dt: float, screen: pygame.Surface) -> None | bool:
        if not self.dying:
            return False
        for particle in self.death_particles:
            particle.update(dt)
            particle.draw(screen)
        self.death_particles = [
            p for p in self.death_particles
            if p.age < p.lifetime
        ]
        return len(self.death_particles) == 0
    def respawn(self, position: tuple[int, int]) -> None:
        self.rect.topleft = position
        self.rect.height = self.normal_hitbox_height
        self.y = float(self.rect.y)

        self.velocity_y = 0
        self.on_ground = True
        self.isCrouching = False

        self.dying = False
        self.death_particles = []

def level_one():
    global running, dt, raining_channel
    global outside, rotated_left_not_pressed_button_art, breaker_box_off, outside_background_x, hue_shift, spinning_technoblade, spinning_technoblade_angle
    global settings, new_fps, levels_unlocked, achievements, settings_open, game_paused
    global current_area, inventory_open, inventory_surface, inventory_rect

    outside = load_background(ASSETS_DIR / "Art" / "Backgrounds" / "Outside.png", screen_size)

    #Objects
    darkness = pygame.Surface((800, 600))
    darkness.fill((0, 0, 0))
    darkness.set_alpha(100)


    wall0 = [
        pygame.Rect(2000, 0, 100, 100),
        pygame.Rect(2000, 100, 100, 100),
        pygame.Rect(2000, 200, 100, 100),
        pygame.Rect(2000, 300, 100, 100),
        pygame.Rect(2000, 400, 100, 100)
    ]
    button = pygame.Rect(1300, 413, 40, 74)
    passable_gameplay = [
        pygame.Rect(2200, 400, 100, 20),
        pygame.Rect(2200, 300, 100, 20)
    ]
    gameplay = [
        pygame.Rect(800, 200, 100, 100),
        pygame.Rect(900, 200, 100, 100),
        pygame.Rect(700, 300, 100, 100),
        pygame.Rect(800, 300, 100, 100),
        pygame.Rect(900, 300, 100, 100),
        pygame.Rect(600, 400, 100, 100),
        pygame.Rect(700, 400, 100, 100),
        pygame.Rect(800, 400, 100, 100),
        pygame.Rect(900, 400, 100, 100),

        pygame.Rect(1200, 400, 100, 100),
        pygame.Rect(1200, 300, 100, 100),
        pygame.Rect(1300, 300, 100, 100),
        pygame.Rect(1400, 300, 100, 100),
        pygame.Rect(1500, 300, 100, 100),
        pygame.Rect(1600, 300, 100, 100),
        pygame.Rect(1700, 300, 100, 100), 
        pygame.Rect(1500, 150, 100, 100), 
        pygame.Rect(1600, 150, 100, 100),
        pygame.Rect(1700, 150, 100, 100),
        pygame.Rect(1700, 50, 100, 100),
        pygame.Rect(1700, -50, 100, 100),

        pygame.Rect(2300, 200, 100, 100),
        pygame.Rect(2400, 200, 100, 100),
        pygame.Rect(2500, 200, 100, 100),
        pygame.Rect(2600, 200, 100, 100),
        pygame.Rect(2300, 300, 100, 100),
        pygame.Rect(2400, 300, 100, 100),
        pygame.Rect(2500, 300, 100, 100),
        pygame.Rect(2600, 300, 100, 100),
        pygame.Rect(2300, 400, 100, 100),
        pygame.Rect(2400, 400, 100, 100),
        pygame.Rect(2500, 400, 100, 100),
        pygame.Rect(2600, 400, 100, 100),

    ]
    gameplay.extend(wall0)

    entrance = [
        pygame.Rect(4000, 0, 100, 100),
        pygame.Rect(4000, 100, 100, 100),
        pygame.Rect(4000, 200, 100, 100),
    ]
    door = pygame.Rect(4000, 300, 100, 200)
    balcony = [
        pygame.Rect(3800, 200, 100, 100),
        pygame.Rect(3900, 200, 100, 100)
    ]
    floor = [
        pygame.Rect(100*k, 500, 100, 100)
        for k in range(24)
        if k != 22
    ]
    ceiling = [
        pygame.Rect(100*k, -1000, 100, 100)
        for k in range(24)
        if k != 22
    ]
    cobblestone_floor = [
        pygame.Rect(100 * k, 1100, 100, 100)
        for k in range(24)
    ]
    cobblestone_floor.append(pygame.Rect(1000, 1200, 100, 100))
    fireplace = pygame.Rect(3600, 400, 100, 100)
    fireplace_chimney = [
        pygame.Rect(3640, 300, 20, 100),
        pygame.Rect(3640, 200, 20, 100),
        pygame.Rect(3640, 100, 20, 100),
        pygame.Rect(3640, 0, 20, 100)
    ]
    chair = [
        pygame.Rect(3450, 300, 100, 200),
        pygame.Rect(4300, 300, 100, 200)
    ]
    other_chair = [
        pygame.Rect(3750, 300, 100, 200),
        pygame.Rect(4600, 300, 100, 200)
    ]
    tome = pygame.Rect(5700, 400, 100, 100)
    dining_table = pygame.Rect(4375, 400, 150, 100)
    cupboards = [
        pygame.Rect(5100, 300, 100, 200),
        pygame.Rect(5100, 100, 100, 100)
    ]
    ghosts = [
        pygame.Rect(5600, 300, 70, 90),
        pygame.Rect(5700, 300, 70, 90),
        pygame.Rect(900, -200, 70, 90)
    ]
    other_ghosts = [
        pygame.Rect(5800, 300, 70, 90),
        pygame.Rect(5900, 300, 70, 90)
    ]
    light_bulb = pygame.Rect(375, 100, 50, 50)
    stove = pygame.Rect(5000, 400, 100, 100)
    elevator = pygame.Rect(5500, 400, 100, 100)
    elevator_floor = pygame.Rect(5500, 480, 100, 20)
    basement_parkour = [
        pygame.Rect(2000, 1000, 100, 100),
        pygame.Rect(1900, 1000, 100, 100),
        pygame.Rect(1700, 1000, 100, 100),
        pygame.Rect(1700, 900, 100, 100),
        pygame.Rect(1950, 800, 100, 100),
        pygame.Rect(2050, 700, 100, 100),
        pygame.Rect(2000, 550, 100, 100),
        pygame.Rect(1700, 760, 50, 50),
        pygame.Rect(1600, 800, 100, 100),

        pygame.Rect(1500, 800, 100, 100),
        pygame.Rect(1400, 800, 100, 100),
        pygame.Rect(1300, 700, 50, 50),
        pygame.Rect(1350, 700, 50, 50),
        pygame.Rect(1250, 700, 50, 50),
        pygame.Rect(1350, 600, 50, 50),
        pygame.Rect(1200, 800, 50, 50),
        pygame.Rect(1200, 1000, 100, 100),
        pygame.Rect(1250, 950, 50, 50),
        pygame.Rect(1400, 800, 100, 100),
        pygame.Rect(1400, 1000, 100, 100),
        pygame.Rect(1100, 1000, 100, 100),
        pygame.Rect(1000, 900, 100, 100),
        pygame.Rect(900, 800, 100, 100),
        pygame.Rect(800, 700, 100, 100),

        pygame.Rect(700, 700, 100, 100),
        pygame.Rect(650, 800, 50, 50),
        pygame.Rect(600, 900, 100, 100),
        pygame.Rect(600, 1000, 100, 100),
        pygame.Rect(300, 900, 100, 100),
        pygame.Rect(300, 1000, 100, 100),
        pygame.Rect(100, 800, 100, 100),
        pygame.Rect(100, 900, 100, 100),
        pygame.Rect(100, 1000, 100, 100)
    ]
    breaker_box = pygame.Rect(0, 700, 100, 100)
    coal = pygame.Rect(5500, 400, 100, 100)
    lighter = pygame.Rect(5500, 300, 11, 45)
    chicken = pygame.Rect(5500, 300, 100, 100)
    place_chicken_rect = pygame.Rect(4375, 300, 150, 10)
    beds = [
        pygame.Rect(200, -500, 400, 400),
        pygame.Rect(1000, -500, 400, 400),
        pygame.Rect(1800, -500, 400, 400)
    ]
    blargh = pygame.Rect(25, -250, 150, 150)
    house = [fireplace, tome, dining_table, stove, blargh, chicken, place_chicken_rect]
    house.extend(fireplace_chimney + chair + other_chair + floor + ceiling + cupboards + beds + ghosts + other_ghosts)
    basement = [elevator, elevator_floor, breaker_box]
    basement.extend(cobblestone_floor + basement_parkour)

    raining_area = pygame.Rect(3000, 0, 10, 600)
    camera_change = pygame.Rect(3670, 0, 10, 600)
    transition_rect = pygame.Rect(4200, 0, 10, 600)
    house_wall_left = pygame.Rect(4500, -600, 10, 1800)
    house_wall_right = pygame.Rect(5000, -600, 10, 1800)
    move_left_in_house = pygame.Rect(4500, 0, 10, 600)
    move_right_in_house = pygame.Rect(5300, 0, 10, 600)
    basement_switch = pygame.Rect(5200, 600, 100, 10)
    fire_alarm_check = pygame.Rect(5600, 0, 10, 600)

    house.append(house_wall_left)
    house.append(house_wall_right)
    house.append(fire_alarm_check)
    basement.append(basement_switch)

    #BOB
    bob = BOB(300, 400)
    house.append(bob.rect)

    inventory_surface = pygame.Surface((750, 550))
    inventory_surface.set_alpha(223)
    inventory_surface.fill((0, 0, 0))
    inventory_rect = pygame.Rect(25, 25, 750, 550)

    vibing_original = pygame.Surface((800, 600))
    vibing_original.fill((255, 0, 0))
    spinning_technoblade = pygame.Rect(650, 50, 64, 128)
    main_tecnoblade = pygame.Rect(200, 200, 192, 384)

    #Pre-main loop variables
    current_area = OUTSIDE
    isRaining = False
    rain = []
    for k in range(150):
        x = random.randint(0, screen_size[0])
        y = random.randint(0, 100)
        speed = random.randint(480, 900)
        length = random.randint(8, 18)
        rain.append([x, y, speed, length])
    clicked = False
    remainder_time = pygame.time.get_ticks() + 5000
    lightning_duration = 200
    lightning_active = False
    lightning_end_time = 0
    camera_locked = False
    transitioning = False
    game_paused = False
    settings_open = False
    walking_paused = False
    balcony_falling = False
    balcony_fall_distance = 0
    balcony_fell = False
    creaking_played = False
    isStart_of_fadeSet = False
    has_bob_moved_after_transition = False
    inventory_open = False
    pygame.mixer.music.set_endevent(pygame.USEREVENT + 1)
    tribute_finished = False
    coal_was_in_inventory = False
    lighter_was_in_inventory = False
    fireplace_state = "Closed"
    previous_fireplace_state = "Closed"
    current_fireplace_art = fireplace_closed_art
    chicken_in_oven = True
    chicken_on_stove = False
    chicken_is_cooked = False
    cooking_start = None
    eating_chicken = False
    can_eat = False
    eaten = False
    current_stove_art = stove_closed_art
    lights_on = False
    elevator_moving = False
    elevator_move_distance = 0
    elevator_speed = 180
    cupboard_open = False
    fire_alarm_on = False
    tome_opened = False
    dialogue_active = False
    dialogue_stage = 0
    completed = False
    time_since_completed_checked = False

    #Main loop
    while running:

        #Timing
        dt_ms = clock.tick(settings["FPS"])
        dt = dt_ms / 1000

        #If game is quit
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            #Tribute finished
            if event.type == pygame.USEREVENT + 1 and current_area == BASEMENT:
                tribute_finished = True
                pygame.mixer.music.stop()
                for k in range(pygame.mixer.get_num_channels()):
                    pygame.mixer.Channel(k).set_volume(1)

            #Menu buttons
            elif event.type == pygame.MOUSEBUTTONDOWN:
                cursor_pos = pygame.mouse.get_pos()
                open_pause_menu(cursor_pos, play_button, exit_button, settings_button, settings_exit_button, settings_checkboxes, settings_entries, entry_active)
            
            #Not WASD key presses
            elif event.type == pygame.KEYDOWN:

                #FPS entry
                if settings_open and 0 in entry_active:
                    if event.key == pygame.K_RETURN:
                        try:
                            int(new_fps)
                            if 1 <= int(new_fps) <= 240:
                                settings["FPS"] = int(new_fps)
                            new_fps = ""
                            entry_active.remove(0)
                        except ValueError:
                            new_fps = ""
                    elif event.key == pygame.K_BACKSPACE:
                        new_fps = new_fps[:-1]
                    elif event.unicode.isdigit():
                        if len(new_fps) < 3:
                            new_fps += event.unicode
                    save_settings(settings)

                #Pause the game
                if event.key == pygame.K_ESCAPE:
                    game_paused = True

                #Inventory
                open_inventory(event)

                #Interactions
                if event.key == pygame.K_f:

                    #Button interaction
                    if bob.rect.colliderect(button) and not clicked:
                        for rect in wall0:
                            if rect in gameplay:
                                gameplay.remove(rect)
                        wall0.clear()
                        rotated_left_not_pressed_button_art = rotated_left_pressed_button_art
                        click_sfx.play()
                        clicked = True

                    #Fireplace interaction
                    if bob.rect.colliderect(fireplace):
                        if inventory.has("Lighter") and fireplace_state == "Contains Coal":
                            current_fireplace_art = fireplace_lit_art
                            fireplace_state = "Lit"
                            previous_fireplace_state = fireplace_state
                            inventory.remove("Lighter")
                        elif inventory.has("Coal") and fireplace_state == "Open":
                            current_fireplace_art = fireplace_with_coal_art
                            fireplace_state = "Contains Coal"
                            previous_fireplace_state = fireplace_state
                            inventory.remove("Coal")
                        elif fireplace_state != "Closed":
                            current_fireplace_art = fireplace_closed_art
                            fireplace_state = "Closed"
                        elif fireplace_state not in ["Contains Coal", "Lit"]:
                            if previous_fireplace_state == "Lit":
                                current_fireplace_art = fireplace_lit_art
                                fireplace_state = "Lit"
                                previous_fireplace_state = fireplace_state
                            elif previous_fireplace_state == "Contains Coal":
                                current_fireplace_art = fireplace_with_coal_art
                                fireplace_state = "Contains Coal"
                                previous_fireplace_state = fireplace_state
                            else:
                                current_fireplace_art = fireplace_open_art
                                fireplace_state = "Open"

                    #Stove interaction
                    if bob.rect.colliderect(stove):
                        if current_stove_art == stove_open_art and not inventory.has("Chicken"):
                            chicken_in_oven = False
                        elif current_stove_art == stove_cooking_art and inventory.has("Chicken"):
                            chicken_on_stove = True
                            inventory.remove("Chicken")
                        else:
                            current_stove_art = stove_open_art if current_stove_art == stove_closed_art else (stove_cooking_art if current_stove_art == stove_open_art else stove_closed_art)

                    #Put chicken on the table
                    if bob.rect.colliderect(place_chicken_rect) and chicken_is_cooked and inventory.has("Cooked Chicken"):
                        inventory.remove("Cooked Chicken")
                        chicken.topleft = (dining_table.x + 25, dining_table.y - 100)
                        can_eat = True

                    #Breaker box interaction
                    if bob.rect.colliderect(breaker_box) and not lights_on:
                        breaker_box_off = breaker_box_on
                        electricity_channel.play(electricity_sfx, -1)
                        lights_on = True

                    #Open cupboard
                    for rect in cupboards:
                        if bob.rect.colliderect(rect):
                            cupboard_open = True
                            for k in range(len(cupboards)):
                                cupboards[k].topleft = (600, 100 + 200*k)
                            coal.topleft = (620, 250)
                            lighter.topleft = (650, 250)

                    #Talk to Blargh
                    if bob.rect.colliderect(blargh):
                        if fire_alarm_on:
                            if not dialogue_active:
                                dialogue_active = True
                                dialogue_stage = 1

                    if bob.rect.colliderect(tome):
                        tome_opened = not tome_opened

                if dialogue_active:
                    if dialogue_stage == 1:
                        if event.key == pygame.K_1:
                            dialogue_stage = 2
                            dialogue_active = False
                            completed = True

                        elif event.key == pygame.K_2:
                            dialogue_active = False
                            dialogue_stage = 0

                #Go up in elevator
                elif event.key == pygame.K_UP:
                    if bob.rect.colliderect(elevator):
                        if lights_on:
                            if not elevator_moving:
                                if current_area == BASEMENT:
                                    elevator_move_distance = 0
                                    elevator_speed = 180
                                    elevator_moving = True

                                elif current_area == GROUND_FLOOR:
                                    elevator_move_distance = 0
                                    elevator_speed = 180
                                    elevator_moving = True

                #Go down in elevator
                elif event.key == pygame.K_DOWN:
                    if bob.rect.colliderect(elevator):
                        if lights_on:
                            if not elevator_moving:
                                if current_area == FIRST_FLOOR:
                                    elevator_move_distance = 0
                                    elevator_speed = -180
                                    elevator_moving = True

                                elif current_area == GROUND_FLOOR:
                                    elevator_move_distance = 0
                                    elevator_speed = -180
                                    elevator_moving = True

        def elevator_arrived() -> None:
            nonlocal elevator_moving
            global current_area
            elevator_moving = False
            if elevator_speed > 0:
                if current_area == BASEMENT:
                    current_area = GROUND_FLOOR
                elif current_area == GROUND_FLOOR:
                    current_area = FIRST_FLOOR
            elif elevator_speed < 0:
                if current_area == FIRST_FLOOR:
                    current_area = GROUND_FLOOR
                elif current_area == GROUND_FLOOR:
                    current_area = BASEMENT

        # Moving the elevator
        if elevator_moving:
            move_y = elevator_speed * dt
            if elevator_speed > 0:
                move_y = round(min(elevator_speed * dt, 600 - elevator_move_distance))
            else:
                move_y = round(max(elevator_speed * dt, -600 - elevator_move_distance))
            elevator.y -= move_y
            elevator_floor.y -= move_y
            bob.rect.y -= move_y
            bob.y = float(bob.rect.y)
            elevator_move_distance += move_y
            if abs(elevator_move_distance) >= 600:
                elevator_arrived()
                if elevator_speed > 0:
                    for rect in house:
                        if rect not in floor and rect not in ceiling:
                            rect.move_ip(0, 600)
                            if rect == bob.rect:
                                rect.move_ip(0, -100)
                    elevator.move_ip(0, 600)
                    elevator_floor.move_ip(0, 600)
                    for rect in basement_parkour:
                        rect.move_ip(0, 600)
                    for rect in cobblestone_floor:
                        rect.move_ip(0, 600)
                    breaker_box.move_ip(0, 600)
                elif elevator_speed < 0:
                    for rect in house:
                        if rect not in floor and rect not in ceiling:
                            rect.move_ip(0, -600)
                            if rect == bob.rect:
                                rect.move_ip(0, 100)
                    elevator.move_ip(0, -600)
                    elevator_floor.move_ip(0, -600)
                    for rect in basement_parkour:
                        rect.move_ip(0, -600)
                    for rect in cobblestone_floor:
                        rect.move_ip(0, -600)
                    breaker_box.move_ip(0, -600)

        #Fire crackling sfx
        if ((current_fireplace_art == fireplace_lit_art) ^ (current_stove_art == stove_cooking_art)) and not fire_crackling_channel.get_busy():
            fire_crackling_channel.play(fire_crackling_sfx, loops=-1)

        #Chicken on stove
        if chicken_on_stove and cooking_start is None:
            cooking_start = pygame.time.get_ticks()
        if cooking_start is not None and not chicken_is_cooked:
            if pygame.time.get_ticks() - cooking_start >= 60000:
                chicken_is_cooked = True
                ready_sfx.play()

        #Eating
        if eating_chicken:
            nomnomnom_sfx.play()
            eaten = True
            can_eat = False
            eating_chicken = False
            achievements["thechickenistasty"] = True
            unlock_achievement(achievements)

        #Detects which key was pressed
        key = pygame.key.get_pressed()

        collisions = (gameplay + balcony + floor + ceiling + [cobblestone_floor[k] for k in range(len(cobblestone_floor)) if k != 10] + basement_parkour + [dining_table, elevator_floor])

        bob.movement(dt, key, collisions, passable_gameplay, game_paused, current_area)

        #Object interactions
        if bob.rect.colliderect(camera_change):
            camera_locked = True
        if bob.rect.colliderect(transition_rect):
            transitioning = True
            walking_channel.stop()
            if not creaking_played:
                creaking_played = True
                creaking_channel.play(balcony_creaking_sfx)
            if not creaking_channel.get_busy():
                balcony_falling = True
            if balcony_fell:
                alpha_fade(darkness, darkness.get_alpha(), 255, 240)
                if not isStart_of_fadeSet:
                    start_of_fade = pygame.time.get_ticks()
                    isStart_of_fadeSet = True
                if pygame.time.get_ticks() - start_of_fade >= 3000:
                    current_area = GROUND_FLOOR
                    fireplace.topleft = (400, 400)
                    tome.topleft = (100, 400)
                    chair[0].topleft = (250, 300)
                    chair[1].topleft = (1050, 300)
                    other_chair[0].topleft = (550, 300)
                    other_chair[1].topleft = (1400, 300)
                    dining_table.topleft = (1175, 400)
                    cupboards[0].topleft = (2300, 300)
                    cupboards[1].topleft = (2300, 100)
                    stove.topleft = (1600, 400)
                    move_left_in_house.topleft = (-100, 0)
                    move_right_in_house.topleft = (890, 0)
                    house_wall_left.topleft = (-10, -600)
                    house_wall_right.topleft = (2410, -600)
                    basement_switch.topleft = (2200, 600)
                    elevator.topleft = (2200, 400)
                    elevator_floor.topleft = (2200, 180)
                    coal.topleft = (2200, 400)
                    lighter.topleft = (2245, 340)
                    chicken.topleft = (1600, 300)
                    place_chicken_rect.topleft = (1175, 390)
                    fire_alarm_check.topleft = (800, 0)
                    ghosts[0].topleft = (280, 300)
                    ghosts[1].topleft = (1080, 300)
                    other_ghosts[0].topleft = (520, 300)
                    other_ghosts[1].topleft = (1370, 300)
                    for k in range(len(fireplace_chimney)):
                        fireplace_chimney[k].topleft = (440, 312 - 100*k)
                    for k in range(len(ceiling)):
                        if k == 22:
                            ceiling[k].topleft = (2300, 0)
                        else:
                            ceiling[k].topleft = (100*k, 0)
                    alpha_fade(darkness, darkness.get_alpha(), 240, 1200)
                    transitioning = False
                    entrance.clear()
                    balcony.clear()
        if bob.rect.colliderect(basement_switch) and current_area != BASEMENT and not lights_on:
            for rect in house:
                rect.move_ip(0, -600)
            for rect in cobblestone_floor:
                rect.move_ip(0, -600)
            elevator_floor.move_ip(0, 300)
            for rect in basement_parkour:
                rect.move_ip(0, -600)
            breaker_box.move_ip(0, -600)
            current_area = BASEMENT
        if bob.rect.colliderect(coal) and not inventory.has("Coal"):
            inventory.add("Coal")
            coal_was_in_inventory = True
        if bob.rect.colliderect(lighter) and not inventory.has("Lighter"):
            inventory.add("Lighter")
            lighter_was_in_inventory = True
        if not chicken_in_oven and bob.rect.colliderect(chicken) and not inventory.has("Chicken") and not inventory.has("Cooked Chicken") and not eaten:
            if chicken_is_cooked:
                inventory.add("Cooked Chicken")
            else:
                inventory.add("Chicken")
        if bob.rect.colliderect(fire_alarm_check) and not fire_alarm_on and fireplace_state == "Lit":
            fire_alarm_sfx.play(-1)
            fire_alarm_on = True
        if bob.rect.colliderect(cobblestone_floor[10]) and not pygame.mixer.music.get_busy() and not tribute_finished:
            pygame.mixer.stop()
            for k in range(pygame.mixer.get_num_channels()):
                pygame.mixer.Channel(k).set_volume(0)
            pygame.mixer.music.load(ASSETS_DIR / "Music" / "Songs" / "Pixel Pig.mp3")
            pygame.mixer.music.play()
        if tribute_finished:
            if pygame.Rect(300, 400, 100, 100) in basement_parkour:
                basement_parkour.remove(pygame.Rect(300, 400, 100, 100))
            achievements["TechnoBlade never dies"] = True
            unlock_achievement(achievements)

        #Left-Right movement
        scroll_x = 0
        actual_scroll_x = 0
        if not transitioning and not game_paused and not pygame.mixer.music.get_busy():
            if key[pygame.K_a]:
                scroll_x = round(420 * dt)
            elif key[pygame.K_d]:
                scroll_x = round(-420 * dt)
            isMoving = (key[pygame.K_a] or key[pygame.K_d]) and not transitioning and not game_paused
            if isMoving:
                if current_area == OUTSIDE and bob.rect.bottom >= screen_size[1] - 100:
                    sound_to_play = walking_grass_sfx
                elif current_area == GROUND_FLOOR or bob.rect.bottom < screen_size[1] - 100:
                    sound_to_play = walking_wood_sfx
                else:
                    sound_to_play = walking_stone_sfx
                if walking_channel.get_sound() != sound_to_play:
                    walking_channel.stop()
                    walking_channel.play(sound_to_play, loops=-1)
                    walking_paused = False
                elif walking_paused:
                    walking_channel.unpause()
                    walking_paused = False
                elif not walking_channel.get_busy():
                    walking_channel.play(sound_to_play, loops=-1)
            else:
                if not walking_paused:
                    walking_channel.pause()
                    walking_paused = True
            if scroll_x != 0 or transitioning or game_paused:
                if camera_locked :
                    future_hitbox = bob.rect.move(-scroll_x, 0)
                    if not any(future_hitbox.colliderect(rect) for rect in gameplay + balcony + entrance + floor + cobblestone_floor + basement_parkour + [dining_table] + [house_wall_right] + [house_wall_left] + [elevator_floor]):
                        bob.rect.x -= scroll_x
                    if bob.rect.colliderect(move_left_in_house):
                        if can_eat and not eaten:
                            eating_chicken = True
                        for rect in house:
                            rect.move_ip(800, 0)
                        for rect in basement:
                            rect.move_ip(800, 0)
                    elif bob.rect.colliderect(move_right_in_house):
                        if can_eat and not eaten:
                            eating_chicken = True
                        for rect in house:
                            rect.move_ip(-800, 0)
                        for rect in basement:
                            rect.move_ip(-800, 0)
                else:
                    can_scroll = True
                    for rect in gameplay:
                        future_rect = rect.move(scroll_x, 0)
                        if bob.rect.colliderect(future_rect):
                            can_scroll = False
                            break
                    if can_scroll:

                        for rect in gameplay + [button] + passable_gameplay + entrance + balcony + [raining_area] + [door] + [camera_change] + [transition_rect]:
                            rect.move_ip(scroll_x, 0)
                        instruction_jump_rect.x += scroll_x
                        instruction_move_rect.x += scroll_x
                        instruction_crouch_rect.x += scroll_x
                        instruction_interact_rect.x += scroll_x
                        instruction_open_inventory_rect.x += scroll_x
                        actual_scroll_x = scroll_x

        #Falling balcony logic
        if balcony_falling:
            fall_speed = 180
            move_y = round(min(fall_speed * dt, 200 - balcony_fall_distance))
            for rect in balcony:
                rect.y += move_y
            balcony_fall_distance += move_y
            if balcony_fall_distance >= 200:
                balcony_falling = False
                balcony_fell = True
                landing_grass_sfx.play()

        #Draw background(s)
        outside_background_x = scroll_background(outside, outside_background_x, actual_scroll_x)
        if isRaining:
            remainder_time, lightning_active, lightning_end_time = raining(dt, rain, darkness, gameplay + passable_gameplay + balcony, transitioning, current_area, remainder_time, lightning_duration, lightning_active, lightning_end_time)
        if current_area == GROUND_FLOOR or current_area == FIRST_FLOOR:
            screen.blit(creepy_house, (0, 0))
        if current_area == BASEMENT:
            screen.blit(basement_bg, (0, 0))

        #Drawing Outside art on screen
        screen.blit(instruction_jump, instruction_jump_rect)
        screen.blit(instruction_move, instruction_move_rect)
        screen.blit(instruction_crouch, instruction_crouch_rect)
        screen.blit(instruction_interact, instruction_interact_rect)
        screen.blit(instruction_open_inventory, instruction_open_inventory_rect)
        screen.blit(rotated_left_not_pressed_button_art, button.topleft)
        for rect in gameplay + entrance:
            screen.blit(crate, rect.topleft)
        for rect in passable_gameplay:
            screen.blit(passable_art, rect.topleft)
        for rect in balcony:
            screen.blit(balcony_art, rect.topleft)
        if current_area == OUTSIDE:
            screen.blit(door_art, door.topleft)

        #Activate raining
        if bob.rect.colliderect(raining_area) and not isRaining:
            if not raining_channel.get_busy():
                raining_channel.play(raining_sfx, loops=-1)
            outside = stormy_outside
            isRaining = True

        #Drawing house art and doing other housey things
        if current_area == GROUND_FLOOR:
            if not has_bob_moved_after_transition:
                bob.rect.move_ip(-600, 0)
                has_bob_moved_after_transition = True
            screen.blit(current_fireplace_art, fireplace.topleft)
            screen.blit(tome_art, tome.topleft)
            screen.blit(dining_table_art, dining_table.topleft)
            screen.blit(current_stove_art, stove.topleft)
            for rect in chair:
                screen.blit(chair_art, rect.topleft)
            for rect in other_chair:
                screen.blit(other_chair_art, rect.topleft)
            for rect in fireplace_chimney:
                screen.blit(fireplace_chimney_art, rect.topleft)
            for rect in cupboards:
                if not cupboard_open:
                    screen.blit(cupboard_closed_art, rect.topleft)
                else:
                    screen.blit(cupboard_open_art, rect.topleft)
            if cupboard_open:
                if not inventory.has("Coal") and not coal_was_in_inventory:
                    screen.blit(coal_art, coal.topleft)
                if not inventory.has("Lighter") and not lighter_was_in_inventory:
                    screen.blit(lighter_art, lighter.topleft)
            if not chicken_in_oven and not eaten:
                if not inventory.has("Chicken") and not inventory.has("Cooked Chicken"):
                    if chicken_is_cooked:
                        screen.blit(cooked_chicken_art, chicken.topleft)
                    elif chicken_on_stove:
                        screen.blit(raw_chicken_art, chicken.topleft)
                    else:
                        screen.blit(raw_chicken_on_tray_art, chicken.topleft)
            for rect in floor + ceiling:
                screen.blit(floorboard_art, rect.topleft)

        if current_area == FIRST_FLOOR:
            for k in range(len(beds)):
                if k == 0:
                    if not fire_alarm_on:
                        screen.blit(blarghs_bed, beds[k].topleft)
                    else:
                        screen.blit(bed_art, beds[k].topleft)
                        screen.blit(blargh_art, blargh.topleft)
                else:
                    screen.blit(bed_art, beds[k].topleft)

        #Drawing basement art and doing other basementy things
        if current_area == BASEMENT:
            screen.blit(breaker_box_off, breaker_box.topleft)
            for rect in cobblestone_floor:
                screen.blit(cobblestone_art, rect.topleft)
            for rect in basement_parkour:
                if rect.width == 50:
                    screen.blit(small_crate, rect.topleft)
                else:
                    screen.blit(crate, rect.topleft)

        if current_area != OUTSIDE:
            if current_area == BASEMENT:
                light_bulb.topleft = (375, 0)
            else:
                light_bulb.topleft = (375, 100)
            if lights_on:
                screen.blit(light_bulb_on, light_bulb.topleft)
            else:
                screen.blit(light_bulb_off, light_bulb.topleft)

        if ((current_area == GROUND_FLOOR or current_area == FIRST_FLOOR) and lights_on) or current_area == BASEMENT:
            screen.blit(elevator_art, elevator.topleft)

        #Dialogue box
        if dialogue_active:
            pygame.draw.rect(screen, (20, 20, 20), blargh_dialogue_rect)
            pygame.draw.rect(screen, (255, 255, 255), blargh_dialogue_rect, 3)
            screen.blit(blargh_dialogue, (175, 370))
            screen.blit(yes_dialogue, (200, 430))
            screen.blit(no_dialogue, (450, 430))

        #Drawing BOB
        bob.draw(screen)

        #Darkness overlay
        if not lights_on or completed:
            screen.blit(darkness, (0,0))

        #Ghosts
        if current_area != BASEMENT:
            if not lights_on:
                if darkness.get_alpha() != 0:
                    for rect in ghosts:
                        screen.blit(ghost_art, rect.topleft)
                    for rect in other_ghosts:
                        screen.blit(other_ghost_art, rect.topleft)

        #The tome
        if tome_opened:
            pygame.draw.rect(screen, (20, 20, 20), tome_content_rect)
            pygame.draw.rect(screen, (255, 255, 255), tome_content_rect, 3)
            for k in range(len(tome_content)):
                screen.blit(tome_content[k], (75, 75 + 50*k))

        draw_inventory()

        if game_paused:
            screen.blit(pause_menu, (25, 25))
            pygame.draw.rect(screen, (255, 255, 255), pause_menu_outline, 3)
            screen.blit(pause_menu_title, pause_menu_title_rect)
            screen.blit(play_button_art, play_button.topleft)
            screen.blit(exit_button_art, exit_button.topleft)
            screen.blit(settings_button_art, settings_button.topleft)

        if settings_open:
            screen.blit(settings_menu, (25, 25))
            pygame.draw.rect(screen, (255, 255, 255), settings_menu_outline, 3)
            screen.blit(settings_menu_title, settings_menu_title_rect)
            screen.blit(exit_settings_button_art, settings_exit_button)
            for k in range(len(settings_text)):
                screen.blit(settings_text[k], (100, 150 + 60*k))
            for k in range(len(settings_checkboxes)):
                if k in settings["Checked tickboxes"]:
                    pygame.draw.rect(screen, (192, 192, 192), settings_checkboxes[k])
                    pygame.draw.rect(screen, (255, 255, 255), settings_checkboxes[k], 3)
                else:
                    pygame.draw.rect(screen, (64, 64, 64), settings_checkboxes[k])
                    pygame.draw.rect(screen, (255, 255, 255), settings_checkboxes[k], 3)
            for k in range(len(settings_entries)):
                if k in entry_active:
                    pygame.draw.rect(screen, (92, 92, 92), settings_entries[k])
                    pygame.draw.rect(screen, (255, 255, 255), settings_entries[k], 3)
                else:
                    pygame.draw.rect(screen, (64, 64, 64), settings_entries[k])
                    pygame.draw.rect(screen, (255, 255, 255), settings_entries[k], 3)
            new_fps_text = small_menu_font.render(new_fps, False, (255, 255, 255))
            screen.blit(new_fps_text, (settings_entries[0].x + 5, settings_entries[0].y + 5))

        #Escape
        if completed:
            levels_unlocked["Chapter 2"] = True
            unlock_level(levels_unlocked)
            alpha_fade(darkness, darkness.get_alpha(), 255, 240)
            screen.blit(level_complete, level_complete_rect)
            pygame.mixer.stop()
            if not time_since_completed_checked:
                time_since_completed = pygame.time.get_ticks()
                time_since_completed_checked = True
            if pygame.time.get_ticks() - time_since_completed >= 3000:
                achievements["Beat Chapter 1"] = True
                unlock_achievement(achievements)
                pygame.mixer.music.load(ASSETS_DIR / "Music" / "Songs" / "Main menu music.mp3")
                pygame.mixer.music.play(-1)
                return

        #Tribute
        if pygame.mixer.music.get_busy() and not tribute_finished:

            #Technoblade
            screen.blit(technoblade_one, (100, 100))
            screen.blit(technoblade_two, (500, 200))
            spinning_technoblade_angle += 360 * dt
            rotated_technoblade = pygame.transform.rotate(spinning_technoblade_art, spinning_technoblade_angle)
            rotated_technoblade_rect = rotated_technoblade.get_rect(center=spinning_technoblade.center)
            screen.blit(rotated_technoblade, rotated_technoblade_rect)
            scaled_technoblade = pulsing(big_technoblade)
            scaled_technoblade_rect = scaled_technoblade.get_rect(center=main_tecnoblade.center)
            screen.blit(scaled_technoblade, scaled_technoblade_rect)

            #Filter
            hue_shift = (hue_shift + 0.2 * dt) % 1
            vibing_surface = rainbow_filter(vibing_original, hue_shift)
            vibing_surface.set_alpha(128)
            screen.blit(vibing_surface, (0, 0))

        #Refresh rate
        pygame.display.flip()

#Level 2
def level_two():
    global running, dt, transitioning
    global outside, outside_background_x, cave_background_x, miner_art
    global settings, settings_open, levels_unlocked, achievements
    global game_paused, inventory_open, inventory_surface, inventory_rect, current_sub_area
    global BOB, Spike
    
    miner_art = load_art(ASSETS_DIR / "Art" / "Objects" / "Miner.png")
    miner_art.set_alpha(128)

    #Functions
    def bobbing(rect: pygame.Rect, start_y: int, end_y: int, speed: int, direction: int):
        if rect.y <= end_y:
            direction = 1
        elif rect.y >= start_y:
            direction = -1
        rect.move_ip(0, direction * speed * dt)
        return direction

    #Objects
    gameplay = [
        pygame.Rect(500, 400, 50, 50),
        pygame.Rect(550, 400, 50, 50),
        pygame.Rect(600, 400, 50, 50),
        pygame.Rect(650, 400, 50, 50),
        pygame.Rect(600, 300, 100, 100),
        pygame.Rect(400, 200, 100, 100),
        pygame.Rect(650, 100, 50, 50),
        pygame.Rect(700, 200, 100, 100),
        pygame.Rect(1100, 200, 100, 100),
        pygame.Rect(1100, 300, 100, 100),
        pygame.Rect(1100, 400, 100, 100),
        pygame.Rect(1400, 100, 100, 100),
        pygame.Rect(1400, 200, 100, 100),
        pygame.Rect(1400, 300, 100, 100),
        pygame.Rect(1400, 400, 100, 100),
        pygame.Rect(1800, 300, 100, 100),
        pygame.Rect(1800, 400, 100, 100),
        pygame.Rect(1900, 300, 100, 100),
        pygame.Rect(2100, 400, 100, 100),
        pygame.Rect(2200, 400, 100, 100),
        pygame.Rect(7000, 1000, 100, 100),
        pygame.Rect(7475, 1000, 50, 50),
        pygame.Rect(7750, 1050, 50, 50),
        pygame.Rect(7814, 950, 50, 50),
        pygame.Rect(7938, 950, 50, 50),
        pygame.Rect(8062, 950, 50, 50),
        pygame.Rect(8186, 950, 50, 50),
        pygame.Rect(8300, 1050, 50, 50),
        pygame.Rect(8750, 1000, 50, 50),
        pygame.Rect(9000, 900, 100, 100),
        pygame.Rect(9200, 1000, 100, 100),
        pygame.Rect(9500, 1000, 100, 100),
        pygame.Rect(9500, 900, 100, 100),
        pygame.Rect(9700, 800, 100, 100),
        pygame.Rect(9800, 850, 100, 100),
        pygame.Rect(10000, 1000, 100, 100),
        pygame.Rect(10400, 1000, 100, 100),
        pygame.Rect(10800, 1000, 100, 100),
        pygame.Rect(12200, 1000, 100, 100),
        pygame.Rect(12400, 1000, 100, 100),
        pygame.Rect(12600, 1000, 100, 100),
        pygame.Rect(12800, 1000, 100, 100),
        pygame.Rect(12800, 900, 100, 100),
        pygame.Rect(12900, 900, 100, 100),
        pygame.Rect(13000, 900, 100, 100),
        pygame.Rect(13200, 900, 100, 100),
        pygame.Rect(13300, 1000, 100, 100),
        pygame.Rect(13900, 750, 50, 50),
        pygame.Rect(13950, 750, 50, 50),
        pygame.Rect(14100, 750, 50, 50),
        pygame.Rect(14150, 750, 50, 50)
    ]
    passable_gameplay = [
        pygame.Rect(1700, 400, 100, 20),
        pygame.Rect(7100, 1000, 100, 20),
        pygame.Rect(9400, 1000, 100, 20),
        pygame.Rect(10000, 950, 100, 20)
    ]
    buttons = [
        pygame.Rect(713, 300, 74, 40),
        pygame.Rect(1913, 400, 74, 40),
        pygame.Rect(9813, 750, 74, 40)
    ]
    wall_zero = [
        pygame.Rect(450, 450, 50, 50),
        pygame.Rect(1100, 100, 100, 100)
    ]
    gameplay.extend(wall_zero)
    wall_one = [
        pygame.Rect(2200, 300, 100, 100),
        pygame.Rect(2200, 200, 100, 100),
        pygame.Rect(2200, 100, 100, 100),
        pygame.Rect(2200, 0, 100, 100)
    ]
    gameplay.extend(wall_one)

    wall_two = [
        pygame.Rect(10300, 1000, 100, 100),
        pygame.Rect(10300, 900, 100, 100),
        pygame.Rect(10300, 800, 100, 100)
    ]
    gameplay.extend(wall_two)
    cave_front = [
        pygame.Rect(2800, 400, 100, 100),
        pygame.Rect(2900, 400, 100, 100),
        pygame.Rect(3000, 400, 100, 100),
        pygame.Rect(3100, 400, 100, 100),
        pygame.Rect(3200, 400, 100, 100),
        pygame.Rect(2900, 300, 100, 100),
        pygame.Rect(3000, 300, 100, 100),
        pygame.Rect(3100, 300, 100, 100),
        pygame.Rect(3200, 300, 100, 100),
        pygame.Rect(3000, 200, 100, 100),
        pygame.Rect(3100, 200, 100, 100),
        pygame.Rect(3200, 200, 100, 100),
        pygame.Rect(3100, 100, 100, 100),
        pygame.Rect(3200, 100, 100, 100),
        pygame.Rect(3200, 0, 100, 100)
    ]
    cave_front.extend(
        [
            pygame.Rect(100 * i + 3300, 100 * j, 100, 100)
            for i in range(8)
            for j in range(5)
        ]
    )
    cave_front_extra = [
        pygame.Rect(100*k + 2700, 400 - 100*k, 100, 100)
        for k in range(5)
    ]
    cave_floor = [
        pygame.Rect(100 * k + 2700, 500, 100, 100)
        for k in range(31)
    ]
    cave_floor.extend(
        [
            pygame.Rect(100*k + 5800, 1100, 100, 100)
            for k in range(100)
        ]
    )
    cave_ceiling = [
        pygame.Rect(100*k + 6500, 750, 100, 100)
        for k in range(23)
    ]
    cave_ceiling.extend(
        [
            pygame.Rect(100*k + 8800, 650, 100, 100)
            for k in range(700)
        ]
    )
    cave_blocks = [
        pygame.Rect(100*i + 5400, 100*j + 600, 100, 100)
        for i in range(4)
        for j in range(6)
    ]
    cave_blocks_wall = [
        pygame.Rect(100*i + 11500, 100*j + 600, 100, 100)
        for i in range(4)
        for j in range(6)
        if i != 0 or j != 4
    ]
    
    cave_ceiling_blocks = [
        pygame.Rect(100*i + 6500, 100*j + 550, 100, 100)
        for i in range(23)
        for j in range(2)
    ]
    cave_ceiling_blocks.extend(
        [
            pygame.Rect(100*k + 8800, 550, 100, 100)
            for k in range(30)
        ]
    )
    spikes = [
        Spike(6200, 1000, False),
        Spike(6700, 1000, False),
        Spike(7000, 850, True),
        Spike(7400, 1000, False),
        Spike(7500, 1000, False),
        Spike(7800, 1000, False),
        Spike(7900, 1000, False),
        Spike(8000, 1000, False),
        Spike(8100, 1000, False),
        Spike(8200, 1000, False),
        Spike(8600, 1000, False),
        Spike(8700, 1000, False),
        Spike(8800, 1000, False),
        Spike(8900, 1000, False),
        Spike(9000, 1000, False),
        Spike(9100, 1000, False),
        Spike(9600, 750, True),
        Spike(9700, 900, True),
        Spike(9800, 950, True),
        Spike(10500, 1000, False),
        Spike(10600, 1000, False),
        Spike(10700, 1000, False),
        Spike(12200, 900, False),
        Spike(12400, 900, False),
        Spike(12600, 900, False),
        Spike(12900, 750, True),
        Spike(13000, 750, True),
        Spike(13100, 1000, False),
        Spike(13500, 1000, False),
        Spike(13550, 1000, False),
        Spike(13900, 1000, False),
        Spike(13900, 800, True),
        Spike(14100, 1000, False),
        Spike(14100, 800, True)
    ]
    miner = pygame.Rect(11100, 1000, 100, 100)
    miner_vector = pygame.Vector2(miner.topleft)
    other_miner = pygame.Rect(11300, 1000, 100, 100)
    other_miner_vector = pygame.Vector2(other_miner.topleft)
    exclamation_mark = pygame.Rect(11100, 875, 100, 100)
    employment = pygame.Rect(6500, 850, 40, 250)
    dynamite = pygame.Rect(5900, 1000, 100, 100)
    dynamite_outline = pygame.Rect(11500, 1000, 100, 100)
    flint_and_steel = pygame.Rect(9800, 750, 100, 100)
    pumpking = pygame.Rect(14500, 1000, 100, 100)

    transition_rect = pygame.Rect(3600, 0, 10, 600)
    area_change_rect = pygame.Rect(4175, 0, 10, 600)
    camera_lock = pygame.Rect(5790, 0, 10, 600)
    falling_lock_rect = pygame.Rect(5800, 600, 400, 10)
    chase_transition_rect = pygame.Rect(11000, 600, 10, 600)
    checkpoint_rect = pygame.Rect(12000, 1000, 100, 100)
    end_level_rect = pygame.Rect(14300, 600, 10, 600)

    easter_egg_one = pygame.Rect(1000, 360, 70, 90)

    #Entire world
    world_objects = (gameplay + passable_gameplay + buttons + cave_front + cave_front_extra + cave_floor + cave_ceiling + cave_blocks + cave_ceiling_blocks + cave_blocks_wall + [transition_rect, camera_lock, falling_lock_rect, area_change_rect, miner, other_miner, chase_transition_rect, exclamation_mark, employment, dynamite, flint_and_steel, dynamite_outline, checkpoint_rect, pumpking, end_level_rect] + [spike.rect for spike in spikes] + [spike.image_rect for spike in spikes])

    #Rain and Lightning
    rain = []
    for k in range(150):
        x = random.randint(0, screen_size[0])
        y = random.randint(0, 100)
        speed = random.randint(480, 900)
        length = random.randint(8, 18)
        rain.append([x, y, speed, length])
    darkness = pygame.Surface(screen_size)
    darkness.fill((0, 0, 0))
    darkness.set_alpha(200)
    remainder_time = pygame.time.get_ticks() + 5000
    lightning_duration = 200
    lightning_active = False
    lightning_end_time = 0

    #Inventory
    inventory_open = False
    inventory_surface = pygame.Surface((750, 550))
    inventory_surface.set_alpha(223)
    inventory_surface.fill((0, 0, 0))
    inventory_rect = pygame.Rect(25, 25, 750, 550)

    #BOB
    bob = BOB(300, 400)
    target = pygame.Vector2(bob.rect.center)

    #Pre main loop variables
    checkpoint = None
    settings_open = False
    current_area = OUTSIDE
    outside = stormy_outside
    walking_paused = True
    not_pressed = []
    not_pressed.extend(buttons)
    pressed = []
    transitioning_into_cave = False
    cave_front_has_hitox = False
    camera_locked = False
    falling_locked = False
    falling_phase = 0
    falling_fade_speed = 240
    miner_direction, other_miner_direction = -1, -1
    transition_stage = 0
    timer_one = 0
    timer_two = 0
    in_shock = False
    timer_three = 0
    is_being_chased = False
    doom_is_impending = False
    chase_timer = 0
    death_pause_started = None
    end_chase = False
    miner_dead = False
    miner_particles = []
    other_miner_dead = False
    other_miner_particles = []
    chase_over = False
    chase_ended = None
    exploding = False
    exploded = False
    explosion_time = None
    debris_particles = []
    ending_level = False
    move_pumpking = 0
    move_bob = 0
    level_done = False
    time_since_complete = 0

    easter_egg_one_on = False
    easter_egg_one_finished = False
    easter_egg_bob_moving = False
    easter_egg_one_timer = None
    start_time = pygame.time.get_ticks() / 1000
    duration = running_sfx.get_length()
    x, y = bob.rect.topleft
    start_x = x
    start_y = y

    #Main loop
    while running:

        #Timing
        dt_ms = clock.tick(settings["FPS"])
        dt = dt_ms / 1000

        #Event handling
        for event in pygame.event.get():

            #If game is quit
            if event.type == pygame.QUIT:
                running = False

            #If screen is clicked
            elif event.type == pygame.MOUSEBUTTONDOWN:
                cursor_pos = pygame.mouse.get_pos()
                open_pause_menu(cursor_pos, play_button, exit_button, settings_button, settings_exit_button, settings_checkboxes, settings_entries, entry_active)

            #If a key is pressed
            elif event.type == pygame.KEYDOWN:

                #Inventory
                open_inventory(event)

                #If settings are opened
                if event.key == pygame.K_ESCAPE:
                    game_paused = True

                #Interactions
                elif event.key == pygame.K_f:

                    for k in range(len(buttons)):
                        if bob.rect.colliderect(buttons[k]) and buttons[k] in not_pressed:

                            # Button 0
                            if k == 0:
                                for rect in wall_zero:
                                    if rect in gameplay:
                                        gameplay.remove(rect)

                            # Button 1
                            elif k == 1:
                                for rect in wall_one:
                                    if rect in gameplay:
                                        gameplay.remove(rect)

                            elif k == 2:
                                for rect in wall_two:
                                    if rect in gameplay:
                                        gameplay.remove(rect)

                            not_pressed.remove(buttons[k])
                            pressed.append(buttons[k])
                            click_sfx.play()
                            break

                    #If an item is placed
                    if cave_blocks_wall[0].left - bob.rect.right <= 150:
                        if inventory.has("Dynamite"):
                            dynamite.topleft = dynamite_outline.topleft
                            inventory.remove("Dynamite")
                        elif inventory.has("Flint and steel") and dynamite.topleft == dynamite_outline.topleft:
                            hiss_sfx.play()
                            explosion_time = pygame.time.get_ticks() + hiss_sfx.get_length() * 1000
                            inventory.remove("Flint and steel")

        #Jumping and gravity
        key = pygame.key.get_pressed()
        collisions = []
        collisions.extend(gameplay + cave_floor + cave_ceiling + cave_blocks + cave_blocks_wall)
        if cave_front_has_hitox:
            collisions.extend(cave_front)
        if not bob.dying:
            bob.movement(dt, key, collisions, passable_gameplay, game_paused, current_area)

        if easter_egg_bob_moving:
            current_time = pygame.time.get_ticks() / 1000
            t = min((current_time - start_time) / duration, 1)
            x = start_x + (target_x - start_x) * t
            y = start_y + (target_y - start_y) * t
            bob.rect.topleft = (round(x), round(y))
            if t >= 1:
                easter_egg_bob_moving = False
                bob.on_ground = False
                bob.velocity_y = 0

        #Movement
        scroll_x = 0
        actual_scroll_x = 0
        if not falling_locked and not easter_egg_one_on and not bob.dying:
            if not transitioning and not game_paused and not doom_is_impending and not ending_level:
                if key[pygame.K_a]:
                    scroll_x = round(420 * dt)
                if key[pygame.K_d]:
                    scroll_x = round(-420 * dt)
                isMoving = (key[pygame.K_a] or key[pygame.K_d]) and not transitioning and not game_paused
                if isMoving:
                    if current_area == OUTSIDE and bob.rect.bottom >= screen_size[1]:
                        sound_to_play = walking_grass_sfx
                    elif current_area == CAVE and bob.rect.bottom >= screen_size[1]:
                        sound_to_play = walking_stone_sfx
                    else:
                        sound_to_play = walking_wood_sfx
                    if walking_channel.get_sound() != sound_to_play:
                        walking_channel.stop()
                        walking_channel.play(sound_to_play, loops=-1)
                        walking_paused = False
                    elif walking_paused:
                        walking_channel.unpause()
                        walking_paused = False
                    elif not walking_channel.get_busy():
                        walking_channel.play(sound_to_play, loops=-1)
                else:
                    if not walking_paused:
                        walking_channel.pause()
                        walking_paused = True
                if scroll_x != 0:
                    if camera_locked:
                        future_hitbox = bob.rect.move(-scroll_x, 0)
                        if not any(future_hitbox.colliderect(rect) for rect in collisions):
                            bob.rect.x -= scroll_x
                    else:
                        can_scroll = True
                        for rect in gameplay + cave_blocks + (cave_front if cave_front_has_hitox else []):
                            future_rect = rect.move(scroll_x, 0)
                            if bob.rect.colliderect(future_rect):
                                can_scroll = False
                                break
                        if can_scroll:
                            for rect in world_objects:
                                rect.move_ip(scroll_x, 0)
                            miner_vector.x += scroll_x
                            other_miner_vector.x += scroll_x
                            actual_scroll_x = scroll_x

        #Collisions that trigger things
        if any(bob.rect.colliderect(rect) for rect in cave_front + cave_front_extra):
            cave_front_art.set_alpha(200)
            cave_front_extra_art.set_alpha(200)
        else:
            cave_front_art.set_alpha(255)
            cave_front_extra_art.set_alpha(255)
        if bob.rect.colliderect(transition_rect) and not transitioning_into_cave:
            transitioning_into_cave = True
            current_area = CAVE
            current_sub_area = CAVE_TOP
        if bob.rect.colliderect(area_change_rect) and not any(bob.rect.colliderect(rect) for rect in cave_front):
            cave_front_has_hitox = True
        if bob.rect.colliderect(camera_lock) and current_sub_area == CAVE_TOP:
            camera_locked = True
        if bob.rect.colliderect(falling_lock_rect):
            if not falling_locked:
                falling_locked = True
                falling_phase = 0
                wait_time = pygame.time.get_ticks()
        if bob.rect.colliderect(chase_transition_rect) and not is_being_chased and not chase_over:
            transitioning = True
        if bob.rect.colliderect(employment) and is_being_chased and not end_chase:
            end_chase = True
            chase_ended = pygame.time.get_ticks()
        if chase_over:
            if bob.rect.colliderect(dynamite) and not inventory.has("Dynamite"):
                inventory.add("Dynamite")
            if bob.rect.colliderect(flint_and_steel) and not inventory.has("Flint and steel"):
                inventory.add("Flint and steel")
        if bob.rect.colliderect(checkpoint_rect):
            checkpoint = {
                "bob_pos": bob.rect.topleft,
                "world_positions": [rect.topleft for rect in world_objects],
                "cave_background_x": cave_background_x
            }
        if bob.rect.colliderect(end_level_rect) and not level_done:
            level_done = True
            ending_level = True
            move_pumpking = pygame.time.get_ticks()
            move_bob = pygame.time.get_ticks()
            time_since_complete = pygame.time.get_ticks()

        # Falling transition
        if falling_locked:

            if falling_phase == 0:
                if pygame.time.get_ticks() - wait_time >= 3000:
                    falling_phase = 1

            elif falling_phase == 1:
                alpha_fade(darkness, darkness.get_alpha(), 255, falling_fade_speed)
                if (darkness.get_alpha() or 0) >= 255:
                    for rect in world_objects:
                        rect.move_ip(0, -600)
                    miner_vector.y -= 600
                    other_miner_vector.y -= 600
                    camera_shift = 300 - cave_floor[31].x
                    bob.rect.x = 300
                    bob.rect.y = 400
                    bob.y = 400
                    bob.velocity_y = 0
                    bob.on_ground = True
                    for rect in world_objects:
                        rect.x += camera_shift
                    miner_vector.x += camera_shift
                    other_miner_vector.x += camera_shift
                    falling_phase = 2

            elif falling_phase == 2:
                alpha_fade(darkness, darkness.get_alpha(), 200, falling_fade_speed)
                if (darkness.get_alpha() or 0) <= 200:
                    falling_locked = False
                    camera_locked = False
                    transitioning = False
                    current_sub_area = CAVE_BOTTOM
                    falling_phase = 0
                    checkpoint = {
                        "bob_pos": bob.rect.topleft,
                        "world_positions": [rect.topleft for rect in world_objects],
                        "cave_background_x": cave_background_x
                    }

        #Chase transition
        if transitioning:
            
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.load(ASSETS_DIR / "Music" / "Songs" / "Chase music.mp3")
                pygame.mixer.music.play(-1)

            if transition_stage == 0:
                miner.topleft = (miner.left, 390)
                other_miner.topleft = (other_miner.left, 390)
                miner_vector = pygame.Vector2(miner.topleft)
                other_miner_vector = pygame.Vector2(other_miner.topleft)
                if timer_one == 0:
                    timer_one = pygame.time.get_ticks()
                if pygame.time.get_ticks() - timer_one >= 3000:
                    transition_stage = 1

            elif transition_stage == 1:
                miner_art = other_miner_art
                if timer_two == 0:
                    timer_two = pygame.time.get_ticks()
                if pygame.time.get_ticks() - timer_two >= 500:
                    in_shock = True
                    if timer_three == 0:
                        timer_three = pygame.time.get_ticks()
                    if pygame.time.get_ticks() - timer_three >= 1000:
                        in_shock = False
                        transition_stage = 2

            elif transition_stage == 2:
                if chase_timer == 0:
                    chase_timer = pygame.time.get_ticks()
                darkness.fill((32, 0, 0))
                gameplay.pop(32)
                world_objects.pop(32)
                checkpoint = {
                    "bob_pos": bob.rect.topleft,
                    "world_positions": [rect.topleft for rect in world_objects],
                    "cave_background_x": cave_background_x
                }
                is_being_chased = True
                transitioning = False

        #End chase
        if end_chase:
            if miner.colliderect(employment) and not miner_dead:
                miner_particles = create_disintegration(miner_art, miner.topleft)
                miner_dead = True
            if other_miner.colliderect(employment) and not other_miner_dead:
                other_miner_particles = create_disintegration(other_miner_art, other_miner.topleft)
                other_miner_dead = True

        if miner_dead and other_miner_dead and is_being_chased:
            is_being_chased = False
            darkness.fill((0, 0, 0))
            pygame.mixer.music.stop()
            yay_sfx.play()
            checkpoint = {
                "bob_pos": bob.rect.topleft,
                "world_positions": [rect.topleft for rect in world_objects],
                "cave_background_x": cave_background_x
            }
            chase_over = True

        #Explosion
        if explosion_time is not None:
            if pygame.time.get_ticks() >= explosion_time:
                explosion_sfx.play()
                exploding = True
                explosion_time = None
        if exploding:
            for rect in cave_blocks_wall:
                debris_particles.extend(
                    create_debris(cave_block_wall_art, rect.topleft)
                )
            world_objects[:] = [
                obj for obj in world_objects
                if not any(obj is wall for wall in cave_blocks_wall)
            ]
            collisions[:] = [
                obj for obj in world_objects
                if not any(obj is wall for wall in cave_blocks_wall)
            ]
            cave_blocks_wall.clear()
            world_objects.remove(dynamite)
            world_objects.remove(dynamite_outline)
            exploding = False
            exploded = True

        #Easter eggs
        if current_area == CAVE and current_sub_area == CAVE_TOP:
            if not easter_egg_one_finished and not easter_egg_one_on:
                if scroll_x == 0:
                    if easter_egg_one_timer is None:
                        easter_egg_one_timer = pygame.time.get_ticks()
                    if pygame.time.get_ticks() - easter_egg_one_timer >= 10000:
                        easter_egg_one_on = True
                else:
                    easter_egg_one_timer = None
            if easter_egg_one_on and not easter_egg_one_finished and easter_egg_one_timer is not None and pygame.time.get_ticks() - easter_egg_one_timer >= 10000:
                easter_egg_one_sfx.play()
                easter_egg_one.move_ip(-150 * dt, 0)
                if easter_egg_one.left <= -100:
                    easter_egg_one_sfx.stop()
                    easter_egg_one_finished = True
                    easter_egg_bob_moving = True
                    target_x = cave_floor[30].x + 200
                    target_y = cave_floor[30].top - bob.rect.height
                    start_time = pygame.time.get_ticks() / 1000
                    start_x, start_y = bob.rect.topleft
                    bob.on_ground = False
                    bob.velocity_y = 0
                    easter_egg_one_on = False
                    achievements["BOOOOOOOOOOOO..."] = True
                    unlock_achievement(achievements)

        #Death detection
        if (any(bob.rect.colliderect(spike.rect) for spike in spikes) or (bob.rect.colliderect(miner) and not miner_dead) or (bob.rect.colliderect(other_miner) and not other_miner_dead)):
            if not bob.dying:
                bob.start_death()
                if is_being_chased and not end_chase:
                    death_pause_started = pygame.time.get_ticks()

        #Drawing screen
        outside_background_x = scroll_background(outside, outside_background_x, actual_scroll_x)
        if transitioning_into_cave:
            cave_background_x = scroll_background(cave_bg, cave_background_x, actual_scroll_x)

        #Drawing BOB
        if not bob.dying:
            bob.draw(screen)
        else:
            bob.update_death(dt, screen)

        #Respawn
        if bob.dying and not bob.death_particles:
            if checkpoint is not None:
                if death_pause_started is not None:
                    paused_duration = pygame.time.get_ticks() - death_pause_started
                    if not end_chase:
                        chase_timer += paused_duration
                    death_pause_started = None
                if pygame.mixer.music.get_busy():
                    pygame.mixer.music.play(start=4.5)
                bob.respawn(checkpoint["bob_pos"])
                for rect, pos in zip(world_objects, checkpoint["world_positions"]):
                    rect.topleft = pos
                for item in inventory.items:
                    inventory.remove(item)
                cave_background_x = checkpoint["cave_background_x"]
                camera_locked = False
                falling_locked = False
                falling_phase = 0
                miner_vector = pygame.Vector2(miner.topleft)
                other_miner_vector = pygame.Vector2(other_miner.topleft)
            else:
                bob.dying = False

        #Drawing objects
        for rect in cave_front:
            screen.blit(cave_front_art, rect.topleft)
        for rect in cave_front_extra:
            screen.blit(cave_front_extra_art, rect.topleft)
        for rect in cave_floor:
            screen.blit(cave_floor_art, rect.topleft)
        for rect in cave_ceiling:
            screen.blit(cave_ceiling_art, rect.topleft)
        for rect in cave_blocks:
            screen.blit(cave_block_art, rect.topleft)
        for rect in cave_ceiling_blocks:
            screen.blit(upside_down_cave_block_art, rect.topleft)
        if miner_dead:
            for particle in miner_particles:
                particle.update(dt)
                particle.draw(screen)
            miner_particles = [
                p for p in miner_particles
                if p.age < p.lifetime
            ]
        else:
            screen.blit(miner_art, miner.topleft)
        if other_miner_dead:
            for particle in other_miner_particles:
                particle.update(dt)
                particle.draw(screen)
            other_miner_particles = [
                p for p in other_miner_particles
                if p.age < p.lifetime
            ]
        else:
            screen.blit(other_miner_art, other_miner.topleft)
        if debris_particles or exploded:
            for particle in debris_particles:
                particle.update(dt)
                particle.draw(screen)
            debris_particles = [
                p for p in debris_particles
                if p.age < p.lifetime
            ]
        else:
            for rect in cave_blocks_wall:
                screen.blit(cave_block_wall_art, rect.topleft)
        if current_sub_area == CAVE_BOTTOM and transition_stage == 0 and not is_being_chased:
            miner_direction = bobbing(miner, 390, 290, 300, miner_direction)
            other_miner_direction = bobbing(other_miner, 390, 290, 300, other_miner_direction)
        if in_shock:
            screen.blit(exclamation_mark_art, exclamation_mark.topleft)
        for rect in gameplay:
            if rect.width == 50:
                screen.blit(small_crate, rect.topleft)
            else:
                screen.blit(crate, rect.topleft)
        for rect in passable_gameplay:
            screen.blit(passable_art, rect.topleft)
        for rect in buttons:
            if rect in pressed:
                screen.blit(pressed_button_art, rect.topleft)
            elif rect in not_pressed:
                screen.blit(not_pressed_button_art, rect.topleft)
        if chase_over:
            if not inventory.has("Flint and steel"):
                screen.blit(flint_and_steel_art, flint_and_steel.topleft)
            if dynamite in world_objects and dynamite_outline in world_objects:
                if not inventory.has("Dynamite"):
                    screen.blit(dynamite_art, dynamite.topleft)
                screen.blit(dynamite_outline_art, dynamite_outline.topleft)
        for spike in spikes:
            if spike.flipped:
                screen.blit(pygame.transform.flip(spike_art, False, True), spike.image_rect.topleft)
            else:
                screen.blit(spike_art, spike.image_rect.topleft)
        screen.blit(pumpking_art, pumpking.topleft)

        #Drawing rain
        if current_area == OUTSIDE:
            remainder_time, lightning_active, lightning_end_time = raining(dt, rain, darkness, gameplay + passable_gameplay + cave_front, transitioning, OUTSIDE, remainder_time, lightning_duration, lightning_active, lightning_end_time)
        if not raining_channel.get_busy():
            raining_channel.play(raining_sfx, loops=-1)

        #Drawing darkness
        screen.blit(darkness, (0, 0))

        screen.blit(other_ghost_art, easter_egg_one.topleft)

        if is_being_chased:
            target = pygame.Vector2(bob.rect.center)
            if not miner_dead:
                miner_vector = miner_vector.move_towards(target, 300 * dt)
                miner.topleft = round(miner_vector.x), round(miner_vector.y)
            if not other_miner_dead:
                other_miner_vector = other_miner_vector.move_towards(target, 300 * dt)
                other_miner.topleft = round(other_miner_vector.x), round(other_miner_vector.y)

            if end_chase and chase_ended is not None:
                screen.blit(update_text(timer_font, f"Time: {(30000 + chase_timer - chase_ended) / 1000}", (255, 255, 255), 550, -7)[0], update_text(timer_font, f"Time: {(30000 + chase_timer - chase_ended) / 1000}", (255, 255, 255), 550, -7)[1])
                if 30000 + chase_timer - chase_ended >= 15000:
                    achievements["I wanna run away..."] = True
                    unlock_achievement(achievements)
            else:
                chase_now = (death_pause_started if death_pause_started is not None else pygame.time.get_ticks())
                remaining_time = max(0, 30000 + chase_timer - chase_now)
                screen.blit(update_text(timer_font, f"Time: {remaining_time / 1000}", (255, 255, 255), 550, -7)[0], update_text(timer_font, f"Time: {remaining_time / 1000}", (255, 255, 255), 550, -7)[1])
                if 30000 + chase_timer - pygame.time.get_ticks() <= 0:
                    doom_is_impending = True
            screen.blit(employment_art, employment.topleft)

        draw_inventory()

        #Drawing pause menu
        if game_paused:
            screen.blit(pause_menu, (25, 25))
            pygame.draw.rect(screen, (255, 255, 255), pause_menu_outline, 3)
            screen.blit(pause_menu_title, pause_menu_title_rect)
            screen.blit(play_button_art, play_button.topleft)
            screen.blit(exit_button_art, exit_button.topleft)
            screen.blit(settings_button_art, settings_button.topleft)

        #Drawing settigns menu
        if settings_open:
            screen.blit(settings_menu, (25, 25))
            pygame.draw.rect(screen, (255, 255, 255), settings_menu_outline, 3)
            screen.blit(settings_menu_title, settings_menu_title_rect)
            screen.blit(exit_settings_button_art, settings_exit_button)
            for k in range(len(settings_text)):
                screen.blit(settings_text[k], (100, 150 + 60*k))
            for k in range(len(settings_checkboxes)):
                if k in settings["Checked tickboxes"]:
                    pygame.draw.rect(screen, (192, 192, 192), settings_checkboxes[k])
                    pygame.draw.rect(screen, (255, 255, 255), settings_checkboxes[k], 3)
                else:
                    pygame.draw.rect(screen, (64, 64, 64), settings_checkboxes[k])
                    pygame.draw.rect(screen, (255, 255, 255), settings_checkboxes[k], 3)
            for k in range(len(settings_entries)):
                if k in entry_active:
                    pygame.draw.rect(screen, (92, 92, 92), settings_entries[k])
                    pygame.draw.rect(screen, (255, 255, 255), settings_entries[k], 3)
                else:
                    pygame.draw.rect(screen, (64, 64, 64), settings_entries[k])
                    pygame.draw.rect(screen, (255, 255, 255), settings_entries[k], 3)
            new_fps_text = small_menu_font.render(new_fps, False, (255, 255, 255))
            screen.blit(new_fps_text, (settings_entries[0].x + 5, settings_entries[0].y + 5))

        if level_done:
            pygame.mixer.music.stop()
            pygame.mixer.Channel.stop(walking_channel)
            pygame.mixer.Channel.stop(raining_channel)
            if pygame.time.get_ticks() - move_pumpking >= 2000:
                pumpking.move_ip(420 * dt, 0)
                if pygame.time.get_ticks() - move_bob >= 1000:
                    bob.rect.move_ip(420 * dt, 0)
                    alpha_fade(darkness, darkness.get_alpha(), 255, 240)
                    screen.blit(level_complete, level_complete_rect)
                    if pygame.time.get_ticks() - time_since_complete >= 3000:
                        achievements["Beat Chapter 2"] = True
                        unlock_achievement(achievements)
                        levels_unlocked["Chapter 3"] = True
                        unlock_level(levels_unlocked)
                        pygame.mixer.music.load(ASSETS_DIR / "Music" / "Songs" / "Main menu music.mp3")
                        pygame.mixer.music.play(-1)
                        return

        pygame.display.flip()

def level_three():
    global running, dt, transitioning, current_area , current_sub_area
    global outside, outside_background_x, tower_background_y, arena_bg_x, level_complete
    global settings, settings_open, new_fps, levels_unlocked, achievements, game_paused
    global current_area, inventory_open, inventory_surface, inventory_rect

    outside = stormy_outside

    #Functions
    def spawn_fireball() -> None:
        lava_rect = random.choice(lava)
        fireballs.append(Fireball(random.randint(lava_rect.left, lava_rect.right), lava_rect.bottom, fireball_art))

    #Objects
    gameplay = [
        pygame.Rect(500, 400, 100, 100),
        pygame.Rect(550, 300, 50, 50),
        pygame.Rect(850, 300, 100, 100),
        pygame.Rect(950, 200, 100, 100),
        pygame.Rect(950, 100, 100, 100),
        pygame.Rect(850, 100, 50, 50),
        pygame.Rect(900, 100, 50, 50),
        pygame.Rect(900, 150, 50, 50),
        pygame.Rect(1100, 400, 100, 100),
        pygame.Rect(1200, 400, 100, 100),
        pygame.Rect(1300, 400, 100, 100),
        pygame.Rect(1400, 400, 100, 100),
        pygame.Rect(1300, 250, 100, 100),
        pygame.Rect(1400, 150, 100, 100),
        pygame.Rect(2100, 400, 100, 100),
        pygame.Rect(2300, 100, 100, 100),
        pygame.Rect(2500, 100, 100, 100),
        pygame.Rect(2800, 400, 100, 100),
        pygame.Rect(2900, 300, 100, 100),
        pygame.Rect(3100, 300, 100, 100),
        pygame.Rect(3400, 300, 100, 100),
        pygame.Rect(3500, 400, 100, 100)
    ]
    fake_gameplay = [
        pygame.Rect(3000, 300, 100, 100),
        pygame.Rect(3200, 300, 100, 100),
        pygame.Rect(3300, 300, 100, 100)
    ]
    passable_gameplay = [
        pygame.Rect(1600, 300, 100, 20),
        pygame.Rect(2000, 300, 100, 20)
    ]
    buttons = [
        pygame.Rect(910, 213, 40, 74)
    ]
    wall_zero = [
        pygame.Rect(850, 400, 100, 100)
    ]
    gameplay.extend(wall_zero)
    spikes = [
        Spike(650, 400, False),
        Spike(1120, 300, False),
        Spike(1400, 250, True),
        Spike(1500, 400, False),
        Spike(1600, 400, False),
        Spike(1700, 400, False),
        Spike(1800, 400, False),
        Spike(1900, 400, False),
        Spike(2000, 400, False),
        Spike(2300, 400, False),
        Spike(2300, 200, True),
        Spike(2500, 400, False),
        Spike(2500, 200, True),
        Spike(2900, 400, False),
        Spike(3000, 400, False),
        Spike(3100, 400, False)
    ]
    brick_wall = [
        pygame.Rect(3930, 100*k, 100, 100)
        for k in range(4)
    ]
    floor = [
        pygame.Rect(100*k + 4030, 500, 100, 100)
        for k in range(8)
    ]
    tower_base = [
        pygame.Rect(100*k + 4030, 7700, 100, 100)
        for k in range(8)
    ]
    lava = [
        pygame.Rect(100*k + 4030, 7900, 100, 100)
        for k in range(8)
    ]
    tower_gameplay = [
        pygame.Rect(4030, 7500, 100, 100),
        pygame.Rect(4130, 7500, 100, 100),
        pygame.Rect(4230, 7500, 100, 100),
        pygame.Rect(4330, 7500, 100, 100),
        pygame.Rect(4430, 7500, 100, 100),
        pygame.Rect(4530, 7500, 100, 100),
        pygame.Rect(4030, 7400, 100, 100),
        pygame.Rect(4130, 7400, 100, 100),
        pygame.Rect(4230, 7400, 100, 100),
        pygame.Rect(4330, 7400, 100, 100),
        pygame.Rect(4430, 7400, 100, 100),
        pygame.Rect(4030, 7300, 100, 100),
        pygame.Rect(4130, 7300, 100, 100),
        pygame.Rect(4230, 7300, 100, 100),
        pygame.Rect(4330, 7300, 100, 100),
        pygame.Rect(4730, 7300, 100, 100),
        pygame.Rect(4530, 7100, 50, 50),
        pygame.Rect(4580, 7100, 50, 50),
        pygame.Rect(4130, 7100, 100, 100),
        pygame.Rect(4030, 7200, 100, 100),
        pygame.Rect(4430, 6850, 50, 50),
        pygame.Rect(4680, 6750, 50, 50),
        pygame.Rect(4730, 6850, 100, 100),
        pygame.Rect(4430, 6350, 100, 100),
        pygame.Rect(4330, 6350, 100, 100),
        pygame.Rect(4230, 6350, 100, 100),
        pygame.Rect(4230, 6000, 100, 100),
        pygame.Rect(4330, 6000, 100, 100),
        pygame.Rect(4430, 6000, 100, 100),
        pygame.Rect(4230, 5800, 50, 50),
        pygame.Rect(4280, 5800, 50, 50),
        pygame.Rect(4330, 5800, 100, 100),
        pygame.Rect(4430, 5800, 50, 50),
        pygame.Rect(4480, 5800, 50, 50),
        pygame.Rect(4580, 6000, 50, 50),
        pygame.Rect(4630, 5900, 50, 50),
        pygame.Rect(4680, 5800, 50, 50),
        pygame.Rect(4730, 5700, 50, 50),
        pygame.Rect(4780, 5600, 50, 50),
        pygame.Rect(4430, 5600, 50, 50),
        pygame.Rect(4030, 5600, 100, 100),
        pygame.Rect(4530, 4900, 100, 100),
        pygame.Rect(4230, 4900, 100, 100),
        pygame.Rect(4230, 4600, 100, 100),
        pygame.Rect(4530, 4600, 100, 100),
        pygame.Rect(4430, 4300, 50, 50),
        pygame.Rect(4330, 4300, 100, 100),
        pygame.Rect(4230, 4300, 100, 100),
        pygame.Rect(4130, 4300, 100, 100),
        pygame.Rect(4030, 4300, 100, 100),
        pygame.Rect(4030, 3700, 100, 100),
        pygame.Rect(4330, 4000, 100, 100),
        pygame.Rect(4630, 3900, 100, 100),
        pygame.Rect(4430, 3500, 100, 100),
        pygame.Rect(4630, 3500, 100, 100),
        pygame.Rect(4130, 3300, 100, 100),
        pygame.Rect(4430, 3000, 50, 50),
        pygame.Rect(4480, 3000, 50, 50),
        pygame.Rect(4780, 2950, 50, 50),
        *[pygame.Rect(100*i + 4030, 100*j + 1300, 100, 100) for i in range(8) for j in range(4) if (0 in [i, j] or i == 7) and i not in [3, 4]],
        pygame.Rect(4130, 1400, 100, 100),
        pygame.Rect(4630, 1400, 100, 100),
        *[pygame.Rect(100*i + 4230, 100*j + 1000, 100, 100) for i in range(4) for j in range(4) if i not in [1, 2] or j == 0]
    ]
    tower_fake_gameplay = [
        pygame.Rect(4230, 5900, 100, 100),
        pygame.Rect(4430, 5900, 100, 100),
        pygame.Rect(4530, 3500, 100, 100),
        pygame.Rect(4330, 1000, 100, 100),
        pygame.Rect(4430, 1000, 100, 100)
    ]
    tower_passable_gameplay = [
        pygame.Rect(4630, 7580, 100, 20),
        pygame.Rect(4730, 7200, 100, 20),
        pygame.Rect(4230, 7180, 100, 20),
        pygame.Rect(4130, 7000, 100, 20),
        pygame.Rect(4130, 6900, 100, 20),
        pygame.Rect(4030, 6350, 100, 20),
        pygame.Rect(4030, 6250, 100, 20),
        pygame.Rect(4030, 6150, 100, 20),
        pygame.Rect(4030, 6050, 100, 20),
        pygame.Rect(4030, 5950, 100, 20),
        pygame.Rect(4030, 5850, 100, 20),
        pygame.Rect(4030, 5500, 100, 20),
        pygame.Rect(4030, 5400, 100, 20),
        pygame.Rect(4030, 5300, 100, 20),
        pygame.Rect(4630, 5200, 100, 20),
        pygame.Rect(4630, 5100, 100, 20),
        pygame.Rect(4630, 5000, 100, 20),
        pygame.Rect(4630, 4900, 100, 20),
        pygame.Rect(4130, 4900, 100, 20),
        pygame.Rect(4030, 4800, 100, 20),
        pygame.Rect(4130, 4700, 100, 20),
        pygame.Rect(4730, 4500, 100, 20),
        pygame.Rect(4730, 4400, 100, 20),
        pygame.Rect(4730, 4300, 100, 20),
        pygame.Rect(4030, 4200, 100, 20),
        pygame.Rect(4030, 4100, 100, 20),
        pygame.Rect(4030, 4000, 100, 20),
        pygame.Rect(4330, 3800, 100, 20),
        pygame.Rect(4130, 3780, 100, 20),
        pygame.Rect(4330, 3600, 100, 20),
        pygame.Rect(4330, 3500, 100, 20),
        pygame.Rect(4730, 3400, 100, 20),
        pygame.Rect(4730, 3300, 100, 20),
        pygame.Rect(4530, 3300, 100, 20),
        pygame.Rect(4030, 3200, 100, 20),
        pygame.Rect(4130, 3100, 100, 20),
        pygame.Rect(4730, 2850, 100, 20),
        pygame.Rect(4730, 2750, 100, 20),
        pygame.Rect(4730, 2650, 100, 20),
        pygame.Rect(4330, 2000, 100, 20),
        pygame.Rect(4430, 2000, 100, 20),
        pygame.Rect(4330, 1900, 100, 20),
        pygame.Rect(4430, 1900, 100, 20),
        *[pygame.Rect(100*k + 4130, 1800, 100, 20) for k in range(6)],
        pygame.Rect(4330, 1700, 100, 20),
        pygame.Rect(4430, 1700, 100, 20),
    ]
    tower_spikes = [
        Spike(4330, 7200, False),
        Spike(4030, 7100, False),
        Spike(4730, 6750, False),
        Spike(4430, 6100, True),
        Spike(4330, 6250, False),
        Spike(4230, 5700, False),
        Spike(4330, 5700, False),
        Spike(4430, 5700, False),
        Spike(4130, 5200, False),
        Spike(4330, 5200, False),
        Spike(4530, 5200, False),
        Spike(4730, 5200, False),
        Spike(4530, 4700, True),
        Spike(4230, 4700, True),
        Spike(4330, 4200, False),
        Spike(4030, 3800, True)
    ]
    tower_buttons = [
        pygame.Rect(4790, 6663, 40, 74),
        pygame.Rect(4030, 5187, 40, 74),
        pygame.Rect(4790, 2563, 40, 74)
    ]
    path_one = [
        pygame.Rect(4630, 6650, 50, 50),
        pygame.Rect(4570, 6550, 50, 50),
        pygame.Rect(4530, 6450, 50, 50)
    ]
    path_two = [
        pygame.Rect(4130 + 100*k, 5300, 100, 100)
        for k in range(7)
    ]
    path_three = [
        pygame.Rect(4630, 2650, 100, 100),
        pygame.Rect(4330, 2650, 100, 100),
        pygame.Rect(4230, 2650, 100, 100),
        Spike(4230, 2550, False),
        pygame.Rect(4130, 2650, 100, 100),
        pygame.Rect(4030, 2550, 100, 20),
        pygame.Rect(4030, 2450, 100, 20),
        pygame.Rect(4030, 2350, 100, 20),
        pygame.Rect(4030, 2263, 40, 74)
    ]
    path_four = [
        pygame.Rect(4130, 2250, 100, 100),
        pygame.Rect(4330, 2250, 100, 100),
        Spike(4330, 2150, False),
        pygame.Rect(4530, 2250, 100, 100),
        pygame.Rect(4730, 2150, 100, 20),
        pygame.Rect(4730, 2050, 100, 20),
    ]
    fireballs = []
    arena_walls = [
        pygame.Rect(6000, 600, 800, 1),
        pygame.Rect(6000, -1, 800, 1),
        pygame.Rect(5999, 0, 1, 600),
        pygame.Rect(6800, 0, 1, 600)
    ]

    pumpking = pygame.Rect(400, 400, 100, 100)
    castle_door = pygame.Rect(3930, 300, 100, 200)
    table = pygame.Rect(4330, 400, 150, 100)
    cake = pygame.Rect(4355, 300, 100, 100)
    chair = pygame.Rect(4530, 300, 100, 200)
    invisible_wall = pygame.Rect(4330, 0, 10, 600)
    teleport = pygame.Rect(3830, 0, 10, 10000)
    left_wall = pygame.Rect(4020, 7200, 10, 800)
    right_wall = pygame.Rect(4830, 7200, 10, 800)
    tower_stop_check = pygame.Rect(4030, 1300, 1, 1)
    jetpack = pygame.Rect(4330, 1600, 100, 100)
    magma = pygame.Rect(4030, 8000, 800, 500)

    laugh_rect = pygame.Rect(4230, 700, 100, 100)
    camera_lock_rect = pygame.Rect(3603, 0, 10, 600)
    level_complete_check = pygame.Rect(4330, 1100, 200, 100)

    world_objects = (gameplay + fake_gameplay + passable_gameplay + buttons + brick_wall + floor + tower_base + lava + tower_gameplay + tower_fake_gameplay + tower_passable_gameplay + tower_buttons + path_one + path_two + [rect for obj in path_three for rect in ([obj.rect, obj.image_rect] if isinstance(obj, Spike) else [obj])] + [rect for obj in path_four for rect in ([obj.rect, obj.image_rect] if isinstance(obj, Spike) else [obj])] + arena_walls + [pumpking, castle_door,  camera_lock_rect, table, cake, chair, invisible_wall, teleport, laugh_rect, left_wall, right_wall, tower_stop_check, jetpack, magma, level_complete_check] + [spike.rect for spike in spikes + tower_spikes] + [spike.image_rect for spike in spikes + tower_spikes])
    tower_objects = (tower_base + tower_gameplay + tower_fake_gameplay + tower_passable_gameplay + tower_buttons + path_one + path_two + [rect for obj in path_three for rect in ([obj.rect, obj.image_rect] if isinstance(obj, Spike) else [obj])] + [rect for obj in path_four for rect in ([obj.rect, obj.image_rect] if isinstance(obj, Spike) else [obj])] + [tower_stop_check, jetpack, level_complete_check] + [spike.rect for spike in tower_spikes] + [spike.image_rect for spike in tower_spikes])
    
    #Dimness ig?
    fake_filter = pygame.Surface((100, 100))
    fake_filter.fill((0, 0, 0))
    fake_filter.set_alpha(64)

    #Inventory
    inventory_surface = pygame.Surface((750, 550))
    inventory_surface.set_alpha(223)
    inventory_surface.fill((0, 0, 0))
    inventory_rect = pygame.Rect(25, 25, 750, 550)

    #BOB
    bob = BOB(300, 400)

    #Rain and Lightning
    rain = []
    for k in range(150):
        x = random.randint(0, screen_size[0])
        y = random.randint(0, 100)
        speed = random.randint(480, 900)
        length = random.randint(8, 18)
        rain.append([x, y, speed, length])
    darkness = pygame.Surface(screen_size)
    darkness.fill((0, 0, 0))
    darkness.set_alpha(200)
    remainder_time = pygame.time.get_ticks() + 5000
    lightning_duration = 200
    lightning_active = False
    lightning_end_time = 0

    #Pre main loop variables
    current_area = OUTSIDE
    checkpoint = None
    inventory_open = False
    settings_open = False
    camera_locked = False
    walking_paused = True
    start_x = pumpking.x
    target_x = start_x + 3700
    duration = 15
    elapsed_time = 0
    progress = 0
    previous_progress = 0
    not_pressed = []
    not_pressed.extend(buttons + tower_buttons)
    pressed = []
    door_timer_started = False
    time_until_door_closes = 0
    bob_in_house = False
    transitioning = False
    transition_stage = 0
    transition_completed = False
    has_laughed = False
    bossfight_timer = None
    lava_offset = 0
    lava_speed = -100
    tower_stage_two = False
    tower_stage_two_timer = None
    fireball_timer = 3
    level_over = False
    printed = False
    arena_timer = None
    transitioning_to_arena = False
    in_arena = False
    arena_started = False
    end_blocked = False
    pumpking_timer = None
    sequence_stage = 0
    movement_pause = None
    dramatic_pause = None
    sphere_of_death1 = SphereOfDeath((400, 300), 250, bob)
    laser1 = Laser(399, 264, 600, bob)
    sphere_of_death2 = SphereOfDeath((400, 300), 250, bob)
    smash1 = None
    pumpking_target = pygame.Vector2(random.randint(100, 700), random.randint(100, 500))
    pumpking_speed = 200
    sphere_of_death3 = SphereOfDeath((400, 300), 250, bob)
    pumpking_return_position = None
    pumpking_return_started = False
    pumpking_returned = False
    laser2 = Laser(399, 264, 600, bob)
    sphere_of_death4 = SphereOfDeath((400, 300), 300, bob)
    smash2 = None
    pumpking_particles = []
    pumpking_dying = False
    pumpking_dead = False
    lightning_flash = None
    awkward_wait = None
    yes_really = False
    reminder_timer = None

    while running:
            
        #Timing
        dt_ms = clock.tick(settings["FPS"])
        dt = dt_ms / 1000

        #Initial checkpoint
        if checkpoint is None:
            checkpoint = {
                "bob_pos": bob.rect.topleft,
                "world_positions": [rect.topleft for rect in world_objects],
                "outside_background_x": outside_background_x
            }

        #All current events
        events = pygame.event.get()

        #If game is quit
        for event in events:
            if event.type == pygame.QUIT:
                running = False

            #If screen is clicked
            elif event.type == pygame.MOUSEBUTTONDOWN:
                cursor_pos = pygame.mouse.get_pos()
                open_pause_menu(cursor_pos, play_button, exit_button, settings_button, settings_exit_button, settings_checkboxes, settings_entries, entry_active)

            #If a key is pressed
            elif event.type == pygame.KEYDOWN:

                #Inventory
                open_inventory(event)

                #If settings are opened
                if event.key == pygame.K_ESCAPE:
                    game_paused = True

                #Interactions
                elif event.key == pygame.K_f:

                    #Button pressing
                    if bob.rect.colliderect(buttons[0]) and buttons[0] in not_pressed:
                        for rect in wall_zero:
                            gameplay.remove(rect)
                        not_pressed.remove(buttons[0])
                        pressed.append(buttons[0])
                        click_sfx.play()
                    for k, button in enumerate(tower_buttons):
                        if bob.rect.colliderect(button) and button in not_pressed:

                            #Button 0
                            if k == 0:
                                for rect in path_one:
                                    tower_gameplay.append(rect)

                            #Button 1
                            if k == 1:
                                for rect in path_two:
                                    tower_gameplay.append(rect)

                            #Button 2
                            if k == 2:
                                for obj in path_three:
                                    if isinstance(obj, Spike):
                                        tower_spikes.append(obj)
                                    elif obj.height == 20:
                                        tower_passable_gameplay.append(obj)
                                    elif obj.height == 74:
                                        tower_buttons.append(obj)
                                        not_pressed.append(obj)
                                    else:
                                        tower_gameplay.append(obj)

                            #Button 3
                            if k == 3:
                                for obj in path_four:
                                    if isinstance(obj, Spike):
                                        tower_spikes.append(obj)
                                    elif obj.height == 20:
                                        tower_passable_gameplay.append(obj)
                                    else:
                                        tower_gameplay.append(obj)

                            not_pressed.remove(button)
                            pressed.append(button)
                            click_sfx.play()
                            break

                elif event.key == pygame.K_SPACE:
                    if level_over:
                        pygame.mixer.music.stop()
                        pygame.mixer.music.load(ASSETS_DIR / "Music" / "Songs" / "Main menu music.mp3")
                        pygame.mixer.music.play(loops=-1)
                        return

        key = pygame.key.get_pressed()
        collisions = [*([castle_door] if door_timer_started and current_area != HOUSE and pygame.time.get_ticks() - time_until_door_closes >= 1000 else []), *(wall for k, wall in enumerate(brick_wall) if k != 3), *(floorboard for k, floorboard in enumerate(floor) if k != 2), *(arena_walls if arena_started and -50 <= bob.rect.top <= 550 and -50 <= bob.rect.left <= 750 else []), table, invisible_wall, left_wall, right_wall]
        collisions.extend(gameplay + tower_base + tower_gameplay)
        bob.movement(dt, key, collisions, passable_gameplay + tower_passable_gameplay, game_paused, current_area)

        #Movement
        scroll_x = 0
        actual_scroll_x = 0
        if not transitioning and not game_paused and not (all(rect in collisions for rect in arena_walls) ^ in_arena):
            if key[pygame.K_a]:
                scroll_x = round(420 * dt)
            if key[pygame.K_d]:
                scroll_x = round(-420 * dt)
            isMoving = (key[pygame.K_a] or key[pygame.K_d]) and not transitioning and not game_paused
            if isMoving and bob.on_ground:
                if current_area == OUTSIDE and bob.rect.bottom >= screen_size[1]:
                    sound_to_play = walking_grass_sfx
                elif current_area == CAVE and bob.rect.bottom >= screen_size[1]:
                    sound_to_play = walking_stone_sfx
                else:
                    sound_to_play = walking_wood_sfx
                if walking_channel.get_sound() != sound_to_play:
                    walking_channel.stop()
                    walking_channel.play(sound_to_play, loops=-1)
                    walking_paused = False
                elif walking_paused:
                    walking_channel.unpause()
                    walking_paused = False
                elif not walking_channel.get_busy():
                    walking_channel.play(sound_to_play, loops=-1)
            else:
                if not walking_paused:
                    walking_channel.pause()
                    walking_paused = True
            if scroll_x != 0:
                if camera_locked:
                    future_hitbox = bob.rect.move(-scroll_x, 0)
                    if not any(future_hitbox.colliderect(rect) for rect in collisions):
                        bob.rect.x -= scroll_x
                else:
                    can_scroll = True
                    for rect in gameplay + ([castle_door] if door_timer_started and pygame.time.get_ticks() - time_until_door_closes >= 1000 else []):
                        future_rect = rect.move(scroll_x, 0)
                        if bob.rect.colliderect(future_rect):
                            can_scroll = False
                            break
                    if can_scroll:
                        for rect in world_objects:
                            rect.move_ip(scroll_x, 0)
                        actual_scroll_x = scroll_x

        #Collision thingies
        if bob.rect.colliderect(camera_lock_rect):
            camera_locked = True
        if bob.rect.colliderect(castle_door):
            bob_in_house = True
        if bob.rect.colliderect(teleport) and current_area == HOUSE:
            bob.rect.topleft = (50, 400)
            if not achievements["I'm not hungry"]:
                achievements["I'm not hungry"] = True
                unlock_achievement(achievements)
        if bob.rect.colliderect(laugh_rect) and not has_laughed:
            pumpkings_laugh.play()
            has_laughed = True
            transitioning = True
            transition_stage = 2
        if bob.rect.colliderect(jetpack) and not inventory.has("Jetpack"):
            inventory.add("Jetpack")
            bob.jetpack_on = True
        if bob.rect.colliderect(level_complete_check):
            if not end_blocked:
                level_over = True
            else:
                if not printed:
                    print("The Elder Druid has blocked the end gateway... \n Do not challenge the Elder Druid")
                    achievements["Can't fit through"] = True
                    unlock_achievement(achievements)
                    printed = True

        #Pumpking movement
        if current_area == OUTSIDE and elapsed_time < duration:
            elapsed_time += dt
            progress = min(elapsed_time / duration, 1)
            pumpking.x += round((target_x - start_x) * (progress - previous_progress))
            previous_progress = progress
        if progress == 1 and not door_timer_started:
            time_until_door_closes = pygame.time.get_ticks()
            door_timer_started = True

        #Transition into house
        if door_timer_started and pygame.time.get_ticks() - time_until_door_closes >= 1000 and bob_in_house and not transition_completed and not transitioning:
            transitioning = True

        if transitioning:
            if transition_stage == 0:
                alpha_fade(darkness, darkness.get_alpha(), 255, 240)
                if (darkness.get_alpha() or 0) >= 255:
                    current_area = HOUSE
                    for rect in world_objects + [bob.rect]:
                        rect.move_ip(-800, 0)
                    pumpking.topleft = (500, 300)
                    bob.rect.topleft = (50, 400)
                    transition_stage = 1
            elif transition_stage == 1:
                alpha_fade(darkness, darkness.get_alpha(), 200, 240)
                if (darkness.get_alpha() or 0) <= 200:
                    transition_stage = 0
                    transitioning = False
                    transition_completed = True
            elif transition_stage == 2:
                alpha_fade(darkness, darkness.get_alpha(), 255, 240)
                if (darkness.get_alpha() or 0) >= 255:
                    current_area = TOWER
                    for rect in world_objects:
                        rect.move_ip(0, -7400)
                    bob.rect.topleft = (350, 200)
                    transition_stage = 3
            elif transition_stage == 3:
                if bossfight_timer is None:
                    pygame.mixer.music.load(ASSETS_DIR / "Music" / "Songs" / "Boss music.ogg")
                    pygame.mixer.music.play(loops=-1)
                    bossfight_timer = pygame.time.get_ticks()
                if pygame.time.get_ticks() - bossfight_timer >= 6500/3:
                    alpha_fade(darkness, darkness.get_alpha(), 175, 240)
                    if (darkness.get_alpha() or 0) <= 175:
                        checkpoint = {
                            "bob_pos": bob.rect.topleft,
                            "world_positions": [rect.topleft for rect in world_objects],
                            "outside_background_x": outside_background_x,
                            "tower_background_y": tower_background_y
                        }
                        transitioning = False
                        

        #Tower movement
        darkness_alpha = darkness.get_alpha()
        if current_area == TOWER:
            if darkness_alpha is not None and darkness_alpha <= 175:
                raining_channel.pause()
                if not lava_channel.get_busy():
                    lava_channel.play(lava_bubbling_sfx, loops=-1)
                if tower_stop_check.y < 0 and not game_paused:
                    for rect in tower_objects + [bob.rect]:
                        rect.move_ip(0, 150*dt)
                    bob.y = float(bob.rect.y)
                elif magma.top > 100 and not game_paused:
                    for rect in lava + [magma]:
                        rect.move_ip(0, -300*dt)
                if tower_stage_two_timer is None:
                    tower_stage_two_timer = pygame.time.get_ticks()
                if arena_timer is None:
                    arena_timer = pygame.time.get_ticks()
                if pygame.time.get_ticks() - tower_stage_two_timer >= 39100:
                    tower_stage_two = True
            if arena_timer is not None and not printed and pygame.time.get_ticks() - arena_timer >= 51200:
                transitioning_to_arena = True

        #Lava scrolling
        if current_area == TOWER and not game_paused:
            lava_offset = (lava_offset + lava_speed * dt) % 100

        #Tower Stage Two
        if tower_stage_two and not arena_started:
            darkness.fill((64, 0, 0))
            lava_speed = -150
            fireball_timer += dt
            if fireball_timer >= 2:
                fireball_timer = 0
                spawn_fireball()
            for fireball in fireballs:
                fireball.update(dt)
            fireballs[:] = [
                fireball for fireball in fireballs
                if not fireball.finished
            ]

        #Arena
        if transitioning_to_arena and not arena_started:
            if level_over:
                pygame.mixer.music.pause()
                shud_down_sfx.play()
                level_complete = title_font.render("LEVEL COMPLETE", False, (32, 32, 32))
                darkness.fill((0, 0, 0))
                in_arena = True
                arena_started = True
                current_area = ARENA
                for rect in world_objects:
                    rect.move_ip(-1970, 7400)
                pumpking.topleft = (1000, 150)
                pumpking_timer = pygame.time.get_ticks()
                pumpking_x = float(pumpking.x)
                pumpking_y = float(pumpking.y)
                sequence_stage = 0
            else:
                end_blocked = True

        #Pumpking entrance
        if pumpking_timer is not None and pygame.time.get_ticks() - pumpking_timer >= 5000:
            speed = 150 * dt
            diagonal_speed = speed / math.sqrt(2)
            if sequence_stage == 0:
                pumpking_x = max(400, pumpking_x - speed)
                pumpking.x = round(pumpking_x)
                if pumpking.x <= 400:
                    sequence_stage = 1
            elif sequence_stage == 1:
                if movement_pause is None:
                    movement_pause = pygame.time.get_ticks()
                if pygame.time.get_ticks() - movement_pause >= 1250:
                    sequence_stage = 2
            elif sequence_stage == 2:
                pumpking_x = max(350, pumpking_x - diagonal_speed)
                pumpking_y = min(250, pumpking_y + diagonal_speed)
                pumpking.x = round(pumpking_x)
                pumpking.y = round(pumpking_y)
                if pumpking_x <= 400 and pumpking_y >= 250:
                    sequence_stage = 3
            elif sequence_stage == 3:
                pygame.mixer.music.unpause()
                if dramatic_pause is None:
                    dramatic_pause = pygame.time.get_ticks()
                if pygame.time.get_ticks() - dramatic_pause >= 200:
                    level_over = False
                    fireballs.clear()
                    darkness.set_alpha(0)
                    transitioning_to_arena = False
                    checkpoint = {
                        "bob_pos": bob.rect.topleft,
                        "world_positions": [rect.topleft for rect in world_objects],
                        "outside_background_x": outside_background_x,
                        "arena_bg_x": arena_bg_x
                    }
                    sequence_stage = -1
                    
        #Arena attack sequence
        if current_area == ARENA and darkness.get_alpha() == 0 and not bob.dying:
            if not sphere_of_death1.finished:
                sphere_of_death1.update(dt)
            if not laser1.finished and sphere_of_death1.finished:
                laser1.update(dt)
                if not laser_channel.get_busy():
                    laser_channel.play(laser_sfx)
            if not sphere_of_death2.finished and laser1.finished:
                laser_channel.stop()
                sphere_of_death2.update(dt)
            if smash1 is None and sphere_of_death2.finished:
                smash1 = Smash(pumpking, bob.rect, bob.jetpack_on and not bob.on_ground, arena_walls)
            if smash1 is not None and not smash1.finished and sphere_of_death2.finished:
                smash1.update(dt)
            if not sphere_of_death3.finished and smash1 is not None and smash1.finished:
                sphere_of_death3.update(dt)
                sphere_of_death3.follow_rect(pumpking)
                if not pumpking_return_started:
                    pumpking_return_position = pygame.Vector2(pumpking.topleft)
                    pumpking_return_started = True
                assert pumpking_return_position is not None
                if not pumpking_returned:
                    pumpking_pos = pumpking_return_position
                    direction = pumpking_target - pumpking_pos
                    distance = direction.length()
                    if distance <= pumpking_speed*dt:
                        pumpking_return_position = pumpking_target.copy()
                        pumpking_target = pygame.Vector2(350, 250)
                        pumpking_returned = True
                    else:
                        movement = direction.normalize()*pumpking_speed*dt
                        pumpking_return_position += movement
                else:
                    direction = pumpking_target - pumpking_return_position
                    distance = direction.length()
                    if distance <= pumpking_speed*dt:
                        pumpking_return_position = pumpking_target.copy()
                        pumpking.center = (400, 300)
                    else:
                        movement = direction.normalize()*pumpking_speed*dt
                        pumpking_return_position += movement
                pumpking.topleft = (round(pumpking_return_position.x), round(pumpking_return_position.y))
            if not laser2.finished and sphere_of_death3.finished:
                laser2.update(dt)
                if not laser_channel.get_busy():
                    laser_channel.play(laser_sfx)
            if not sphere_of_death4.finished and laser2.finished:
                sphere_of_death4.update(dt)
                laser_channel.stop()
            if smash2 is None and sphere_of_death4.finished:
                smash2 = Smash(pumpking, bob.rect, bob.jetpack_on and not bob.on_ground, arena_walls)
            if smash2 is not None and not smash2.finished and sphere_of_death4.finished:
                smash2.update(dt)
            if smash2 is not None and smash2.finished and not pumpking_dead:
                pygame.mixer.music.pause()
                pumpking_dying = True

        #Pumpking death
        if pumpking_dying:
            pumpking_particles = create_disintegration(pumpking_art, pumpking.topleft)
            pumpking_dead = True
            pumpking_dying = False

        #Set up level end
        if pumpking_dead:
            if awkward_wait is None:
                awkward_wait = pygame.time.get_ticks()
            if pygame.time.get_ticks() - awkward_wait >= 5000:
                level_over = True
                yes_really = True
                in_arena = False
                pygame.mixer.music.unpause()

        #Death detection
        if (any(bob.rect.colliderect(spike.rect) for spike in spikes + tower_spikes) or any(bob.rect.colliderect(rect) for rect in lava) or any(bob.rect.colliderect(fireball.rect) for fireball in fireballs) or (bob.rect.bottom < -25 and not bob.jetpack_on) or (bob.rect.colliderect(pumpking) and darkness.get_alpha() == 0)) and not transitioning and not level_over and not transitioning_to_arena:
            bob.start_death()
        #Debugging death detection
        # if (any(bob.rect.colliderect(rect) for rect in lava) or (bob.rect.bottom < -25 and not bob.jetpack_on) or (bob.rect.colliderect(pumpking) and darkness.get_alpha() == 0) and not pumpking_dead) and not transitioning and not level_over and not transitioning_to_arena:
        #     bob.start_death()

        #Checkpoints
        if bob.dying and not bob.death_particles:
            if checkpoint is not None:
                bob.respawn(checkpoint["bob_pos"])
                for rect, pos in zip(world_objects, checkpoint["world_positions"]):
                    rect.topleft = pos
                outside_background_x = checkpoint["outside_background_x"]
                tower_background_y = checkpoint["tower_background_y"] if tower_background_y in checkpoint else 0
                arena_bg_x = checkpoint["arena_bg_x"] if arena_bg_x in checkpoint else 0
                not_pressed.clear()
                not_pressed.extend(buttons + tower_buttons)
                if buttons[0] in pressed:
                    gameplay.extend(wall_zero)
                for k, button in enumerate(tower_buttons):
                    if button in pressed and k == 0:
                        for rect in path_one:
                            if rect in tower_gameplay:
                                tower_gameplay.remove(rect)
                    elif button in pressed and k == 1:
                        for rect in path_two:
                            if rect in tower_gameplay:
                                tower_gameplay.remove(rect)
                    elif button in pressed and k == 2:
                        for obj in path_three:
                            if isinstance(obj, Spike) and obj in tower_spikes:
                                tower_spikes.remove(obj)
                            elif isinstance(obj, pygame.Rect) and obj.height == 20 and obj in tower_passable_gameplay:
                                tower_passable_gameplay.remove(obj)
                            elif isinstance(obj, pygame.Rect) and obj in tower_gameplay:
                                tower_gameplay.remove(obj)
                    elif button in pressed and k == 3:
                        for obj in path_four:
                            if isinstance(obj, Spike) and obj in tower_spikes:
                                tower_spikes.remove(obj)
                            elif isinstance(obj, pygame.Rect) and obj.height == 20 and obj in tower_passable_gameplay:
                                tower_passable_gameplay.remove(obj)
                            elif isinstance(obj, pygame.Rect) and obj in tower_gameplay:
                                tower_gameplay.remove(obj)
                pressed.clear()
                for item in inventory.items:
                    inventory.remove(item)
                camera_locked = current_area in [TOWER, ARENA]
                door_timer_started = False
                time_until_door_closes = 0
                if castle_door in collisions:
                    collisions.remove(castle_door)
                elapsed_time = 0
                previous_progress = 0
                if current_area == TOWER:
                    pygame.mixer.music.stop()
                    pygame.mixer.music.play(loops=-1, start=2.5)
                    fireball_timer = 0
                    tower_stage_two_timer = pygame.time.get_ticks()
                    arena_timer = pygame.time.get_ticks()
                    arena_started = False
                    darkness.fill((0, 0, 0))
                    fireballs.clear()
                    tower_stage_two = False
                    bob.jetpack_on = False
                if current_area == ARENA:
                    pygame.mixer.music.stop()
                    pygame.mixer.music.play(loops=-1, start=54.1)
                    sphere_of_death1.reset()
                    laser1.reset()
                    sphere_of_death2.reset()
                    if smash1 is not None:
                        smash1.reset()
                        smash1 = None
                    sphere_of_death3.reset()
                    pumpking_return_position = None
                    pumpking_return_started = False
                    pumpking_returned = False
                    laser2.reset()
                    sphere_of_death4.reset()
                    if smash2 is not None:
                        smash2.reset()
                        smash2 = None
                    laser_channel.stop()
                    pumpking_dead = False
                    pumpking_particles = []
                    bob.respawn(checkpoint["bob_pos"])
            else:
                bob.dying = False

        #Drawing outside
        outside_background_x = scroll_background(outside, outside_background_x, actual_scroll_x)
        if current_area == HOUSE:
            screen.blit(pumpkings_house, (0, 0))
        elif current_area == TOWER:
            tower_background_y = scroll_background_vertical(bossfight_bg, tower_background_y, round(150*dt))
        elif current_area == ARENA:
            if pumpking_dead:
                screen.blit(arena_bg, (arena_bg_x, 0))
                screen.blit(arena_bg, (arena_bg_x - 800, 0))
            else:
                arena_bg_x = scroll_background(arena_bg, arena_bg_x, round(1200*dt))

        #Drawing objects
        for rect in gameplay:
            if rect.width == 50:
                screen.blit(small_crate, rect.topleft)
            else:
                screen.blit(crate, rect.topleft)
        for rect in fake_gameplay:
            screen.blit(crate, rect.topleft)
            screen.blit(fake_filter, rect.topleft)
        for rect in passable_gameplay:
            screen.blit(passable_art, rect.topleft)
        for rect in not_pressed:
            if rect in [tower_buttons[1], *([tower_buttons[3]] if tower_buttons[2] in pressed else [])]:
                screen.blit(rotated_left_not_pressed_button_art, rect.topleft)
            else:
                screen.blit(rotated_right_not_pressed_button_art, rect.topleft)
        for rect in pressed:
            if rect in [tower_buttons[1], *([tower_buttons[3]] if tower_buttons[2] in pressed else [])]:
                screen.blit(rotated_left_pressed_button_art, rect.topleft)
            else:
                screen.blit(rotated_right_pressed_button_art, rect.topleft)
        for k, rect in enumerate(brick_wall + floor + tower_base + tower_gameplay + tower_fake_gameplay):
            if k % 2 == 0:
                if rect.width == 50:
                    screen.blit(small_brick_art, rect.topleft)
                else:
                    screen.blit(brick_art, rect.topleft)
            else:
                if rect.width == 50:
                    screen.blit(small_other_brick_art, rect.topleft)
                else:
                    screen.blit(other_brick_art, rect.topleft)
            if rect in tower_fake_gameplay:
                screen.blit(fake_filter, rect.topleft)
        for rect in tower_passable_gameplay:
            texture = random.randint(1, 2)
            if texture == 1:
                screen.blit(passable_brick_art, rect.topleft)
            else:
                screen.blit(alt_passable_brick_art, rect.topleft)

        screen.blit(castle_door_art, castle_door.topleft)
        screen.blit(dining_table_art, table.topleft)
        screen.blit(cake_art, cake.topleft)
        screen.blit(other_chair_art, chair.topleft)
        if not inventory.has("Jetpack"):
            screen.blit(jetpack_item, jetpack.topleft)

        #Drawing BOB
        if not in_arena:
            if not bob.dying:
                bob.draw(screen)
            else:
                bob.update_death(dt, screen)

        #Drawing spikes
        for spike in spikes + tower_spikes:
            if spike.flipped:
                screen.blit(pygame.transform.flip(spike_art, False, True), spike.image_rect.topleft)
            else:
                screen.blit(spike_art, spike.image_rect.topleft)

        #Lava
        if tower_stage_two:
            for fireball in fireballs:
                fireball.draw(screen)
        for rect in lava:
            old_clip = screen.get_clip()
            screen.set_clip(rect)
            screen.blit(lava_art, (rect.x - lava_offset, rect.y))
            screen.blit(lava_art, (rect.x + 100 - lava_offset, rect.y))
            screen.set_clip(old_clip)
        pygame.draw.rect(screen, "#ff4400", magma)

        #Arena attack drawing
        if current_area == ARENA and darkness.get_alpha() == 0:
            if not sphere_of_death1.finished:
                sphere_of_death1.draw(screen)
            if not laser1.finished and sphere_of_death1.finished:
                laser1.draw(screen)
            if not sphere_of_death2.finished and laser1.finished:
                sphere_of_death2.draw(screen)
            if smash1 is not None and not smash1.finished and sphere_of_death2.finished:
                pass
            if not sphere_of_death3.finished and smash1 is not None and smash1.finished:
                sphere_of_death3.draw(screen)
            if not laser2.finished and sphere_of_death3.finished:
                laser2.draw(screen)
            if not sphere_of_death4.finished and laser2.finished:
                sphere_of_death4.draw(screen)
            if smash2 is not None and not smash2.finished and sphere_of_death4.finished:
                pass

        #Drawing Pumpking
        if not in_arena and not pumpking_dead:   
            screen.blit(pumpking_art, pumpking.topleft)

        #Drawing rain
        if current_area == OUTSIDE:
            remainder_time, lightning_active, lightning_end_time = raining(dt, rain, darkness, gameplay, transitioning, OUTSIDE, remainder_time, lightning_duration, lightning_active, lightning_end_time)
        if not raining_channel.get_busy():
            raining_channel.play(raining_sfx, loops=-1)

        screen.blit(darkness, (0, 0))

        #Drawing stuff after the level's done
        if in_arena:
            if not bob.dying:
                bob.draw(screen)
            else:
                bob.update_death(dt, screen)
            if pumpking_dead:
                if lightning_flash is None:
                    lightning_flash = pygame.time.get_ticks()
                if pygame.time.get_ticks() - lightning_flash <= 250:
                    screen.blit(lightning_art, (400, 0))
            if pumpking_dead:
                for particle in pumpking_particles:
                    particle.update(dt)
                    particle.draw(screen)
                pumpking_particles = [
                    p for p in pumpking_particles
                    if p.age < p.lifetime
                ]
            else:
                screen.blit(pumpking_art, pumpking.topleft)

        if not transitioning and current_area == OUTSIDE:
            screen.blit(update_text(timer_font, f"Distance: {math.floor(3000 * (1 - progress))}m", (255, 255, 255), 450, -7)[0], update_text(timer_font, f"Distance: {math.floor(3000 * (1 - progress))}m", (255, 255, 255), 450, -7)[1])

        draw_inventory()
        
        #Drawing pause menu
        if game_paused:
            screen.blit(pause_menu, (25, 25))
            pygame.draw.rect(screen, (255, 255, 255), pause_menu_outline, 3)
            screen.blit(pause_menu_title, pause_menu_title_rect)
            screen.blit(play_button_art, play_button.topleft)
            screen.blit(exit_button_art, exit_button.topleft)
            screen.blit(settings_button_art, settings_button.topleft)

        #Drawing settigns menu
        if settings_open:
            screen.blit(settings_menu, (25, 25))
            pygame.draw.rect(screen, (255, 255, 255), settings_menu_outline, 3)
            screen.blit(settings_menu_title, settings_menu_title_rect)
            screen.blit(exit_settings_button_art, settings_exit_button)
            for k in range(len(settings_text)):
                screen.blit(settings_text[k], (100, 150 + 60*k))
            for k in range(len(settings_checkboxes)):
                if k in settings["Checked tickboxes"]:
                    pygame.draw.rect(screen, (192, 192, 192), settings_checkboxes[k])
                    pygame.draw.rect(screen, (255, 255, 255), settings_checkboxes[k], 3)
                else:
                    pygame.draw.rect(screen, (64, 64, 64), settings_checkboxes[k])
                    pygame.draw.rect(screen, (255, 255, 255), settings_checkboxes[k], 3)
            for k in range(len(settings_entries)):
                if k in entry_active:
                    pygame.draw.rect(screen, (92, 92, 92), settings_entries[k])
                    pygame.draw.rect(screen, (255, 255, 255), settings_entries[k], 3)
                else:
                    pygame.draw.rect(screen, (64, 64, 64), settings_entries[k])
                    pygame.draw.rect(screen, (255, 255, 255), settings_entries[k], 3)
            new_fps_text = small_menu_font.render(new_fps, False, (255, 255, 255))
            screen.blit(new_fps_text, (settings_entries[0].x + 5, settings_entries[0].y + 5))

        if level_over:
            alpha_fade(darkness, darkness.get_alpha(), 255, 240)
            screen.blit(level_complete, level_complete_rect)
            if yes_really:
                achievements["Beat Chapter 3"] = True
                unlock_achievement(achievements)
                level_complete = title_font.render("LEVEL COMPLETE", False, (255, 255, 255))
                screen.blit(logo_art, (200, 50))
                if reminder_timer is None:
                    reminder_timer = pygame.time.get_ticks()
                if pygame.time.get_ticks() - reminder_timer <= 2500:
                    screen.blit(escape_text, escape_rect)

        pygame.display.flip()

def level_select(events: list[pygame.event.Event]) -> None:
    global level_select_open, level_menu_just_opened, levels_unlocked, level_two_text, level_three_text

    level_menu = pygame.Surface((750, 550), pygame.SRCALPHA)
    level_menu.fill((0, 0, 0, 223))
    level_menu_rect = pygame.Rect(25, 25, 750, 550)
    level_one_rect = pygame.Rect(30, 30, 690, 100)
    level_two_rect = pygame.Rect(30, 140, 690, 100)
    level_three_rect = pygame.Rect(30, 250, 690, 100)

    for event in events:
        if event.type == pygame.MOUSEBUTTONDOWN:
            cursor_pos = pygame.mouse.get_pos()
            if not level_menu_just_opened:
                if level_one_rect.collidepoint(cursor_pos):
                    pygame.mixer.music.stop()
                    level_one()
                    return
                elif level_two_rect.collidepoint(cursor_pos):
                    if levels_unlocked["Chapter 2"]:
                        pygame.mixer.music.stop()
                        level_two()
                        return
                elif level_three_rect.collidepoint(cursor_pos):
                    if levels_unlocked["Chapter 3"]:
                        pygame.mixer.music.stop()
                        level_three()
                        return
                else:
                    level_select_open = False
            else:
                level_menu_just_opened = False
    
    pygame.draw.rect(level_menu, (64, 64, 64), level_one_rect)
    pygame.draw.rect(level_menu, (64, 64, 64), level_two_rect)
    pygame.draw.rect(level_menu, (64, 64, 64), level_three_rect)
    level_menu.blit(level_one_text, (level_one_rect.topleft[0] + 10, level_one_rect.topleft[1] + 10))
    if levels_unlocked["Chapter 2"]:
        level_two_text = menu_font.render("Chapter Two", False, (255, 255, 255))
    level_menu.blit(level_two_text, (level_two_rect.topleft[0] + 10, level_two_rect.topleft[1] + 10))
    if levels_unlocked["Chapter 3"]:
        level_three_text = menu_font.render("Chapter Three", False, (255, 255, 255))
    level_menu.blit(level_three_text, (level_three_rect.topleft[0] + 10, level_three_rect.topleft[1] + 10))
    screen.blit(level_menu, level_menu_rect.topleft)
    pygame.draw.rect(screen, (255, 255, 255), level_menu_rect, 3)

achievements_scroll = 0
def achievements_menu(events: list[pygame.event.Event]) -> None:
    global achievements_open, achievements_just_opened, achievements, achievements_scroll

    achievements_menu = pygame.Surface((750, 550), pygame.SRCALPHA)
    achievements_menu.fill((0, 0, 0, 223))
    achievements_rect = pygame.Rect(25, 25, 750, 550)
    

    for event in events:
        if event.type == pygame.MOUSEWHEEL:
            achievements_scroll -= event.y * 30

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button in [1, 2, 3]:
            if achievements_just_opened:
                achievements_just_opened = False
            else:
                achievements_open = False

    achievements_scroll = max(0, min(achievements_scroll, 500))
    achievement_rects = []
    for k in range(10):
        rect = pygame.Rect(30, 30 + 110*k - achievements_scroll, 690, 100)
        achievement_rects.append(rect)
        pygame.draw.rect(achievements_menu, (64, 64, 64), rect)

    achievements_menu.blit(achievement_one_text, (achievement_rects[0].left + 10, achievement_rects[0].top + 10))
    achievements_menu.blit(achievement_two_text, (achievement_rects[1].left + 10, achievement_rects[1].top + 10))
    achievements_menu.blit(achievement_three_text, (achievement_rects[2].left + 10, achievement_rects[2].top + 10))
    achievements_menu.blit(achievement_four_text, (achievement_rects[3].left + 10, achievement_rects[3].top + 10))
    achievements_menu.blit(achievement_five_text, (achievement_rects[4].left + 10, achievement_rects[4].top + 10))
    achievements_menu.blit(achievement_six_text, (achievement_rects[5].left + 10, achievement_rects[5].top + 10))
    achievements_menu.blit(achievement_seven_text, (achievement_rects[6].left + 10, achievement_rects[6].top + 10))
    achievements_menu.blit(achievement_eight_text, (achievement_rects[7].left + 10, achievement_rects[7].top + 10))
    achievements_menu.blit(achievement_nine_text, (achievement_rects[8].left + 10, achievement_rects[8].top + 10))
    achievements_menu.blit(menu_font.render("Done" if achievements["Beat Chapter 1"] else "Not Done", False, (255, 255, 255)), (achievement_rects[0].left + 500, achievement_rects[0].top + 10))
    achievements_menu.blit(menu_font.render("Done" if achievements["Beat Chapter 2"] else "Not Done", False, (255, 255, 255)), (achievement_rects[1].left + 500, achievement_rects[1].top + 10))
    achievements_menu.blit(menu_font.render("Done" if achievements["Beat Chapter 3"] else "Not Done", False, (255, 255, 255)), (achievement_rects[2].left + 500, achievement_rects[2].top + 10))
    achievements_menu.blit(menu_font.render("Done" if achievements["TechnoBlade never dies"] else "Not Done", False, (255, 255, 255)), (achievement_rects[3].left + 500, achievement_rects[3].top + 10))
    achievements_menu.blit(menu_font.render("Done" if achievements["thechickenistasty"] else "Not Done", False, (255, 255, 255)), (achievement_rects[4].left + 500, achievement_rects[4].top + 10))
    achievements_menu.blit(menu_font.render("Done" if achievements["BOOOOOOOOOOOO..."] else "Not Done", False, (255, 255, 255)), (achievement_rects[5].left + 500, achievement_rects[5].top + 10))
    achievements_menu.blit(menu_font.render("Done" if achievements["I wanna run away..."] else "Not Done", False, (255, 255, 255)), (achievement_rects[6].left + 500, achievement_rects[6].top + 10))
    achievements_menu.blit(menu_font.render("Done" if achievements["I'm not hungry"] else "Not Done", False, (255, 255, 255)), (achievement_rects[7].left + 500, achievement_rects[7].top + 10))
    achievements_menu.blit(menu_font.render("Done" if achievements["Can't fit through"] else "Not Done", False, (255, 255, 255)), (achievement_rects[8].left + 500, achievement_rects[8].top + 10))
    screen.blit(achievements_menu, achievements_rect.topleft)
    pygame.draw.rect(screen, (255, 255, 255), achievements_rect, 3)

def icon_kit():
    global running, dt, icon_kit_open, bob_art, bob_icon, crouching_art

    pygame.mixer.music.load(ASSETS_DIR / "Music" / "Songs" / "Icon kit music.mp3")
    pygame.mixer.music.play(-1)

    icon_kit_bar = pygame.Surface((800, 200))
    icon_kit_bar.fill((0, 0, 0))
    icon_kit_bar.set_alpha(64)
    icon_kit_bar_rect = pygame.Rect(0, 400, 800, 200)

    icon = pygame.Rect(300, 150, 200, 200)

    mini_icons = [
        pygame.Rect(
            172.5 + (k % 5) * 95,
            415 + (k // 5) * 95,
            75, 75
        )
        for k in range(10)
    ]
    mini_icon_bg = pygame.Surface((75, 75))
    mini_icon_bg.fill((32, 32, 32))

    while running and icon_kit_open:

        dt = clock.tick(settings["FPS"]) / 1000

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    icon_kit_open = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                cursor_pos = pygame.mouse.get_pos()
                for k, rect in enumerate(mini_icons):
                    if rect.collidepoint(cursor_pos):
                        if list(achievements.values())[k-1] or k == 0:
                            bob_art = bobs[k]
                            crouching_art = crouching_arts[k]
                            bob_icon = bob_icons[k]

        screen.fill((64, 64, 64))
        screen.blit(icon_kit_bar, icon_kit_bar_rect.topleft)
        screen.blit(bob_icon, icon.topleft)
        for k, rect in enumerate(mini_icons):
            screen.blit(mini_icon_bg, rect.topleft)
            screen.blit(mini_bobs[k], (rect.left - 10, rect.top) if mini_bobs[k] == fat_bob_art else rect.topleft)

        pygame.display.flip()

    pygame.mixer.music.load(ASSETS_DIR / "Music" / "Songs" / "Main menu music.mp3")
    pygame.mixer.music.play(-1)


def main_menu():
    global running, dt, settings, levels_unlocked, achievements, LEVELS_UNLOCKED, hue_shift, spinning_bob_angle, level_select_open, level_menu_just_opened, main_play_button_art, achievements_open, achievements_just_opened, icon_kit_open

    #Loading stuff
    settings = load_settings()
    levels_unlocked = load_levels()
    achievements = load_achievements()

    #Objects
    main_play_button = pygame.Rect(300, 200, 200, 200)
    achievements_button = pygame.Rect(650, 300, 100, 100)
    spinning_bob = pygame.Rect(100, 250, 100, 100)
    menu_ghost = pygame.Rect(-100, 450, 100, 100)
    menu_other_ghost = pygame.Rect(900, 450, 100, 100)

    #Splash text
    chance = random.randint(1, 1000000000)

    #Ghost move
    def ghost_move() -> None:
        side = random.choice(["Left", "Right"])
        ghost_scroll = 420 * dt
        if side == "Left":
            if menu_ghost.x > 900:
                menu_ghost.move_ip(-1000, 0)
            else:
                menu_ghost.move_ip(ghost_scroll, 0)
        else:
            if menu_other_ghost.x < -100:
                menu_other_ghost.move_ip(1000, 0)
            else:
                menu_other_ghost.move_ip(-ghost_scroll, 0)
        
    #Music
    pygame.mixer.music.load(ASSETS_DIR / "Music" / "Songs" / "Main menu music.mp3")
    pygame.mixer.music.play(-1)

    #Main loop
    while running:

        #Initialisation
        dt_ms = clock.tick(settings["FPS"])
        dt = dt_ms / 1000

        events = pygame.event.get()

        #Event handling
        for event in events:

            #If game is closed
            if event.type == pygame.QUIT:
                running = False

            #If button is pressed
            elif event.type == pygame.MOUSEBUTTONDOWN:
                cursor_pos = pygame.mouse.get_pos()

                #If play button is pressed
                if main_play_button.collidepoint(cursor_pos) and not level_select_open:
                    level_select_open = True
                    level_menu_just_opened = True

                #If achievements button is pressed
                if achievements_button.collidepoint(cursor_pos) and not achievements_open:
                    achievements_open = True
                    achievements_just_opened = True

                #If BOB is pressed
                if spinning_bob.collidepoint(cursor_pos):
                    icon_kit_open = True

        #Drawing artwork on screen
        hue_shift = (hue_shift + 0.2 * dt) % 1
        rainbow_background = rainbow_filter(main_menu_background, hue_shift)
        screen.blit(rainbow_background, (0, 0))

        screen.blit(title_text_one, title_text_one_rect)
        screen.blit(title_text_two, title_text_two_rect)

        spinning_bob_angle += 360 * dt
        rotated_bob = pygame.transform.rotate(spinning_bob_art, spinning_bob_angle)
        rotated_bob_rect = rotated_bob.get_rect(center=spinning_bob.center)
        screen.blit(rotated_bob, rotated_bob_rect)

        screen.blit(menu_ghost_art, menu_ghost.topleft)
        screen.blit(menu_other_ghost_art, menu_other_ghost.topleft)
        ghost_move()

        scaled_button = pulsing(original_play_button_art)
        scaled_rect = scaled_button.get_rect(center=main_play_button.center)
        screen.blit(scaled_button, scaled_rect)

        screen.blit(achievements_button_art, achievements_button.topleft)

        if chance == 1000000000:
            screen.blit(update_text(splash_text_font, "If you are reading this", (255, 255, 255), 550, 0)[0], update_text(splash_text_font, "If you are reading this", (255, 255, 255), 550, 0)[1])
            screen.blit(update_text(splash_text_font, "You should buy some lottery tickets", (255, 255, 255), 550, 1)[0], update_text(splash_text_font, "You should buy some lottery tickets", (255, 255, 255), 550, 1)[1])
        elif chance >= 999999000:
            screen.blit(update_text(splash_text_font, "TheChickenIsOnFire", (255, 255, 255), 550, 0)[0], update_text(splash_text_font, "TheChickenIsOnFire", (255, 255, 255), 550, 0)[1])
        elif chance >= 999000000:
            screen.blit(update_text(splash_text_font, "This is the third rarest message", (255, 255, 255), 550, 0)[0], update_text(splash_text_font, "This is the third rarest message", (255, 255, 255), 550, 0)[1])
        elif chance >= 990000000:
            screen.blit(update_text(splash_text_font, "Top 1% of people", (255, 255, 255), 550, 0)[0], update_text(splash_text_font, "Top 1% of people", (255, 255, 255), 550, 0)[1])
        elif chance >= 900000000:
            screen.blit(update_text(splash_text_font, "This is NOT a Nintendo game", (255, 255, 255), 550, 0)[0], update_text(splash_text_font, "This is NOT a Nintendo game", (255, 255, 255), 550, 0)[1])
        elif chance >= 700000000:
            screen.blit(update_text(splash_text_font, "Say hi to BOB.", (255, 255, 255), 550, 0)[0], update_text(splash_text_font, "Say hi to BOB.", (255, 255, 255), 550, 0)[1])
        elif chance >= 400000000:
            screen.blit(update_text(splash_text_font, "The cake is a lie", (255, 255, 255), 550, 0)[0], update_text(splash_text_font, "The cake is a lie", (255, 255, 255), 550, 0)[1])
        else:
            screen.blit(update_text(splash_text_font, "This is the default message", (255, 255, 255), 550, 0)[0], update_text(splash_text_font, "This is the default message", (255, 255, 255), 550, 0)[1])
            screen.blit(update_text(splash_text_font, "40% chance of getting this", (255, 255, 255), 550, 1)[0], update_text(splash_text_font, "40% chance of getting this", (255, 255, 255), 550, 1)[1])
            screen.blit(update_text(splash_text_font, "Gourmet Race", (255, 255, 255), 550, 2)[0], update_text(splash_text_font, "Gourmet Race", (255, 255, 255), 550, 2)[1])

        if level_select_open:
            level_select(events)

        if achievements_open:
            achievements_menu(events)

        if icon_kit_open:
            icon_kit()

        pygame.display.flip()

main_menu()

#Once loop is exited
pygame.quit()
sys.exit()