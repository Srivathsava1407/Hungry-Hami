"""
Main game logic for the matching game.
"""

import random

import asyncio

from pyscript import web, when

import rules

from js import window , document

from pyodide.ffi import create_proxy, to_js

import death_msg

# fetches the bg_music from index.html
bg_music = document.getElementById("bg-music")

win_sound = document.getElementById("win-sound")
if win_sound:
    win_sound.volume = 0.5

# establish the current rule as None at the start of the game
current_rule = None

hearts = 5

round_objects = []
matching_count = 0
correct_selected = 0
round_number = 0
selected_difficulty = "Easy"
round_active = False
game_over = False
confetti_active = False

COLORS = ["#FF746C", "#9FDDD0", "#B5DAED", "#FFDC82", "#A290B7"]
SIZES = ["small", "big"]
# Replace OBJECT_COUNT = 18 with this:
DIFFICULTY_OBJECT_COUNTS = {
    "Easy": 27,
    "Medium": 36,
    "Hard": 45,
}
SVG_SHAPES = ["hexagon", "square", "triangle", "circle"]

PRIMES = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97}
NON_PRIMES = [n for n in range(1, 101) if n not in PRIMES]

current_rule = rules.get_rule("Easy")
@when("click", ".difficulty-pills")
def choose_difficulty(event):
    """Handles the difficulty selection pill clicks, updating the current rule and UI accordingly."""
    global current_rule, selected_difficulty, round_active

    # Get the clicked button (or closest button if an inner span was clicked)
    clicked_btn = event.target.closest("button")
    if not clicked_btn:
        return

    difficulty_id = clicked_btn.getAttribute("id")
    if difficulty_id not in ["Easy", "Medium", "Hard"]:
        return

    selected_difficulty = difficulty_id
    round_active = False

    # Visual toggle: Remove 'is-selected' from all 3, then add to the clicked one
    for pill_id in ["Easy", "Medium", "Hard"]:
        web.page[pill_id]._dom_element.classList.remove("is-selected")
    
    clicked_btn.classList.add("is-selected")

    # Pick the rule for the selected tier
    current_rule = rules.get_rule(selected_difficulty)

    show_history()

# define the event handler for the start button click
@when("click", "#start-button")
def start_game(event):
    """Starts a new round of the game, initializing the rule, objects, and UI elements."""
    global round_objects, matching_count, correct_selected, hearts, current_rule, round_active, game_over, round_number

    if music_enabled and bg_music.paused:
        bg_music.play()

    # Generate a fresh rule for this round
    current_rule = rules.get_rule(selected_difficulty)

    round_number += 1
    hearts = 5
    game_over = False
    set_Hami("sweet", "A cheerful Hami idle")
    round_objects, matching_count = generate_round(current_rule, selected_difficulty)
    correct_selected = 0
    show_objects(round_objects)
    web.page["screen-menu"].hidden = True
    web.page["screen-game"].hidden = False
    web.page["win-screen"].hidden = True
    web.page["objects"].hidden = False
    web.page["lives"].hidden = False
    web.page["hearts"].textContent = hearts * "❤️"
    web.page["game-message"].hidden = False
    web.page["game-over-screen"].hidden = True
    web.page["correct-history-objects"].innerHTML = ""
    web.page["wrong-history-objects"].innerHTML = ""
    web.page["hami-speech-bubble"].hidden = True
    web.page["Hami_image"]._dom_element.classList.remove("Hami_attack", "Hami_devour", "hami-bounce")
    web.page["background"]._dom_element.classList.remove("evil_gradient")


    round_active = True
    show_history()

