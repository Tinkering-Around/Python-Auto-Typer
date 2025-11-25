# Human Typing Simulator

A Python-based auto-typer that simulates authentic human typing behavior with realistic timing, errors, and corrections.

## Features

### Realistic Typing Behavior
- **Natural Typing Speed**: Averages 40-52 WPM with normal distribution (239ms ± 112ms)
- **Word Complexity Detection**: Slows down 2-3x for complex or unfamiliar words
- **Typist Profiles**: Choose from slow (25-35 WPM), average (40-52 WPM), or fast (60-80 WPM) typists
- **Variable IKI**: Inter-keystroke intervals range from 120ms (fast) to 480ms (slow)

### Human-Like Pauses
- **Punctuation Pauses**: Commas (300-600ms), periods (600-1200ms)
- **Cognitive Pauses**: 500-2000ms thinking pauses between sentences
- **Micro-Breaks**: 2-5 second breaks every 50-100 words

### Error Simulation
- **Realistic Error Rate**: 1.17% per keystroke (configurable by profile)
- **Error Types**: 59% substitutions, 29% omissions, 12% insertions
- **Error Correction**: 85% of errors detected after 1-3 keystrokes
- **Correction Delays**: 400-800ms per backspace correction

### Advanced Behaviors
- **Rollover Typing**: 25-40% of keystrokes overlap by ~30ms
- **Repeated Letter Speedup**: 40-60ms faster for repeated letters
- **Hand-Specific Delays**: Right hand slightly faster (5%)
- **Distraction Mode**: 50-200% slower typing when cognitively loaded

### CLI Interface
- Colorful, user-friendly command-line interface
- Easy file selection from current directory
- **Time Estimation**: Shows estimated typing duration for each profile before you start
- 10-second countdown timer before typing starts
- Real-time statistics display
- Fail-safe: move mouse to top-left corner to abort


## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Run the CLI interface
python cli.py
```

### Quick Start

1. Run `python cli.py`
2. Select your text file (.txt)
3. Choose distraction mode (optional)
4. Choose typing profile (slow/average/fast) - **see estimated time for each profile**
5. After countdown, click where you want to type
6. Watch the authentic typing simulation!

### Typist Profiles

- **Slow Typist**: 25-35 WPM, higher error rate (1.5%), less rollover
- **Average Typist**: 40-52 WPM, standard error rate (1.17%), moderate rollover
- **Fast Typist**: 60-80 WPM, lower error rate (1.0%), more rollover

## Files

- `auto_typer.py`: Core typing simulation engine
- `cli.py`: Beautiful command-line interface
- `requirements.txt`: Python dependencies
- `sample.txt`: Sample text for testing

## Technical Details

### Timing Distributions
- Base delays use normal (Gaussian) distribution
- Punctuation pauses use uniform random distribution
- Complex word detection triggers 2-3x slowdown
- All timings have natural variation to avoid robotic patterns

### Error Simulation
- Substitution errors use QWERTY keyboard neighbor mapping
- Errors are detected with configurable probability
- Corrections happen after 1-3 additional keystrokes
- Multiple errors can be pending correction simultaneously

### Keyboard Modeling
- QWERTY layout with neighbor key mapping
- Hand-specific timing variations
- Rollover behavior for faster, more natural typing
- Finger-specific delays for realism

## Safety

The application uses PyAutoGUI's fail-safe feature:
- **To abort at any time**: Move mouse to top-left corner of screen
- This immediately stops all typing

## Examples

### Basic Usage
```bash
python cli.py
# Select sample.txt
# Choose "Average Typist"
# Wait for countdown
# Click in your text editor
```

### Distracted Typing
```bash
python cli.py
# Select your file
# Choose any profile
# Enable distraction mode
# Typing will be 50-200% slower
```

## Credits

Based on research in human typing behavior, including:
- Inter-keystroke interval studies
- Error rate and correction behavior analysis
- Rollover typing research
- Cognitive load impact on typing speed

This project is provided as-is for educational and testing purposes.
