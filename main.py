import json
import os
import sys
from difflib import get_close_matches

print("🔧 Starting program...")

# Get the directory where this script is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORDS_FILE = os.path.join(BASE_DIR, "words.txt")
DATA_FILE = os.path.join(BASE_DIR, "data.json")

print(f"📁 Base Directory: {BASE_DIR}")
print(f"📄 Words File: {WORDS_FILE}")
print(f"📄 Data File: {DATA_FILE}")

# Check if words.txt exists
if not os.path.exists(WORDS_FILE):
    print(f"❌ ERROR: words.txt NOT FOUND at: {WORDS_FILE}")
    print(f"   Current directory: {os.getcwd()}")
    print(f"   Files in directory: {os.listdir(BASE_DIR)}")
    sys.exit(1)

print("✓ words.txt found")

# Check if words.txt is readable
try:
    with open(WORDS_FILE, "r", encoding="utf-8") as f:
        test_read = f.readline()
    print("✓ words.txt is readable")
except Exception as e:
    print(f"❌ ERROR reading words.txt: {e}")
    sys.exit(1)

# ------------------ TRIE NODE ------------------
class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False

# ------------------ TRIE ------------------
class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word):
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end = True

    def search_prefix(self, prefix):
        node = self.root
        for char in prefix:
            if char not in node.children:
                return None
            node = node.children[char]
        return node

    def dfs(self, node, prefix, results):
        if node.is_end:
            results.append(prefix)
        for char in node.children:
            self.dfs(node.children[char], prefix + char, results)

    def autocomplete(self, prefix):
        node = self.search_prefix(prefix)
        results = []
        if node:
            self.dfs(node, prefix, results)
        return results

# ------------------ MAIN SYSTEM ------------------
class AutocompleteSystem:
    def __init__(self):
        print("\n🔨 Initializing AutocompleteSystem...")
        self.trie = Trie()
        self.words = []
        self.freq = {}

        try:
            self.load_words()
            self.load_frequency()
            self.build_trie()
            print("✓ Initialization complete\n")
        except Exception as e:
            print(f"❌ ERROR during initialization: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)

    def load_words(self):
        """Load words from words.txt"""
        print("📖 Loading words...")
        try:
            with open(WORDS_FILE, "r", encoding="utf-8") as f:
                self.words = [line.strip().lower() for line in f if line.strip()]
            print(f"✓ Loaded {len(self.words)} words from words.txt")
        except Exception as e:
            print(f"❌ ERROR loading words: {e}")
            raise

    def load_frequency(self):
        """Load frequency from data.json or create it"""
        print("📊 Loading frequency data...")
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.freq = json.load(f)
                print(f"✓ Loaded frequency data from data.json ({len(self.freq)} words)")
            except Exception as e:
                print(f"⚠️  Error loading data.json: {e}")
                print("   Creating new frequency data...")
                self.freq = {word: 1 for word in self.words}
                self.save_frequency()
        else:
            print("💡 data.json not found. Creating automatically...")
            self.freq = {word: 1 for word in self.words}
            self.save_frequency()
            print(f"✓ Created data.json with {len(self.freq)} words")

    def save_frequency(self):
        """Save frequency to data.json"""
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.freq, f, indent=2)
            return True
        except Exception as e:
            print(f"❌ Error saving frequency: {e}")
            return False

    def build_trie(self):
        """Build Trie from words list"""
        print("🌳 Building Trie...")
        for word in self.words:
            self.trie.insert(word)
        print(f"✓ Trie built with {len(self.words)} words")

    def get_suggestions(self, prefix):
        """Get top 3 suggestions sorted by frequency"""
        suggestions = self.trie.autocomplete(prefix)
        suggestions.sort(key=lambda w: self.freq.get(w, 0), reverse=True)
        return suggestions[:3]

    def spell_correct(self, word):
        """Find closest matching word"""
        matches = get_close_matches(word, self.words, n=1, cutoff=0.6)
        return matches[0] if matches else None

    def run(self):
        """Main interactive loop"""
        print("="*50)
        print("   AI Word Autocomplete System")
        print("="*50)
        print("   Type 'exit' to quit")
        print("="*50)

        while True:
            try:
                prefix = input("\nEnter prefix: ").lower().strip()

                if prefix == "exit":
                    print("\n💾 Saving data...")
                    self.save_frequency()
                    print("👋 Goodbye!")
                    break

                if not prefix:
                    print("⚠️  Please enter a prefix")
                    continue

                suggestions = self.get_suggestions(prefix)

                if suggestions:
                    print("\n💡 Suggestions:")
                    for i, word in enumerate(suggestions, 1):
                        print(f"  {i}. {word}")

                    choice = input("Select (1-3) or 0 to skip: ").strip()

                    if choice.isdigit():
                        choice = int(choice)

                        if 1 <= choice <= len(suggestions):
                            selected = suggestions[choice - 1]
                            print(f"✓ Selected: {selected}")

                            # Update frequency
                            self.freq[selected] = self.freq.get(selected, 1) + 1

                            # Save immediately to JSON
                            self.save_frequency()

                        elif choice == 0:
                            pass
                        else:
                            print("❌ Invalid choice")
                    else:
                        print("❌ Please enter a number")

                else:
                    print(f"\n❌ No words found for '{prefix}'")

                    # Spell correction
                    suggestion = self.spell_correct(prefix)

                    if suggestion:
                        ans = input(f"Did you mean '{suggestion}'? (yes/no): ").lower()
                        if ans in ["yes", "y"]:
                            corrected = self.get_suggestions(suggestion)
                            if corrected:
                                print("\n💡 Suggestions:")
                                for i, word in enumerate(corrected, 1):
                                    print(f"  {i}. {word}")

                                choice = input("Select (1-3) or 0 to skip: ").strip()
                                if choice.isdigit():
                                    choice = int(choice)
                                    if 1 <= choice <= len(corrected):
                                        selected = corrected[choice - 1]
                                        print(f"✓ Selected: {selected}")
                                        self.freq[selected] = self.freq.get(selected, 1) + 1
                                        self.save_frequency()
                        elif ans in ["no", "n"]:
                            print("Try a different prefix")
                    else:
                        print("No similar words found")

            except KeyboardInterrupt:
                print("\n\n💾 Saving data...")
                self.save_frequency()
                print("👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                import traceback
                traceback.print_exc()

# ------------------ MAIN ------------------
if __name__ == "__main__":
    try:
        print("🚀 Launching program...\n")
        system = AutocompleteSystem()
        system.run()
    except Exception as e:
        print(f"\n❌ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)