# define the event handler for the object selection click
def choose_object(event):
    """Handles the logic when a player selects an object, checking against the current rule and updating the game state."""
    global current_rule, hearts, correct_selected, game_over, round_number, round_active

    if current_rule is None or game_over:
        return

    play_pop_sound()

    # Finds the button even if an SVG or span inside was clicked:
    button = event.target.closest("button")
    if not button:
        return

    index = int(button.getAttribute("data-index"))
    selected_item = round_objects[index]

    if selected_item["selected"]:
        return

    is_correct = matches_rule(selected_item, current_rule)
    selected_item["selected"] = True

    if is_correct:
        web.page["game-message"].textContent = "Correct!"
        correct_selected += 1
        button.disabled = True
        set_Hami("sweet", "A sweet Hami idle")
        if correct_selected == matching_count:
            web.page["game-message"].textContent = "You Win!"
            current_rule = None
            show_win_screen()
    else:
        web.page["game-message"].textContent = "Not that one. Try again"
        button.disabled = True
        hearts -= 1
        set_Hami("worried", "A worried Hami image")
        web.page["hearts"].textContent = hearts * "❤️"
        if hearts == 0:
            game_over = True
            round_active = False
            bg_music.pause()

            # Hide lives and reset history toggle for the evil sequence
            web.page["lives"].hidden = True
            web.page["check"]._dom_element.checked = False
            show_history()

            set_Hami("crazy", "A crazy Hami image jumps onto you")
            web.page["Hami_image"]._dom_element.classList.add("Hami_attack")
            web.page["background"]._dom_element.classList.add("evil_gradient")
            asyncio.create_task(turn_Hami_evil(round_number))
            web.page["game-message"].textContent = "You Lose!"
            web.page["hami-speech-bubble"].hidden = True

    history_inventory(is_correct, button)

# code to create random selection of objects according to current_rule

def matches_rule(item, rule):
    '''Checks if a given item satisfies all conditions of the current rule.'''
    for condition in rule["conditions"]:
        value = item[condition["attribute"]]
        op = condition.get("operator", "equals")

        if op == "even":
            if value % 2 != 0:
                return False
        elif op == "odd":
            if value % 2 == 0:
                return False
        elif op == "multiple_of":
            if value % condition["value"] != 0:
                return False
        elif op == "prime":
            if value not in PRIMES:
                return False
        elif value != condition["value"]:
            return False

    return True

def get_matching_value(condition):
    """Returns a value that SATISFIES the condition."""
    attribute = condition["attribute"]
    op = condition.get("operator", "equals")

    if op == "even":
        return random.choice(range(2, 101, 2))
    elif op == "odd":
        return random.choice(range(1, 101, 2))
    elif op == "multiple_of":
        k = condition["value"]
        return random.choice([n for n in range(1, 101) if n % k == 0])
    elif op == "prime":
        return random.choice(list(PRIMES))
    else:
        return condition["value"]

def get_failing_value(condition):
    """Returns a value that INTENTIONALLY FAILS the condition."""
    attribute = condition["attribute"]
    op = condition.get("operator", "equals")

    if op == "even":
        return random.choice(range(1, 101, 2))
    elif op == "odd":
        return random.choice(range(2, 101, 2))
    elif op == "multiple_of":
        k = condition["value"]
        return random.choice([n for n in range(1, 101) if n % k != 0])
    elif op == "prime":
        return random.choice(NON_PRIMES)
    else:
        possible_values = {
            "color": COLORS,
            "size": SIZES,
            "shape": SVG_SHAPES,
            "number": range(1, 101),
        }.get(attribute)

        failing = [v for v in possible_values if v != condition["value"]]
        return random.choice(failing)

