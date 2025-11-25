#!/usr/bin/env python3
"""
Auto Typer CLI - Beautiful command-line interface for human typing simulator
"""

import os
import sys
import time
from pathlib import Path
from typing import Optional

# Color codes for beautiful CLI
class Colors:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    
    # Foreground colors
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    
    # Bright colors
    BRIGHT_BLACK = '\033[90m'
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'
    BRIGHT_MAGENTA = '\033[95m'
    BRIGHT_CYAN = '\033[96m'
    BRIGHT_WHITE = '\033[97m'
    
    # Background colors
    BG_BLACK = '\033[40m'
    BG_BLUE = '\033[44m'
    BG_CYAN = '\033[46m'


def clear_screen():
    """Clear the terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header():
    """Print beautiful header"""
    clear_screen()
    print(f"{Colors.BOLD}{Colors.BRIGHT_CYAN}")
    print("╔════════════════════════════════════════════════════════════════╗")
    print("║                                                                ║")
    print("║              🖮  HUMAN TYPING SIMULATOR  🖮                      ║")
    print("║                                                                ║")
    print("║          Authentic Human Typing Behavior Simulation            ║")
    print("║                                                                ║")
    print("╚════════════════════════════════════════════════════════════════╝")
    print(f"{Colors.RESET}\n")


def print_info(message: str):
    """Print info message"""
    print(f"{Colors.BRIGHT_BLUE}ℹ  {message}{Colors.RESET}")


def print_success(message: str):
    """Print success message"""
    print(f"{Colors.BRIGHT_GREEN}✓  {message}{Colors.RESET}")


def print_warning(message: str):
    """Print warning message"""
    print(f"{Colors.BRIGHT_YELLOW}⚠  {message}{Colors.RESET}")


def print_error(message: str):
    """Print error message"""
    print(f"{Colors.BRIGHT_RED}✗  {message}{Colors.RESET}")


def print_menu_option(number: int, text: str, description: str = ""):
    """Print a menu option"""
    if description:
        print(f"  {Colors.BRIGHT_CYAN}{number}.{Colors.RESET} {Colors.BOLD}{text}{Colors.RESET}")
        print(f"     {Colors.DIM}{description}{Colors.RESET}")
    else:
        print(f"  {Colors.BRIGHT_CYAN}{number}.{Colors.RESET} {Colors.BOLD}{text}{Colors.RESET}")


def print_divider():
    """Print a visual divider"""
    print(f"{Colors.DIM}{'─' * 64}{Colors.RESET}")


def get_input(prompt: str, default: Optional[str] = None) -> str:
    """Get user input with styled prompt"""
    if default:
        full_prompt = f"{Colors.BRIGHT_MAGENTA}➤  {prompt} [{default}]: {Colors.RESET}"
    else:
        full_prompt = f"{Colors.BRIGHT_MAGENTA}➤  {prompt}: {Colors.RESET}"
    
    response = input(full_prompt).strip()
    return response if response else (default or "")


def display_time_estimates(text_content: str, distracted: bool = False):
    """Display time estimates for all typing profiles"""
    from auto_typer import HumanTypingSimulator, TypingProfile
    
    print()
    print_divider()
    print(f"\n{Colors.BOLD}{Colors.BRIGHT_CYAN}⏱  Estimated Typing Duration:{Colors.RESET}\n")
    
    profiles = [
        (TypingProfile.SLOW, "Slow Typist"),
        (TypingProfile.AVERAGE, "Average Typist"),
        (TypingProfile.FAST, "Fast Typist")
    ]
    
    for profile, name in profiles:
        simulator = HumanTypingSimulator(profile=profile, distracted=distracted)
        estimate = simulator.estimate_typing_duration(text_content)
        
        wpm_range = simulator.config.wpm_range
        print(f"  {Colors.BOLD}{name}:{Colors.RESET}")
        print(f"    {Colors.BRIGHT_GREEN}⏱  {estimate['time_str']}{Colors.RESET} ", end="")
        print(f"{Colors.DIM}(~{estimate['estimated_wpm']:.0f} WPM, ~{estimate['estimated_errors']} errors){Colors.RESET}")
        print()


def select_typing_profile(text_content: str = None, distracted: bool = False):
    """Let user select typing profile"""
    from auto_typer import TypingProfile, HumanTypingSimulator
    
    print_header()
    print(f"{Colors.BOLD}Select Typing Profile:{Colors.RESET}\n")
    
    print_menu_option(1, "Slow Typist", "25-35 WPM, higher error rate, less rollover")
    print()
    print_menu_option(2, "Average Typist", "40-52 WPM, 1.17% error rate (RECOMMENDED)")
    print()
    print_menu_option(3, "Fast Typist", "60-80 WPM, lower error rate, more rollover")
    
    # Display time estimates if text content is provided
    if text_content:
        display_time_estimates(text_content, distracted)
    
    print()
    while True:
        choice = get_input("Choose profile (1-3)", "2")
        if choice == "1":
            profile = TypingProfile.SLOW
        elif choice == "2" or not choice:
            profile = TypingProfile.AVERAGE
        elif choice == "3":
            profile = TypingProfile.FAST
        else:
            print_error("Invalid choice. Please enter 1, 2, or 3.")
            continue
        
        # Show specific estimate for selected profile
        if text_content:
            simulator = HumanTypingSimulator(profile=profile, distracted=distracted)
            estimate = simulator.estimate_typing_duration(text_content)
            print()
            print_success(f"Selected: {simulator.config.name}")
            print_info(f"Estimated duration: {Colors.BRIGHT_GREEN}{estimate['time_str']}{Colors.RESET}")
        
        return profile


def select_distraction_mode():
    """Let user select distraction mode"""
    print()
    print_divider()
    print(f"\n{Colors.BOLD}Distraction Mode:{Colors.RESET}")
    print_info("Simulates cognitively loaded/distracted typing (50-200% slower)")
    print()
    
    choice = get_input("Enable distraction mode? (y/N)", "N")
    return choice.lower() in ['y', 'yes']


def select_text_file():
    """Let user select a text file"""
    print_header()
    print(f"{Colors.BOLD}Select Text File:{Colors.RESET}\n")
    
    # Get current directory
    current_dir = Path.cwd()
    print_info(f"Current directory: {current_dir}\n")
    
    # List .txt files in current directory
    txt_files = list(current_dir.glob("*.txt"))
    
    if txt_files:
        print(f"{Colors.BOLD}Available .txt files:{Colors.RESET}\n")
        for idx, file in enumerate(txt_files, 1):
            file_size = file.stat().st_size
            size_kb = file_size / 1024
            print_menu_option(idx, file.name, f"{size_kb:.1f} KB")
        print()
        print_menu_option(0, "Enter custom path", "")
        print()
        
        while True:
            choice = get_input(f"Choose file (0-{len(txt_files)})", "1")
            try:
                choice_num = int(choice)
                if choice_num == 0:
                    break
                elif 1 <= choice_num <= len(txt_files):
                    return txt_files[choice_num - 1]
                else:
                    print_error(f"Please enter a number between 0 and {len(txt_files)}")
            except ValueError:
                print_error("Please enter a valid number")
    
    # Manual path entry
    while True:
        file_path = get_input("Enter path to .txt file")
        path = Path(file_path)
        
        if path.exists() and path.is_file():
            return path
        else:
            print_error("File not found. Please enter a valid file path.")
            retry = get_input("Try again? (Y/n)", "Y")
            if retry.lower() in ['n', 'no']:
                return None


def countdown_timer(seconds: int = 10):
    """Display countdown timer"""
    print_header()
    print(f"{Colors.BOLD}{Colors.BRIGHT_YELLOW}")
    print("╔════════════════════════════════════════════════════════════════╗")
    print("║                                                                ║")
    print("║                    ⏰  GET READY!  ⏰                          ║")
    print("║                                                                ║")
    print("║    Click on the window/field where you want to type!           ║")
    print("║                                                                ║")
    print("╚════════════════════════════════════════════════════════════════╝")
    print(f"{Colors.RESET}\n")
    
    for i in range(seconds, 0, -1):
        if i > 3:
            color = Colors.BRIGHT_GREEN
        elif i > 1:
            color = Colors.BRIGHT_YELLOW
        else:
            color = Colors.BRIGHT_RED
        
        print(f"\r{color}{Colors.BOLD}Starting in {i} seconds...{Colors.RESET}", end='', flush=True)
        time.sleep(1)
    
    print(f"\r{Colors.BRIGHT_GREEN}{Colors.BOLD}Starting NOW!{Colors.RESET}                    ")
    print()


def display_statistics(stats: dict):
    """Display typing statistics"""
    print()
    print_divider()
    print(f"\n{Colors.BOLD}{Colors.BRIGHT_CYAN}Typing Statistics:{Colors.RESET}\n")
    
    print(f"  {Colors.BOLD}Profile:{Colors.RESET}      {stats['profile']}")
    if stats['distracted']:
        print(f"  {Colors.BOLD}Mode:{Colors.RESET}         Distracted")
    print(f"  {Colors.BOLD}Keystrokes:{Colors.RESET}   {stats['keystrokes']}")
    print(f"  {Colors.BOLD}Words:{Colors.RESET}        {stats['words']}")
    print(f"  {Colors.BOLD}Errors:{Colors.RESET}       {stats['errors']}")
    print(f"  {Colors.BOLD}Corrections:{Colors.RESET}  {stats['corrections']}")
    
    if stats['keystrokes'] > 0:
        error_rate = (stats['errors'] / stats['keystrokes']) * 100
        print(f"  {Colors.BOLD}Error Rate:{Colors.RESET}   {error_rate:.2f}%")
    
    print()


def main():
    """Main CLI application"""
    try:
        from auto_typer import HumanTypingSimulator
        import pyautogui
        
        # Fail-safe: move mouse to corner to abort
        pyautogui.FAILSAFE = True
        
        # Welcome screen
        print_header()
        print_info("Welcome to the Human Typing Simulator!")
        print_info("This tool simulates authentic human typing behavior.\n")
        
        print_warning("IMPORTANT: To stop typing at any time, move your")
        print_warning("           mouse to the top-left corner of the screen.\n")
        
        input(f"{Colors.BRIGHT_MAGENTA}Press ENTER to continue...{Colors.RESET}")
        
        # Step 1: Select text file
        text_file = select_text_file()
        if not text_file:
            print_error("No file selected. Exiting.")
            return
        
        # Read file content
        try:
            with open(text_file, 'r', encoding='utf-8') as f:
                text_content = f.read()
            
            word_count = len(text_content.split())
            char_count = len(text_content)
            
            print_success(f"Loaded: {text_file.name}")
            print_info(f"Content: {word_count} words, {char_count} characters\n")
            
        except Exception as e:
            print_error(f"Error reading file: {e}")
            return
        
        # Step 2: Select distraction mode (before profile to show accurate estimates)
        distracted = select_distraction_mode()
        if distracted:
            print_success("Distraction mode enabled")
        
        # Step 3: Select typing profile (will show time estimates)
        profile = select_typing_profile(text_content, distracted)
        
        # Step 4: Confirmation
        print()
        print_divider()
        input(f"\n{Colors.BRIGHT_MAGENTA}Press ENTER to start countdown...{Colors.RESET}")
        
        # Step 5: Countdown
        countdown_timer(10)
        
        # Step 6: Start typing
        print_info("Typing in progress...")
        print_info("(Move mouse to top-left corner to abort)\n")
        
        simulator = HumanTypingSimulator(profile=profile, distracted=distracted)
        
        # Split into paragraphs and type
        paragraphs = text_content.split('\n\n')
        for para_idx, paragraph in enumerate(paragraphs):
            if paragraph.strip():
                simulator.type_paragraph(paragraph)
                
                # Add paragraph break (except for last paragraph)
                if para_idx < len(paragraphs) - 1 and paragraph.strip():
                    pyautogui.press('enter')
                    time.sleep(0.3)
                    pyautogui.press('enter')
                    time.sleep(0.3)
        
        # Display statistics
        stats = simulator.get_statistics()
        print_success("Typing complete!")
        display_statistics(stats)
        
    except KeyboardInterrupt:
        print()
        print_warning("Interrupted by user.")
        sys.exit(0)
    
    except Exception as e:
        print()
        print_error(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
