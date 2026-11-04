# Hi there, I'm Nathanael Zamora Satria Nugroho 👋

Full-stack developer (Python, Node.js, TS) | Intern @ PT Cipta Sistem Solusindo | CS Student @ UKSW | Semarang, Indonesia

- 🔭 I’m currently working on web & mobile projects
- 🌱 I’m learning system design, DevOps, and AI integration
- 💬 Ask me about Python, FastAPI, Next.js, or TypeScript
- 📫 Reach me at nathanaelzamora.business@gmail.com

A modern, visually stunning Snake game built with Python and Pygame featuring smooth animations, particle effects, and beautiful UI design.

**Created for S1 HMPTI UKSW (Universitas Kristen Satya Wacana)**

## Features

### 🎮 Gameplay
- **Classic Snake mechanics** with modern enhancements
- **HMPTI Blue Theme** - Professional blue color scheme
- **Player Name System** - Enter your name before playing
- **Leaderboard** - Top 10 scores with player names
- **Multiple food types:**
  - 🔴 Normal food: +10 points, grows snake by 1
  - 🟡 Bonus food: +50 points, grows snake by 2
  - 🔵 Speed food: +25 points, increases game speed

### 🎨 Visual Design
- **Blue gradient backgrounds** for HMPTI theme
- **Interactive button menus** with hover effects
- **Visible grid lines** for better gameplay
- **Particle effects** when eating food
- **Smooth animations** and pulsing food
- **Glowing effects** on snake head and UI elements
- **Modern UI** with score panel and real-time statistics

### 🏆 Game Features
- **Interactive button interface** for easy navigation
- **Player name input** before each game
- **Unique name leaderboard** - same names update scores instead of duplicating
- **Leaderboard system** (top 10 scores saved)
- **Smart score tracking** - only updates if new score is higher
- **High score tracking** (automatically saved)
- **Progressive speed increase** with speed food
- **Pause functionality**
- **Restart anytime**
- **Mouse and keyboard controls**

## Controls

### Menu
- **Click "Start Game"** or **SPACE** - Enter name and start game
- **Click "Leaderboard"** or **L** - View leaderboard
- **Click "Quit"** or **ESC** - Exit game

### Name Input
- **Type** - Enter your name (max 15 characters)
- **Click "Confirm"** or **ENTER** - Confirm and start game
- **Click "Back"** or **ESC** - Return to menu
- **BACKSPACE** - Delete character

### During Game
- **WASD** or **Arrow Keys** - Move snake
- **P** - Pause/Resume
- **R** - Restart (enter new name)
- **ESC** - Pause game

### Pause Screen
- **Click "Resume"** or **P** - Resume game
- **Click "Restart"** or **R** - Restart with new name
- **Click "Menu"** or **ESC** - Return to menu

### Game Over Screen
- **Click "Restart"** or **R** - Restart with new name
- **Click "Leaderboard"** or **L** - View leaderboard
- **Click "Menu"** or **ESC** - Return to menu

### Leaderboard
- **Click "Back to Menu"** or **ESC** - Return to menu

## Installation & Setup

1. **Ensure Python 3.7+ is installed**
2. **Install required dependencies:**
   ```bash
   pip install pygame
   ```
3. **Run the game:**
   ```bash
   python snake_game.py
   ```

## Game Rules

1. **Eat food** to grow your snake and increase your score
2. **Avoid walls** - hitting the edges ends the game
3. **Avoid yourself** - running into your own body ends the game
4. **Collect special food** for bonus points and effects
5. **Survive as long as possible** to achieve the highest score

## Technical Features

- **Object-oriented design** with clean, maintainable code
- **Particle system** for visual effects
- **State management** for different game screens
- **Smooth 60 FPS** gameplay
- **Automatic save system** for high scores
- **Responsive UI** that scales with window size

## File Structure

```
snake/
├── snake_game.py         # Main game file
├── high_score.json       # High score storage (auto-generated)
├── leaderboard.json      # Leaderboard storage (auto-generated)
├── README.md            # This file
└── PERFORMANCE_OPTIMIZATIONS.md  # Performance details
```

## Game Statistics

The game tracks and displays:
- Current score
- High score (persistent across sessions)
- Current game speed
- Player name during gameplay
- Top 10 leaderboard with unique names and scores
- Score update notifications (when improving personal best)

## Tips for High Scores

1. **Plan your path** - don't get trapped in corners
2. **Use walls strategically** - spiral movements can be effective
3. **Go for speed food** - higher speed means more opportunities for points
4. **Stay calm** - the game gets faster, but don't panic
5. **Practice makes perfect** - learn the snake's movement patterns

## Credits

Built with love using:
- **Python 3.13**
- **Pygame** for graphics and game engine
- **Modern game design principles**

Enjoy playing! 🎮✨