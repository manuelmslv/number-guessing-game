import random
import time
import json
from pathlib import Path
from typing import Dict, Optional

# Constants
HIGH_SCORES_FILE = "high_scores.json"
DIFFICULTIES = {
    1: {"name": "Easy", "chances": 10},
    2: {"name": "Medium", "chances": 5},
    3: {"name": "Hard", "chances": 3}
}


class NumberGuessingGame:
    def __init__(self):
        self.target_number = 0
        self.chances = 0
        self.attempts = 0
        self.difficulty = ""
        self.start_time = 0
        self.high_scores = self._load_high_scores()
        self.hint_used = False

    def _load_high_scores(self) -> Dict:
        """Load high scores from JSON file"""
        scores_file = Path(HIGH_SCORES_FILE)
        if not scores_file.exists():
            return {"Easy": None, "Medium": None, "Hard": None}
        
        try:
            with open(scores_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {"Easy": None, "Medium": None, "Hard": None}

    def _save_high_scores(self) -> None:
        """Save high scores to JSON file"""
        try:
            with open(HIGH_SCORES_FILE, 'w') as f:
                json.dump(self.high_scores, f, indent=2)
        except IOError as e:
            print(f"Warning: Could not save high scores: {e}")

    def _update_high_score(self) -> bool:
        """Update high score if current attempts is better. Returns True if new record."""
        current_best = self.high_scores.get(self.difficulty)
        
        if current_best is None or self.attempts < current_best:
            self.high_scores[self.difficulty] = self.attempts
            self._save_high_scores()
            return True
        return False

    def display_welcome(self) -> None:
        """Display welcome message and game rules"""
        print("\n" + "="*60)
        print("🎮  Welcome to the Number Guessing Game!  🎮".center(60))
        print("="*60)
        print("\nI'm thinking of a number between 1 and 100.")
        print("\n📋 RULES:")
        print("  • Select a difficulty level to set your chances")
        print("  • Enter your guess after each prompt")
        print("  • I'll tell you if the number is higher or lower")
        print("  • Guess correctly before running out of chances to win!")
        print("\n💡 TIP: You can type 'hint' for a clue (once per game)")
        self._display_high_scores()

    def _display_high_scores(self) -> None:
        """Display current high scores"""
        print("\n🏆 HIGH SCORES (Fewest Attempts):")
        for difficulty, score in self.high_scores.items():
            if score:
                print(f"  {difficulty}: {score} attempts")
            else:
                print(f"  {difficulty}: No record yet")

    def select_difficulty(self) -> bool:
        """Let user select difficulty level. Returns False if invalid choice."""
        print("\n" + "-"*60)
        print("Please select the difficulty level:")
        for key, value in DIFFICULTIES.items():
            print(f"{key}. {value['name']} ({value['chances']} chances)")
        
        try:
            choice = input("\nEnter your choice (1-3): ").strip()
            
            if not choice.isdigit() or int(choice) not in DIFFICULTIES:
                print("❌ Invalid choice! Please select 1, 2, or 3.")
                return False
            
            choice_int = int(choice)
            self.difficulty = DIFFICULTIES[choice_int]["name"]
            self.chances = DIFFICULTIES[choice_int]["chances"]
            
            print(f"\n✅ Great! You have selected the {self.difficulty} difficulty level.")
            print(f"You have {self.chances} chances to guess the number.")
            return True
            
        except (ValueError, KeyboardInterrupt):
            print("\n❌ Invalid input!")
            return False

    def initialize_game(self) -> None:
        """Initialize a new game round"""
        self.target_number = random.randint(1, 100)
        self.attempts = 0
        self.hint_used = False
        self.start_time = time.time()
        print("\n" + "="*60)
        print("Let's start the game!".center(60))
        print("="*60)

    def get_hint(self) -> str:
        """Generate a helpful hint for the player"""
        if self.hint_used:
            return "You've already used your hint for this game!"
        
        self.hint_used = True
        
        # Provide different types of hints
        hint_type = random.randint(1, 3)
        
        if hint_type == 1:
            # Even or odd hint
            parity = "even" if self.target_number % 2 == 0 else "odd"
            return f"💡 HINT: The number is {parity}."
        elif hint_type == 2:
            # Range hint
            if self.target_number <= 50:
                return "💡 HINT: The number is in the lower half (1-50)."
            else:
                return "💡 HINT: The number is in the upper half (51-100)."
        else:
            # Divisibility hint
            divisors = [3, 5, 7]
            for d in divisors:
                if self.target_number % d == 0:
                    return f"💡 HINT: The number is divisible by {d}."
            return "💡 HINT: The number is not divisible by 3, 5, or 7."

    def process_guess(self, guess_input: str) -> Optional[bool]:
        """
        Process user's guess input.
        Returns True if correct, False if incorrect, None if invalid/hint.
        """
        guess_input = guess_input.strip().lower()
        
        # Check for hint request
        if guess_input == 'hint':
            print("\n" + self.get_hint())
            return None
        
        # Validate numeric input
        try:
            guess = int(guess_input)
        except ValueError:
            print("❌ Please enter a valid number or 'hint' for a clue!")
            return None
        
        # Validate range
        if guess < 1 or guess > 100:
            print("❌ Please enter a number between 1 and 100!")
            return None
        
        self.attempts += 1
        remaining = self.chances - self.attempts
        
        # Check if guess is correct
        if guess == self.target_number:
            return True
        
        # Provide feedback
        if guess < self.target_number:
            direction = "greater than"
            emoji = "⬆️"
        else:
            direction = "less than"
            emoji = "⬇️"
        
        print(f"\n{emoji} Incorrect! The number is {direction} {guess}.")
        
        if remaining > 0:
            print(f"💪 You have {remaining} {'chance' if remaining == 1 else 'chances'} left.")
        
        return False

    def play_round(self) -> bool:
        """
        Play one round of the game.
        Returns True if player won, False if lost.
        """
        self.initialize_game()
        
        while self.attempts < self.chances:
            try:
                guess_input = input(f"\nEnter your guess (or 'hint' for a clue): ")
                result = self.process_guess(guess_input)
                
                if result is True:
                    # Player won!
                    elapsed_time = time.time() - self.start_time
                    print("\n" + "="*60)
                    print("🎉 CONGRATULATIONS! 🎉".center(60))
                    print("="*60)
                    print(f"\n✨ You guessed the correct number in {self.attempts} attempts!")
                    print(f"⏱️  Time taken: {elapsed_time:.2f} seconds")
                    
                    # Check for new high score
                    if self._update_high_score():
                        print(f"\n🏆 NEW HIGH SCORE for {self.difficulty} difficulty! 🏆")
                    
                    return True
                    
            except KeyboardInterrupt:
                print("\n\n👋 Game interrupted. Thanks for playing!")
                return False
        
        # Player ran out of chances
        print("\n" + "="*60)
        print("😞 GAME OVER 😞".center(60))
        print("="*60)
        print(f"\n💔 You've run out of chances!")
        print(f"🎯 The correct number was: {self.target_number}")
        return False

    def play_again(self) -> bool:
        """Ask if player wants to play again"""
        while True:
            try:
                choice = input("\n🔄 Would you like to play again? (yes/no): ").strip().lower()
                
                if choice in ['yes', 'y']:
                    return True
                elif choice in ['no', 'n']:
                    return False
                else:
                    print("❌ Please enter 'yes' or 'no'.")
            except KeyboardInterrupt:
                print()
                return False

    def run(self) -> None:
        """Main game loop"""
        self.display_welcome()
        
        while True:
            # Select difficulty
            if not self.select_difficulty():
                if not self.play_again():
                    break
                continue
            
            # Play a round
            self.play_round()
            
            # Ask to play again
            if not self.play_again():
                break
            
            print("\n" + "="*60)
            print("Starting a new game...".center(60))
            print("="*60)
        
        print("\n" + "="*60)
        print("Thanks for playing! Goodbye! 👋".center(60))
        print("="*60)
        self._display_high_scores()
        print()


def main():
    """Entry point for the game"""
    try:
        game = NumberGuessingGame()
        game.run()
    except KeyboardInterrupt:
        print("\n\n👋 Game interrupted. Thanks for playing!")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")


if __name__ == '__main__':
    main()