def generate_round(rule, difficulty="Easy"):
    """Generates a new round of objects based on the current rule and difficulty."""
    conditions = rule["conditions"]
    if not conditions:
        raise ValueError("A rule must have at least one condition.")

    # 1. Determine how many objects to spawn based on chosen difficulty
    object_count = DIFFICULTY_OBJECT_COUNTS.get(difficulty, 18)

    # 2. Start with completely random base objects
    items = [
        {
            "color": random.choice(COLORS),
            "size": random.choice(SIZES),
            "shape": random.choice(SVG_SHAPES),
            "number": random.randint(1, 100),
            "selected": False,
        }
        for _ in range(object_count)
    ]

    # 3. Scale winning targets: keep 3 to 6 targets on Easy, up to 7 on Hard
    # This guarantees the board is mostly filled with tricky near-miss traps!
    max_matches = min(object_count - 4, max(4, object_count // 3 + 2))
    matching_count = random.randint(3, max_matches)

    matching_indexes = set(random.sample(range(object_count), matching_count))
    non_matching_indexes = [i for i in range(object_count) if i not in matching_indexes]

    # 4. Make WINNING objects satisfy all conditions
    for index in matching_indexes:
        item = items[index]
        for condition in conditions:
            item[condition["attribute"]] = get_matching_value(condition)

    # 5. Trap generator for non-matching objects
    for index in non_matching_indexes:
        item = items[index]

        if len(conditions) == 1:
            item[conditions[0]["attribute"]] = get_failing_value(conditions[0])
        else:
            fail_condition_index = random.randrange(len(conditions))

            for c_idx, condition in enumerate(conditions):
                attr = condition["attribute"]
                if c_idx == fail_condition_index:
                    item[attr] = get_failing_value(condition)
                else:
                    if random.random() < 0.75:
                        item[attr] = get_matching_value(condition)
                    else:
                        item[attr] = get_failing_value(condition)

    return items, matching_count

# code function to display the randomly generated objects
SHAPE_FILES = {
    "hexagon": "object_shapes/hexagon.svg",
    "square": "object_shapes/square.svg",
    "triangle": "object_shapes/triangle.svg",
    "circle": "object_shapes/circle.svg"
}

SHAPES = list(SHAPE_FILES)

def show_objects(items):
    '''Displays the generated objects on the game screen with appropriate styling and animations.'''
    container = web.page["objects"]
    container.innerHTML = ""

    for index, item in enumerate(items):
        size = "6rem" if item["size"] == "big" else "4rem"
        svg_path = SHAPE_FILES[item["shape"]]

        button = web.button("", classes=["object"])
        button.style["width"] = size
        button.style["height"] = size
        button.style["color"] = item["color"]
        button._dom_element.setAttribute("data-index", str(index))

        # Each object appears 0.05 seconds after the previous one
        button.style["animation-delay"] = f"{index * 0.05}s"

        button.innerHTML = f"""
            <svg class="shape-svg" viewBox="0 0 576 576" aria-hidden="true">
                <use href="{svg_path}#shape"></use>
            </svg>
            <span class="object-number" aria-hidden="true">{item["number"]}</span>
        """

        container.append(button)
        when("click", button)(choose_object)

# function to display the past moves, showing the player which objects were accepted and which weren't in two different sections
def history_inventory(is_correct, clicked_button):
    ''' Updates the history section with a copy of the clicked object, placing it in either the correct or wrong history area based on the player's selection.'''
    destination_id = (
        "correct-history-objects"
        if is_correct
        else "wrong-history-objects"
    )
    destination = web.page[destination_id]

    # 1. Create a copy of the button for the history drawer
    history_copy = clicked_button.cloneNode(True)
    history_copy.disabled = True
    destination._dom_element.appendChild(history_copy)

    # 2. Hide the original button in the main grid so its space stays reserved
    clicked_button.classList.add("is-hidden")

# function to check the display condition for the history section
def show_history():
    '''Controls the visibility of the history section based on difficulty and round state.'''
    is_hard = selected_difficulty == "Hard"
    toggle = web.page["show-history-toggle"]
    checkbox = web.page["check"]

    # Toggle only appears if difficulty is NOT Hard AND a round is currently active
    toggle.hidden = is_hard or not round_active

    if is_hard:
        checkbox.checked = False

    web.page["history"].hidden = (
        is_hard or not round_active or not checkbox.checked
    )

@when("change", "#check")
def history_toggle_changed(event):
    '''Handles the checkbox toggle for showing/hiding the history section.'''
    show_history()

def open_credits_modal(event=None):
    '''Opens the credits modal dialog when the credits button is clicked.'''
    modal = document.getElementById("modal-credits")
    if modal:
        modal.showModal()

def open_instructions_modal(event=None):
    '''Opens the instructions modal dialog when the instructions button is clicked.'''
    modal = document.getElementById("modal-instructions")
    if modal:
        modal.showModal()

def set_Hami(expression, alt_text):
    """Updates the Hami image to reflect the specified expression and alt text."""
    image = web.page["Hami_image"]._dom_element
    image.setAttribute(
        "src",
        f"hamster_images/hamster_{expression}.webp"
    )
    image.setAttribute("alt", alt_text)

async def turn_Hami_evil(round_number_when_lost):
    '''Handles the sequence of events when the player loses, turning Hami evil and triggering the game over screen.'''
    # 1. Brief pause for the crazy Hami jump
    await asyncio.sleep(5)

    # 2. Swap to evil Hami
    if round_number == round_number_when_lost and game_over:
        set_Hami("evil", "An evil Hami staring at you.")

        # 3. Wait 3 seconds while player stares at the evil grin
        await asyncio.sleep(3)

        # 4. Trigger devour animation!
        if round_number == round_number_when_lost and game_over:
            web.page["Hami_image"]._dom_element.classList.add("Hami_devour")

            # 5. Wait for the mouth to fill the screen (2.4s)
            await asyncio.sleep(2.4)

            if round_number == round_number_when_lost and game_over:
                play_horror_drone()

                # Pick a random horror message set
                scenario = random.choice(death_msg.DEATH_SCENARIOS)
                web.page["death-title"].textContent = scenario["title"]
                web.page["death-msg"].textContent = scenario["msg"]
                web.page["btn-respawn"].textContent = scenario["btn"]

                # Update score and reveal the screen
                web.page["death-score-val"].textContent = str(max(0, round_number - 1))
                web.page["game-over-screen"].hidden = False

@when("click", "#btn-respawn")
def handle_respawn(event):
    """Handles the respawn button click, resetting the game state and reloading the page."""
    window.location.reload()


# function to create a pop sound as objects are selected
audio_ctx = None

def play_pop_sound():
    """Generates a quick, satisfying pop sound via Web Audio."""
    global audio_ctx
    try:
        if audio_ctx is None:
            AudioContext = window.AudioContext or window.webkitAudioContext
            audio_ctx = AudioContext.new()

        if audio_ctx.state == 'suspended':
            audio_ctx.resume()

        osc = audio_ctx.createOscillator()
        gain = audio_ctx.createGain()
        now = audio_ctx.currentTime

        osc.type = 'sine'
        osc.frequency.setValueAtTime(400, now)
        osc.frequency.exponentialRampToValueAtTime(800, now + 0.04)
        osc.frequency.exponentialRampToValueAtTime(150, now + 0.12)

        gain.gain.setValueAtTime(0.2, now)
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12)

        osc.connect(gain)
        gain.connect(audio_ctx.destination)

        osc.start(now)
        osc.stop(now + 0.12)
    except Exception as e:
        print(f"Audio error: {e}")

def play_horror_drone():
    """Generates an unsettling low-frequency sub-bass drone via Web Audio."""
    global audio_ctx
    try:
        if audio_ctx is None:
            AudioContext = window.AudioContext or window.webkitAudioContext
            audio_ctx = AudioContext.new()
        if audio_ctx.state == "suspended":
            audio_ctx.resume()

        now = audio_ctx.currentTime

        # Deep sub-bass oscillator (starts at 55Hz, drops to 30Hz)
        osc = audio_ctx.createOscillator()
        gain = audio_ctx.createGain()

        osc.type = "sawtooth"
        osc.frequency.setValueAtTime(55, now)
        osc.frequency.exponentialRampToValueAtTime(30, now + 3.0)

        # Swell in and slowly fade out over 4 seconds
        gain.gain.setValueAtTime(0.01, now)
        gain.gain.exponentialRampToValueAtTime(0.35, now + 0.1)
        gain.gain.exponentialRampToValueAtTime(0.001, now + 4.0)

        osc.connect(gain)
        gain.connect(audio_ctx.destination)

        osc.start(now)
        osc.stop(now + 4.0)
    except Exception as e:
        print(f"Audio drone error: {e}")

def play_click_sound():
    """Generates a crisp, tactile chibi switch-click sound."""
    global audio_ctx
    try:
        if audio_ctx is None:
            AudioContext = window.AudioContext or window.webkitAudioContext
            audio_ctx = AudioContext.new()

        if audio_ctx.state == "suspended":
            audio_ctx.resume()

        osc = audio_ctx.createOscillator()
        gain = audio_ctx.createGain()
        now = audio_ctx.currentTime

        # Triangle wave gives that punchy wooden/tactile button feel
        osc.type = "triangle"

        # Crisp downward pitch drop: 1100Hz -> 320Hz in 45ms
        osc.frequency.setValueAtTime(1100, now)
        osc.frequency.exponentialRampToValueAtTime(320, now + 0.045)

        # Snappy volume envelope: loud initial transient, instant decay
        gain.gain.setValueAtTime(0.22, now)
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.045)

        osc.connect(gain)
        gain.connect(audio_ctx.destination)

        osc.start(now)
        osc.stop(now + 0.045)
    except Exception as e:
        print(f"Click audio error: {e}")

