# AI-Based Context-Aware Word Recommendation System

## 1. Project Overview
The AI-Based Context-Aware Word Recommendation System is an interactive autocomplete engine that suggests words based on a given prefix. It is designed around the core concepts of the **Trie data structure** combined with a **Depth First Search (DFS)** algorithm. Additionally, it implements a frequency-based learning system to become "context-aware" by providing the most frequently used words first, and it contains an auto-correct feature for typos. 

The project ships with two distinct user interfaces:
1. A Command Line Interface (CLI) via `main.py`
2. A Graphical User Interface (GUI) via `app.py` built using Streamlit.

---

## 2. System Architecture & Components

The application architecture utilizes standard Object-Oriented principles.

### 2.1 Trie Node & Trie Data Structure
- **`TrieNode` Class**: Represents a single character in the Trie structure. Each node contains a dictionary of children (mapping a character to its subsequent `TrieNode`) and a boolean `is_end` flag indicating whether the node successfully completes a word in the dictionary.
- **`Trie` Class**: Manages the root `TrieNode` and fundamental operations like insertion and querying. 
  - `insert(word)`: Adds a word into the Trie letter by letter.
  - `search_prefix(prefix)`: Traverses the Trie down matching characters from the root and returns the subsequent node where the prefix ends.
  - `dfs(node, prefix, results)`: Recursively traverses down the Trie from a given node using a Depth-First Search strategy, assembling all possible paths to find the full words that exist beneath it.

### 2.2 Autocomplete Engine (`AutocompleteSystem`)
The main orchestrator of the program logic. Its responsibilities include:
- Loading the vocabulary from `words.txt` and building the foundational `Trie`.
- Managing a frequency dictionary that maps individual words to their historical selection counts.
- Reading and writing word frequencies locally to `data.json` for data persistence across sessions.
- Retrieving the top suggestions using `get_suggestions(prefix)`. This fetches words from the `Trie` utilizing the entered prefix and sorts the retrieved matches by their frequency weight in descending order. It limits output to the top 3 contextual hits.
- Managing spell correction `spell_correct(word)` via the native `get_close_matches` module from Python's `difflib`.

### 2.3 User Interfaces
- **CLI (`main.py`)**: A continuous terminal application utilizing an infinite loop. It enables users to continuously type prefixes, displays ranked results linearly, allows selecting values which in turn automatically updates the data structures, handles spell-checks intuitively via "(yes/no)" prompts, and cleanly exits when the command `"exit"` is registered.
- **GUI (`app.py`)**: A visually modern web dashboard implemented using Streamlit (`streamlit`). It manages application state across renders using `st.session_state`. Features include a text input field, dynamic spell check warning menus where users can opt to search for the closest corrected phrase, interactive selection buttons natively tied to the engine's learning, and a sidebar presenting overarching data statistics.

---

## 3. Data Storage & Persistence
- **`words.txt`**: A plaintext dictionary where each standard word resides on a new line. Provides the universe of words valid for suggestion.
- **`data.json`**: Acts as the memory database powering the "Context-Aware" machine learning emulation aspect. The file stores a JSON object structured as `{ "word" : count }`. Every time a user sequentially selects a suggestion (either in the CLI or GUI), the usage count dictionary increments by 1, and the system instantly serializes this dictionary back to disk. Future queries automatically weight this higher in the Top 3.

---

## 4. Algorithms and Complexities
- **Prefix Matching (Trie Search)**: 
  - **Time Complexity**: `O(m)` where `m` is the exact length of the prefix string entered by the user. Searching is extremely fast and scalable since it depends entirely on the word length rather than dictionary size.
- **Word Extraction (DFS)**: 
  - Iterates exclusively over valid child branches extending downwards from the completed prefix node. Finding matches is bound to the sub-tree length.
- **Spell Correction**:
  - Leverages Python's `difflib.get_close_matches` algorithm, acting basically as a sequence similarities matcher with a default cutoff at 60% (`0.6`) accuracy to provide the strictest match against the corpus list directly, ensuring robust typo-tolerance.

---

## 5. Deployment / Execution

### Running the Command Line Interface
Run the core CLI application directly from your terminal using standard Python 3:
```bash
python main.py
```

### Running the Web Interface (Streamlit)
To launch the modern dashboard, ensure you have Streamlit installed, then execute:
```bash
pip install streamlit
streamlit run app.py
```
