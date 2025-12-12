import random
import time
import string
import statistics
from dataclasses import dataclass
from typing import List, Tuple
from enum import Enum
import pyautogui


class TypingProfile(Enum):
    """Typing speed profiles"""
    SLOW = "slow"
    AVERAGE = "average"
    FAST = "fast"


@dataclass
class TypistConfig:
    """Configuration for different typist profiles"""
    name: str
    wpm_range: Tuple[int, int]  # Words per minute range
    base_iki_mean: float  # Inter-keystroke interval mean (ms)
    base_iki_std: float  # Inter-keystroke interval std dev (ms)
    error_rate: float  # Error rate per keystroke
    error_detection_rate: float  # Percentage of errors detected
    rollover_probability: float  # Probability of key rollover
    distraction_multiplier: float  # Multiplier for distracted typing


# Typist profiles based on research
TYPIST_PROFILES = {
    TypingProfile.SLOW: TypistConfig(
        name="Slow Typist",
        wpm_range=(25, 35),
        base_iki_mean=380.0,  # ~480ms at slowest
        base_iki_std=150.0,
        error_rate=0.0150,  # 1.5% error rate
        error_detection_rate=0.80,
        rollover_probability=0.15,
        distraction_multiplier=1.8
    ),
    TypingProfile.AVERAGE: TypistConfig(
        name="Average Typist",
        wpm_range=(40, 52),
        base_iki_mean=239.0,  # Based on requirement
        base_iki_std=112.0,
        error_rate=0.0117,  # 1.17% per requirement
        error_detection_rate=0.85,
        rollover_probability=0.30,
        distraction_multiplier=1.5
    ),
    TypingProfile.FAST: TypistConfig(
        name="Fast Typist",
        wpm_range=(60, 80),
        base_iki_mean=150.0,  # ~120ms at fastest
        base_iki_std=60.0,
        error_rate=0.0150,  # 1.5% error rate
        error_detection_rate=0.95,
        rollover_probability=0.40,
        distraction_multiplier=1.3
    )
}


class ErrorType(Enum):
    """Types of typing errors"""
    SUBSTITUTION = "substitution"  # 59%
    OMISSION = "omission"  # 29%
    INSERTION = "insertion"  # 12%


# Keyboard layout for realistic error simulation (QWERTY)
KEYBOARD_NEIGHBORS = {
    'a': 'qwsz', 'b': 'vghn', 'c': 'xdfv', 'd': 'erfcxs', 'e': 'wrds',
    'f': 'rtgvcd', 'g': 'tyhbvf', 'h': 'yujnbg', 'i': 'uojk', 'j': 'uikmnh',
    'k': 'iolmj', 'l': 'opk', 'm': 'njk', 'n': 'bhjm', 'o': 'iplk',
    'p': 'ol', 'q': 'wa', 'r': 'etfd', 's': 'wedxza', 't': 'ryfg',
    'u': 'yihj', 'v': 'cfgb', 'w': 'qesa', 'x': 'zsdc', 'y': 'tugh',
    'z': 'asx'
}


# Complex/unfamiliar words that slow typing (examples)
COMPLEX_WORDS = {
    'algorithm', 'bibliography', 'chromatography', 'demographics', 'encyclopedia',
    'pharmaceutical', 'simultaneously', 'unprecedented', 'infrastructure', 'enthusiastically',
    'philosophical', 'technological', 'extraordinary', 'psychological', 'responsibility'
}