def on_global_click(event):
    """Global click listener to play a click sound for non-object buttons."""
    target = event.target
    if not target:
        return

    # Check if a button or the history checkbox was clicked
    btn = target.closest("button, input[type='checkbox']")
    if btn:
        # In-game objects already have their own pop sound
        if hasattr(btn, "classList") and "object" in btn.classList:
            return
        play_click_sound()

# Register the global listener
document.addEventListener("click", create_proxy(on_global_click))

# Background Music Setup
bg_music.volume = 0.25  # 25% volume is comfortable

music_enabled = True

def start_bg_music():
    """Attempts to play background music if enabled."""
    if music_enabled:
        try:
            # .play() returns a JS Promise
            promise = bg_music.play()
            if promise is not None:
                # Catch browser autoplay restriction silently
                promise.catch(create_proxy(lambda err: print("Autoplay waiting for first player click...")))
        except Exception as e:
            print(f"Audio playback notice: {e}")

def on_first_interaction(event):
    """Starts music on player's first click/touch and removes the listener."""
    start_bg_music()
    # Clean up listeners so this only runs once
    window.removeEventListener("pointerdown", interaction_proxy)
    window.removeEventListener("keydown", interaction_proxy)

# Attach one-time unlock listeners for first click or keypress
interaction_proxy = create_proxy(on_first_interaction)
window.addEventListener("pointerdown", interaction_proxy)
window.addEventListener("keydown", interaction_proxy)

