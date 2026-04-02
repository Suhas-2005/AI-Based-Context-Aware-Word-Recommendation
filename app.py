import streamlit as st
import json
import os
from difflib import get_close_matches

# Page configuration
st.set_page_config(
    page_title="AI Word Autocomplete",
    page_icon="🔤",
    layout="centered"
)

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

# ------------------ AUTOCOMPLETE SYSTEM ------------------
class AutocompleteSystem:
    def __init__(self):
        self.trie = Trie()
        self.words = []
        self.freq = {}
        self.data_file = "data.json"
        self.words_file = "words.txt"
        
        self.load_words()
        self.load_frequency()
        self.build_trie()

    def load_words(self):
        if os.path.exists(self.words_file):
            with open(self.words_file, "r", encoding="utf-8") as f:
                self.words = [line.strip().lower() for line in f if line.strip()]
        else:
            self.words = [
                "apple", "application", "apply", "banana", "band", "bank",
                "cat", "catalog", "category", "dog", "door", "double",
                "elephant", "elegant", "element", "fish", "filter", "file",
                "game", "garden", "gate", "happy", "happen", "internet",
                "interest", "java", "javascript", "keyboard", "key", "king",
                "language", "large", "last", "machine", "magic", "main",
                "network", "new", "news", "orange", "order", "python",
                "program", "project", "question", "quick", "quiet", "rain",
                "raise", "range", "system", "table", "take", "talk",
                "understand", "union", "unique", "value", "variable", "water",
                "wave", "way", "yellow", "year", "yield", "young", "zero", "zone"
            ]

    def load_frequency(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    self.freq = json.load(f)
            except:
                self.freq = {word: 1 for word in self.words}
                self.save_frequency()
        else:
            self.freq = {word: 1 for word in self.words}
            self.save_frequency()

    def save_frequency(self):
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(self.freq, f, indent=2)

    def build_trie(self):
        for word in self.words:
            self.trie.insert(word)

    def get_suggestions(self, prefix):
        if not prefix:
            return []
        suggestions = self.trie.autocomplete(prefix)
        suggestions.sort(key=lambda w: self.freq.get(w, 0), reverse=True)
        return suggestions[:3]

    def spell_correct(self, word):
        matches = get_close_matches(word, self.words, n=1, cutoff=0.6)
        return matches[0] if matches else None

    def update_frequency(self, word):
        self.freq[word] = self.freq.get(word, 1) + 1
        self.save_frequency()

# ------------------ SESSION STATE ------------------
if "autocomplete_system" not in st.session_state:
    st.session_state.autocomplete_system = AutocompleteSystem()
    st.session_state.suggestions = []
    st.session_state.show_correction = False
    st.session_state.corrected_word = None
    st.session_state.message = ""

# Get the system
system = st.session_state.autocomplete_system

# ------------------ UI ------------------
st.title("🔤 AI Word Autocomplete System")
st.markdown("---")

# Input box
prefix = st.text_input(
    "Enter prefix to search:",
    placeholder="Type a word prefix (e.g., 'py', 'app', 'cat')..."
)

# Search button
if st.button("🔍 Search", use_container_width=True):
    if prefix:
        suggestions = system.get_suggestions(prefix)
        st.session_state.suggestions = suggestions
        
        if suggestions:
            st.session_state.show_correction = False
            st.success(f"✅ Found {len(suggestions)} suggestion(s)")
        else:
            corrected = system.spell_correct(prefix)
            if corrected:
                st.session_state.show_correction = True
                st.session_state.corrected_word = corrected
                st.warning(f"❓ No matches for '{prefix}'")
            else:
                st.error(f"❌ No words found for '{prefix}'")
                st.session_state.suggestions = []

# Display spell correction
if st.session_state.show_correction and st.session_state.corrected_word:
    st.markdown(f"### Did you mean **'{st.session_state.corrected_word}'** ?")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Yes, use this"):
            corrected_suggestions = system.get_suggestions(st.session_state.corrected_word)
            st.session_state.suggestions = corrected_suggestions
            st.session_state.show_correction = False
            st.rerun()
    with col2:
        if st.button("❌ No, try again"):
            st.session_state.show_correction = False
            st.session_state.suggestions = []
            st.rerun()

# Display suggestions
if st.session_state.suggestions:
    st.markdown("### 💡 Suggestions:")
    
    for i, word in enumerate(st.session_state.suggestions, 1):
        freq = system.freq.get(word, 0)
        
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.markdown(f"**{i}. {word}**")
            
            with col2:
                st.caption(f"📊 Used: {freq} times")
            
            with col3:
                if st.button("Select", key=f"select_{word}"):
                    system.update_frequency(word)
                    st.session_state.message = f"✓ Selected '{word}'"
                    st.rerun()
            
            st.markdown("---")

# Show confirmation message
if st.session_state.message:
    st.success(st.session_state.message)
    st.session_state.message = ""

# Sidebar - Statistics
with st.sidebar:
    st.header("📊 Statistics")
    st.metric("Total Words", len(system.words))
    st.metric("Words with Frequency", len(system.freq))
    
    st.markdown("---")
    st.caption("Built with Streamlit & Trie")

# Footer
st.markdown("---")
st.markdown("<div style='text-align: center; color: gray;'><small>AI Word Autocomplete System</small></div>", unsafe_allow_html=True)