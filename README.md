<div align="center">

# 🌻 Hungry Hami 🐹

**Version. 1.2.5**

**A deceptively cute pattern-matching game that takes an unexpected, psychological turn.**

[🎮 Play Live Demo](https://srivathsava1407.github.io/Hungry-Hami/) • [Report Bug](https://github.com/Srivathsava1407/Hungry-Hami/issues) • [Request Feature](https://github.com/Srivathsava1407/Hungry-Hami/issues)

</div>

---
<p align="center">
  <img src="hamster_images/hamster_sweet.webp" width="180" alt="Sweet Hami">
</p>

## 📖 Overview

At first glance, **Hungry Hami** looks like a charming, pastel-colored arcade game where players help keep an adorable chibi hamster fed by picking objects that match given rules. 

However, inspired by psychological subversion in games like *Doki Doki Literature Club*, Hami's patience is thin. As your hearts deplete, Hami’s cheerful expression twists from sweet to worried, then crazy, and finally evil. Fail to feed Hami correctly, and the game violently sheds its pastel skin—triggering an unsettling analog horror devour sequence and plunging you into the darkness of the belly void.

---

## 🎮 Game Modes & Difficulty Tiers

| Tier | Object Count | Rule Mechanics | History Log |
| :--- | :---: | :--- | :---: |
| **Easy** | **12** | Single-attribute prompts (e.g. *Color: Rose*, *Size: Small*). | Available |
| **Medium** | **18** | Multi-attribute prompts (e.g. *Big + Lilac*, *Small + Mint*) with near-miss traps. | Available |
| **Hard** | **24** | Advanced mathematical rules (Primes, Multiples, Odd/Even) and dense decoys. | Disabled |

---

## 🕹️ How to Play

1. **Select a difficulty level:** Pick a difficulty level for each round and click on "PLAY GAME".
2. **Select Matching Objects:** Click only the shapes that strictly satisfy all conditions of the active rule.
3. **Guard Your Hearts (❤️ x5):**
   - Correct selections clear the object from the board.
   - Mistakes cost 1 heart and agitate Hami.
4. **Survive or Be Consumed:** Clear all matching items to trigger the victory screen. Run out of hearts, and Hami will devour your screen.

---

## 🔮 Roadmap & Upcoming Features

Here is a preview of the mechanics, visual updates, and quality-of-life enhancements planned for upcoming versions:

- [ ]  Periodic Aesthetic & Seasonal Themes:
- [ ]  Expanded Shape Roster:
- [ ]  "Nightmare" Hard Mode & Advanced Rules:
- [ ]  Interactive "Ask Hami for a Hint":
- [ ]  Dedicated Settings Deck:
> Have an idea or feature suggestion? Feel free to [open an issue](https://github.com/Srivathsava1407/Hungry-Hami/issues) to share your thoughts!

---

## 🛠️ Architecture & Tech Stack

```text
├── Presentation Layer   ──> HTML5, CSS3 Grid/Flexbox, Google Fonts (Rancho, Nosifer, Special Elite)
├── Logic Layer          ──> Python 3.11+ compiled via PyScript / Pyodide WASM
├── Audio Engine         ──> Web Audio API (Synthesizers) + HTML5 Audio (Chiptune BGM)
└── FX Engine            ──> Canvas-Confetti (via Pyodide Foreign Function Interface)