# Try immediate autoplay (works if browser/domain already has high user engagement)
start_bg_music()

@when("click", "#btn-music")
def toggle_music(event):
    """Toggles background music on/off and updates the button state."""
    global music_enabled
    music_enabled = not music_enabled
    
    btn = web.page["btn-music"]._dom_element
    if music_enabled:
        btn.classList.remove("is-muted")
        btn.setAttribute("title", "Mute Music")
        bg_music.play()
    else:
        btn.classList.add("is-muted")
        btn.setAttribute("title", "Unmute Music")
        bg_music.pause()

hami_click_counter = 0

def play_squeak_sound():
    """Generates a tiny, cute high-pitched squeak when Hami is clicked."""
    global audio_ctx
    try:
        if audio_ctx is None:
            AudioContext = window.AudioContext or window.webkitAudioContext
            audio_ctx = AudioContext.new()

        if audio_ctx.state == 'suspended':
            audio_ctx.resume()

        osc = audio_ctx.createOscillator()
        gain = audio_ctx.createGain()
        now = audio_ctx.currentTime

        osc.type = 'sine'
        # Chirp from 650Hz up to 1200Hz, then settling at 900Hz
        osc.frequency.setValueAtTime(650, now)
        osc.frequency.exponentialRampToValueAtTime(1200, now + 0.07)
        osc.frequency.exponentialRampToValueAtTime(850, now + 0.15)

        gain.gain.setValueAtTime(0.18, now)
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.15)

        osc.connect(gain)
        gain.connect(audio_ctx.destination)

        osc.start(now)
        osc.stop(now + 0.15)
    except Exception as e:
        print(f"Squeak audio error: {e}")

@when("click", "#Hami_image")
async def on_hami_clicked(event=None):
    '''Handles the click event on Hami's image, triggering a squeak sound, animation, and speech bubble with a cute phrase.'''
    global hami_click_counter
    # Don't squeak if Hami is crazy or evil!
    if game_over or hearts <= 0:
        return

    hami_click_counter += 1
    current_click = hami_click_counter

    # 1. Trigger the squish-bounce animation
    img = web.page["Hami_image"]._dom_element
    img.classList.remove("hami-bounce")
    _ = img.offsetWidth  # Reflow trick to restart CSS animation immediately
    img.classList.add("hami-bounce")

    # 2. Pick a cute hungry quote
    hungry_phrases = [
        "I'm so hungry! 🌻",
        "Feed me please! ✨",
        "My tummy is rumbling! 🌰",
        "Got any sunflower seeds? (｡♥‿♥｡)",
        "Hami needs snacks! 🍓",
        "Don't forget to read the instructions on top right corner (^◕.◕^)ﾉ"
    ]
    bubble = web.page["hami-speech-bubble"]
    bubble.textContent = random.choice(hungry_phrases)
    bubble.hidden = False

    # 3. Play the squeak SFX
    play_squeak_sound()

    # 4. Hide bubble after 2.2 seconds (unless another click happened)
    await asyncio.sleep(2.2)
    if hami_click_counter == current_click:
        bubble.hidden = True