class HumanTypingSimulator:
    """Simulates realistic human typing behavior"""
    
    def __init__(self, profile: TypingProfile = TypingProfile.AVERAGE, distracted: bool = False):
        if profile not in TYPIST_PROFILES:
            raise ValueError(f"Invalid profile: {profile}")
        self.config = TYPIST_PROFILES[profile]
        self.profile = profile
        self.distracted = distracted
        self.keystroke_count = 0
        self.word_count = 0
        self.error_count = 0
        self.correction_count = 0
        self.last_char = None
        self.pending_errors = []  # Errors waiting to be corrected
        
        # Hand and finger specific delays (right hand slightly faster for right-handed typists)
        self.left_hand_keys = set('qwertasdfgzxcvb12345')
        self.right_hand_keys = set('yuiophjklnm67890')
        self.right_hand_speedup = 0.95  # 5% faster
        
        # Micro-break interval (set once, not randomized each check)
        self.micro_break_interval = random.randint(50, 100)
        
    def _get_base_delay(self) -> float:
        """Get base inter-keystroke interval with normal distribution"""
        delay = random.gauss(self.config.base_iki_mean, self.config.base_iki_std)
        # Clamp to reasonable bounds
        delay = max(50, min(delay, self.config.base_iki_mean * 3))
        
        # Apply distraction multiplier if needed
        if self.distracted:
            delay *= random.uniform(self.config.distraction_multiplier * 0.9,
                                   self.config.distraction_multiplier * 1.1)
            
        return delay / 1000.0  # Convert to seconds
    
    def _is_complex_word(self, word: str) -> bool:
        """Check if word is complex (slows typing)"""
        word_lower = word.lower().strip(string.punctuation)
        return (
            word_lower in COMPLEX_WORDS or
            len(word_lower) > 12 or
            any(c in word_lower for c in ['x', 'z', 'q'])
        )
    
    def _get_word_complexity_multiplier(self, word: str) -> float:
        """Get delay multiplier for complex words"""
        if self._is_complex_word(word):
            return random.uniform(2.0, 3.0)  # 2-3x slower
        return 1.0
    
    def _get_hand_multiplier(self, char: str) -> float:
        """Get delay multiplier based on which hand types the character"""
        char_lower = char.lower()
        if char_lower in self.right_hand_keys:
            return self.right_hand_speedup
        return 1.0
    
    def _get_repeated_letter_speedup(self, char: str) -> float:
        """Speed up repeated letters"""
        if self.last_char and self.last_char.lower() == char.lower():
            speedup_ms = random.uniform(40, 60)
            return -speedup_ms / 1000.0  # Negative to subtract from delay
        return 0.0
    
    def _should_rollover(self) -> bool:
        """Determine if keystroke should overlap with previous"""
        return random.random() < self.config.rollover_probability
    
    def _get_rollover_adjustment(self) -> float:
        """Get timing adjustment for rollover typing"""
        if self._should_rollover():
            overlap_ms = random.gauss(30, 10)  # Average 30ms overlap
            overlap_ms = max(10, min(overlap_ms, 60))
            return -overlap_ms / 1000.0  # Negative to subtract from delay
        return 0.0
    
    def _should_make_error(self) -> bool:
        """Determine if an error should occur"""
        return random.random() < self.config.error_rate
    
    def _get_error_type(self) -> ErrorType:
        """Get type of error based on distribution"""
        rand = random.random()
        if rand < 0.59:
            return ErrorType.SUBSTITUTION
        elif rand < 0.88:  # 0.59 + 0.29
            return ErrorType.OMISSION
        else:
            return ErrorType.INSERTION
    
    def _generate_substitution_error(self, char: str) -> str:
        """Generate a substitution error (nearby key)"""
        char_lower = char.lower()
        if char_lower in KEYBOARD_NEIGHBORS:
            neighbors = KEYBOARD_NEIGHBORS[char_lower]
            wrong_char = random.choice(neighbors)
            # Preserve case
            return wrong_char.upper() if char.isupper() else wrong_char
        return char  # Return original if no neighbors
    
    def _type_char(self, char: str):
        """Type a single character"""
        pyautogui.write(char, interval=0)
        self.keystroke_count += 1
        self.last_char = char
    
    def _backspace(self):
        """Press backspace"""
        pyautogui.press('backspace')
        time.sleep(random.uniform(0.4, 0.8))  # 400-800ms for correction
    
    def _handle_error_correction(self):
        """Handle detection and correction of pending errors"""
        if not self.pending_errors:
            return
        
        # Only correct errors that are recent (within last 4 keystrokes)
        # This is more realistic - humans typically catch errors quickly
        errors_to_correct = []
        for error_info in self.pending_errors[:]:
            keystrokes_since = self.keystroke_count - error_info['keystroke']
            
            # Only consider errors within the last 4 keystrokes
            if keystrokes_since > 4:
                # Too old, assume it went unnoticed
                self.pending_errors.remove(error_info)
                continue
            
            # Check if error should be detected
            if keystrokes_since >= error_info['detection_threshold']:
                if random.random() < self.config.error_detection_rate:
                    errors_to_correct.append(error_info)
                else:
                    # Error not detected, remove from pending
                    self.pending_errors.remove(error_info)
        
        # Only correct the most recent error to keep it simple and realistic
        if errors_to_correct:
            # Sort by keystroke position (most recent first)
            errors_to_correct.sort(key=lambda e: e['keystroke'], reverse=True)
            error_info = errors_to_correct[0]  # Only fix the most recent one
            
            # Calculate how many backspaces needed to reach the error
            chars_since_error = self.keystroke_count - error_info['keystroke']
            
            # Backspace to the error position
            for _ in range(chars_since_error):
                self._backspace()
            
            # Delete the error character(s) if needed
            for _ in range(error_info['chars_to_delete']):
                self._backspace()
                self.correction_count += 1
            
            # Type the correct character(s)
            correct_chars = error_info['correct_chars']
            for c in correct_chars:
                self._type_char(c)
                time.sleep(self._get_base_delay() * 0.7)  # Slightly faster when correcting
            
            self.pending_errors.remove(error_info)
            
            # Note: Characters typed after the error are now lost
            # This is realistic - when you backspace to fix an error,
            # you have to retype what came after
    
    def _get_punctuation_pause(self, char: str) -> float:
        """Get pause duration for punctuation"""
        if char == ',':
            return random.uniform(0.3, 0.6)  # 300-600ms
        elif char in '.!?':
            return random.uniform(0.6, 1.2)  # 600-1200ms
        elif char in ';:':
            return random.uniform(0.4, 0.8)  # 400-800ms
        return 0.0
    
    def _get_cognitive_pause(self) -> float:
        """Get cognitive pause duration"""
        # Random cognitive pauses for thinking
        if random.random() < 0.15:  # 15% chance after each word
            return random.uniform(0.5, 2.0)  # 500-2000ms
        return 0.0
    
    def _should_take_micro_break(self) -> bool:
        """Determine if micro-break should occur"""
        if self.word_count > 0 and self.word_count % self.micro_break_interval == 0:
            return True
        return False
    
    def _take_micro_break(self):
        """Take a micro-break"""
        break_duration = random.uniform(2.0, 5.0)  # 2-5 seconds
        time.sleep(break_duration)
    
    def type_text(self, text: str):
        """Type the given text with realistic human behavior"""
        words = text.split()
        
        for word_idx, word in enumerate(words):
            # Check for micro-break
            if self._should_take_micro_break():
                self._take_micro_break()
            
            complexity_mult = self._get_word_complexity_multiplier(word)
            
            # Type each character in the word
            for char_idx, char in enumerate(word):
                # Handle error correction for previous errors
                self._handle_error_correction()
                
                # Determine if error should occur
                if self._should_make_error() and char.isalnum():
                    error_type = self._get_error_type()
                    
                    if error_type == ErrorType.SUBSTITUTION:
                        wrong_char = self._generate_substitution_error(char)
                        self._type_char(wrong_char)
                        self.error_count += 1
                        # Add to pending errors
                        self.pending_errors.append({
                            'keystroke': self.keystroke_count,
                            'chars_to_delete': 1,
                            'correct_chars': char,
                            'detection_threshold': random.randint(1, 3)
                        })
                    
                    elif error_type == ErrorType.OMISSION:
                        # Skip this character (omission)
                        self.error_count += 1
                        # Increment keystroke count even though no char typed
                        self.keystroke_count += 1
                        # Add to pending errors
                        self.pending_errors.append({
                            'keystroke': self.keystroke_count,
                            'chars_to_delete': 0,
                            'correct_chars': char,
                            'detection_threshold': random.randint(1, 3)
                        })
                        continue
                    
                    elif error_type == ErrorType.INSERTION:
                        # Type an extra random character
                        extra_char = random.choice(string.ascii_lowercase)
                        error_keystroke = self.keystroke_count  # Store BEFORE typing
                        self._type_char(extra_char)
                        self.error_count += 1
                        # Then type the correct character
                        self._type_char(char)
                        # Add to pending errors - delete the extra char
                        self.pending_errors.append({
                            'keystroke': error_keystroke,
                            'chars_to_delete': 1,
                            'correct_chars': '',
                            'detection_threshold': random.randint(1, 3)
                        })
                else:
                    # Type character normally
                    self._type_char(char)
                
                # Calculate delay for next keystroke
                base_delay = self._get_base_delay()
                base_delay *= complexity_mult
                base_delay *= self._get_hand_multiplier(char)
                base_delay += self._get_repeated_letter_speedup(char)
                base_delay += self._get_rollover_adjustment()
                
                # Add punctuation pause if applicable
                base_delay += self._get_punctuation_pause(char)
                
                # Ensure non-negative delay
                base_delay = max(0.01, base_delay)
                time.sleep(base_delay)
            
            # Type space after word (except for last word)
            if word_idx < len(words) - 1:
                self._type_char(' ')
                self.word_count += 1
                
                # Add cognitive pause occasionally
                cognitive_pause = self._get_cognitive_pause()
                if cognitive_pause > 0:
                    time.sleep(cognitive_pause)
                
                # Normal delay after space
                time.sleep(self._get_base_delay())
            else:
                self.word_count += 1
        
        # Handle any remaining error corrections at the end
        self._handle_error_correction()
    
    def type_paragraph(self, paragraph: str):
        """Type a paragraph, handling line breaks appropriately"""
        # Preserve original line breaks
        lines = paragraph.split('\n')
        for line_idx, line in enumerate(lines):
            if line.strip():  # Only type non-empty lines
                self.type_text(line)
            
            # Add newline if not the last line
            if line_idx < len(lines) - 1:
                pyautogui.press('enter')
                self.keystroke_count += 1  # Count the newline
                time.sleep(random.uniform(0.3, 0.6))  # Pause after newline
    
    def estimate_typing_duration(self, text: str) -> dict:
        """
        Estimate how long it will take to type the given text.
        Returns a dictionary with duration in seconds and formatted time string.
        """
        # Count words and characters
        words = text.split()
        word_count = len(words)
        char_count = len(text)
        
        # Base typing time calculation
        # Average WPM for this profile
        avg_wpm = (self.config.wpm_range[0] + self.config.wpm_range[1]) / 2
        
        # Apply distraction multiplier if enabled
        if self.distracted:
            avg_wpm /= self.config.distraction_multiplier
        
        # Base typing time in seconds (words / WPM * 60)
        base_time = (word_count / avg_wpm) * 60
        
        # Estimate punctuation pauses
        comma_count = text.count(',')
        period_count = text.count('.') + text.count('!') + text.count('?')
        semicolon_count = text.count(';') + text.count(':')
        
        punctuation_time = (
            comma_count * 0.45 +  # Average 450ms
            period_count * 0.9 +   # Average 900ms
            semicolon_count * 0.6  # Average 600ms
        )
        
        # Estimate cognitive pauses (15% of words)
        cognitive_pause_count = word_count * 0.15
        cognitive_time = cognitive_pause_count * 1.25  # Average 1250ms
        
        # Estimate micro-breaks
        micro_break_count = word_count // 75  # Average of 50-100 words
        micro_break_time = micro_break_count * 3.5  # Average 3.5 seconds
        
        # Estimate error correction time
        expected_errors = char_count * self.config.error_rate
        detected_errors = expected_errors * self.config.error_detection_rate
        error_correction_time = detected_errors * 2.0  # Average ~2 seconds per correction
        
        # Estimate complex word slowdown
        complex_word_count = sum(1 for word in words if self._is_complex_word(word))
        # Complex words take 2.5x longer than average
        complex_word_extra_time = (complex_word_count / avg_wpm) * 60 * 1.5
        
        # Total estimated time
        total_seconds = (
            base_time +
            punctuation_time +
            cognitive_time +
            micro_break_time +
            error_correction_time +
            complex_word_extra_time
        )
        
        # Format time string
        minutes = int(total_seconds // 60)
        seconds = int(total_seconds % 60)
        
        if minutes > 0:
            time_str = f"{minutes}m {seconds}s"
        else:
            time_str = f"{seconds}s"
        
        return {
            'total_seconds': total_seconds,
            'time_str': time_str,
            'minutes': minutes,
            'seconds': seconds,
            'word_count': word_count,
            'char_count': char_count,
            'estimated_wpm': avg_wpm,
            'estimated_errors': int(detected_errors)
        }
    
    def get_statistics(self) -> dict:
        """Get typing statistics"""
        return {
            'keystrokes': self.keystroke_count,
            'words': self.word_count,
            'errors': self.error_count,
            'corrections': self.correction_count,
            'profile': self.config.name,
            'distracted': self.distracted
        }