def show_win_screen():
    '''Displays the win screen with celebratory effects when the player wins the round.'''
    global game_over, round_active
    game_over = True
    round_active = False

    # 1. Pause background music and play win sound (if sound is enabled)
    if music_enabled:
        bg_music.pause()
        if win_sound:
            win_sound.currentTime = 0
            win_sound.play()

    # 2. Hide the round elements and the status prompt
    web.page["objects"].hidden = True
    web.page["lives"].hidden = True
    web.page["show-history-toggle"].hidden = True
    web.page["history"].hidden = True
    web.page["game-message"].hidden = True

    # 3. Reveal the win screen
    web.page["win-screen"].hidden = False
    launch_win_confetti()
    asyncio.create_task(run_win_cannons())

    # 4. Sweet happy Hami celebration
    set_Hami("sweet", "A celebratory happy Hami")


@when("click", "#btn-play-again")
def on_play_again(event):
    '''Handles the "Play Again" button click, resetting the game state and returning to the main menu.'''
    global game_over, round_active, confetti_active

    # Stop win fanfare if still ringing
    if win_sound:
        win_sound.pause()
        win_sound.currentTime = 0

    confetti_active = False

    # Resume background music if music toggle is on
    if music_enabled and bg_music.paused:
        bg_music.play()

    # 1. Hide the win screen and game view
    web.page["win-screen"].hidden = True
    web.page["screen-game"].hidden = True

    # 2. Return to the main menu
    web.page["screen-menu"].hidden = False

    # 3. Update the menu status subtitle so the player sees their progress
    rule_msg = web.page["game-rule"]
    if rule_msg:
        rule_msg.textContent = f"Round {round_number} Cleared! Ready for Round {round_number + 1}?"

    game_over = False
    round_active = False

    # 4. Hide gameplay utility bar items on the menu
    web.page["lives"].hidden = True
    show_history()

confetti_colors = ["#ff758f", "#ffb3c1", "#c1fba4", "#7bf1a8", "#ffbe0b", "#9d4edd"]

def launch_win_confetti():
    """Fires a celebratory burst of cute chibi-colored confetti."""
    global confetti_colors
    try:
        if hasattr(window, "confetti"):
            options = to_js({
                "particleCount": 80,
                "spread": 70,
                "origin": {"y": 0.6},
                "colors": confetti_colors
            }, dict_converter=window.Object.fromEntries)
            
            window.confetti(options)
    except Exception as e:
        print(f"Confetti error: {e}")

def fire_cannon_shot():
    """Fires one burst from the left and right corners using to_js."""
    global confetti_colors
    if not hasattr(window, "confetti"):
        return

    # Left cannon (shoots up and right)
    left_opts = to_js({
        "particleCount": 80,
        "angle": 60,
        "spread": 55,
        "origin": {"x": 0.0, "y": 0.5},
        "colors": confetti_colors
    }, dict_converter=window.Object.fromEntries)
    window.confetti(left_opts)

    # Right cannon (shoots up and left)
    right_opts = to_js({
        "particleCount": 80,
        "angle": 120,
        "spread": 55,
        "origin": {"x": 1.0, "y": 0.5},
        "colors": confetti_colors
    }, dict_converter=window.Object.fromEntries)
    window.confetti(right_opts)


async def run_win_cannons():
    """Loops cannon bursts every 250ms for up to 5 seconds unless cancelled."""
    global confetti_active
    confetti_active = True

    # 20 iterations * 0.25 seconds = 5.0 seconds total
    for _ in range(20):
        if not confetti_active:
            break
        fire_cannon_shot()
        await asyncio.sleep(0.25)

    confetti_active = False
