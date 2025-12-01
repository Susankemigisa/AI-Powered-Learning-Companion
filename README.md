# 🎓 AI-Powered Learning Companion

An intelligent learning system that uses OpenAI's GPT to generate questions, evaluate answers, and adapt to your learning needs. Built with Python and featuring adaptive learning algorithms.

![Tests](https://img.shields.io/badge/tests-155%20passing-brightgreen)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## ✨ Features

### 🤖 AI-Powered Question Generation
- Generate questions on **any topic** using GPT-4
- Mix of multiple-choice (MCQ) and freeform questions
- Review, edit, or reject questions before saving
- Topics: Python, History, Science, Math, or anything you want!

### 🎯 Adaptive Practice Mode
- **Intelligent weighted selection** - Questions you miss appear more often
- Real-time AI evaluation of freeform answers
- Immediate feedback and explanations
- Session statistics tracking
- Exit anytime you want

### 📝 Formal Test Mode
- Random question selection for fair assessment
- Letter grades (A-F)
- Results saved with timestamps
- Performance tracking over time

### 📊 Comprehensive Statistics
- View all questions with performance metrics
- Filter by topic, type, or status
- Performance leaderboard (easiest/hardest questions)
- Visual success rate bars
- Detailed analytics

### 🔧 Question Management
- Enable/disable questions
- Search questions by ID
- Delete questions with confirmation
- Full question preview before actions

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd learning-companion
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   
   # Windows
   .venv\Scripts\activate
   
   # Mac/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up your API key:**
   
   Create a `.env` file in the project root:
   ```
   OPENAI_API_KEY=sk-your-api-key-here
   ```

5. **Run the application:**
   ```bash
   python main.py
   ```
## 🔐 Environment Setup

### Step 1: Create `.env` File

In the project root directory, create a file named `.env`:
```bash
# Windows Command Prompt
type nul > .env

# Windows PowerShell  
New-Item .env

# Mac/Linux
touch .env
```

### Step 2: Add Your OpenAI API Key

Open `.env` in any text editor and add:
```env
# OpenAI Configuration (REQUIRED)
OPENAI_API_KEY=sk-your-actual-api-key-here

# Optional: Specify model (default: gpt-4o-mini)
# OPENAI_MODEL=gpt-4o-mini
```

### Step 3: Get an OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Sign in or create an account
3. Click **"Create new secret key"**
4. Give it a name (e.g., "Learning Companion")
5. Copy the key (starts with `sk-proj-` or `sk-`)
6. Paste into your `.env` file

⚠️ **SECURITY WARNING:**
- Never share your API key
- Never commit `.env` to git (already in `.gitignore`)
- Treat it like a password

### Step 4: Verify Setup

Test that your API key is loaded correctly:
```bash
# Using Poetry
poetry run python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('✅ API key loaded!' if os.getenv('OPENAI_API_KEY') else '❌ API key missing!')"

# Using pip
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('✅ API key loaded!' if os.getenv('OPENAI_API_KEY') else '❌ API key missing!')"
```

### Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | ✅ **Yes** | None | Your OpenAI API key for AI features |
| `OPENAI_MODEL` | ❌ No | `gpt-4o-mini` | Model to use (gpt-4o-mini is recommended for cost) |

### Cost Estimation

Using `gpt-4o-mini`:
- Generating 5 questions: ~$0.001-0.002
- Practice session (10 questions): ~$0.01-0.02
- Test (20 questions): ~$0.02-0.04

**Tip:** Monitor your usage at https://platform.openai.com/usage

---

## 📖 Usage Guide

### 1. Generate Questions

```
👉 Choose option: 1

📚 Enter a topic: Python Lists
🔢 Number of questions: 5
📊 Distribution: Balanced (60% MCQ, 40% Freeform)

🤖 AI generates questions...
✅ Review and accept/reject each question
💾 Saves to your database
```

### 2. Practice Mode

```
👉 Choose option: 2

🎯 Adaptive learning begins
❓ Questions appear based on your performance
✅ Immediate feedback
📊 Session statistics after each question

Questions you miss → Appear more often
Questions you master → Appear less often
```

### 3. Take a Test

```
👉 Choose option: 3

📝 Choose number of questions
🎲 Random selection (fair assessment)
🎓 Get a letter grade at the end
💾 Results saved to data/results.txt
```

### 4. View Statistics

```
👉 Choose option: 4

📊 Summary statistics
📋 All questions with performance data
🏆 Leaderboard (easiest/hardest)
🔍 Filter by topic, type, or status
```

---

## 🏗️ Project Structure

```
learning-companion/
├── learningcompanion/
│   ├── models/
│   │   ├── question.py          # Question classes (MCQ, Freeform)
│   │   └── quiz_manager.py      # Database management
│   ├── services/
│   │   └── llm_client.py        # OpenAI API integration
│   └── modes/
│       ├── generate_mode.py     # Question generation
│       ├── practice_mode.py     # Adaptive practice
│       ├── test_mode.py         # Formal testing
│       ├── statistics_viewer.py # Analytics dashboard
│       └── manage_mode.py       # Question management
├── tests/                        # 155 unit tests
├── data/
│   ├── questions.json           # Question database
│   └── results.txt              # Test results
├── main.py                       # Main application
├── requirements.txt
├── .env                          # API key (create this!)
└── README.md
```

---

## 🧪 Testing

Run the full test suite:

```bash
# All tests
pytest tests/ -v

# With coverage report
pytest tests/ --cov=learningcompanion --cov-report=html

# Specific test file
pytest tests/test_practice_mode.py -v
```

**Test Coverage:** 155 tests covering all major functionality

---

## 🎯 Key Algorithms

### Weighted Question Selection (Practice Mode)

```python
def calculate_weight(question):
    if never_answered:
        return 10.0  # High priority for new questions
    
    incorrect_rate = times_incorrect / total_attempts
    weight = incorrect_rate * 10  # Range: 0-10
    
    return max(1.0, weight)  # Minimum weight of 1.0
```

**Result:** Questions you struggle with appear ~10x more than mastered ones!

### AI Evaluation (Freeform Questions)

```python
# Send to GPT-4 with structured prompt
prompt = f"""
Question: {question_text}
Correct Answer: {reference_answer}
Student Answer: {user_answer}

Evaluate if correct.
Respond: VERDICT: [CORRECT/INCORRECT]
         FEEDBACK: [explanation]
"""
```

**Result:** Intelligent evaluation that accepts correct answers even when worded differently!

---

## 📊 Example Output

### Practice Session
```
============================================================
📊 PRACTICE SESSION SUMMARY
============================================================

📝 Questions Answered: 10
✅ Correct: 7
❌ Incorrect: 3
🎯 Success Rate: 70.0%

   [█████████████████████░░░░░░░░░] 70.0%

🌟 Great work! Keep practicing!
```

### Test Results
```
============================================================
🏁 TEST COMPLETE!
============================================================

📊 FINAL SCORE

   8 / 10 correct (80.0%)

   [████████████████████████░░░░░░] 80.0%

🎓 Grade: B

🌟 Great job! Very good understanding!
```

---

## 🔧 Configuration

### Environment Variables

```bash
# .env file
OPENAI_API_KEY=sk-your-key-here  # Required
```

### Model Selection

Edit `learningcompanion/services/llm_client.py`:

```python
# Default: gpt-4o-mini (fast and cheap)
client = LLMClient(model="gpt-4o-mini")

# For better quality (more expensive):
client = LLMClient(model="gpt-4o")
```

---

## 🛠️ Development

### Adding New Question Types

1. Create a new class in `learningcompanion/models/question.py`:
   ```python
   class TrueFalseQuestion(Question):
       def evaluate_answer(self, user_answer: str) -> bool:
           # Your logic here
   ```

2. Update the factory function
3. Add tests in `tests/test_question.py`

### Adding New Modes

1. Create a new file in `learningcompanion/modes/`
2. Implement the mode class with a `run()` method
3. Add to `main.py` menu
4. Write tests in `tests/`

---

## 📈 Performance

- **Question Generation:** ~5-10 seconds for 5 questions
- **Freeform Evaluation:** ~2-3 seconds per answer
- **MCQ Evaluation:** Instant (direct comparison)
- **Statistics View:** Instant (in-memory data)

**Cost:** Using `gpt-4o-mini`, approximately $0.01-0.02 per practice session

---

## 🐛 Troubleshooting

### "API key not found"
- Make sure `.env` file exists in project root
- Check that `OPENAI_API_KEY` is set correctly
- Verify no spaces around the `=` sign

### "No questions available"
- Generate questions first (Option 1)
- Check that questions are enabled (Option 5)

### "Tests failing"
- Run `pytest tests/test_llm_client.py -v` to isolate API tests
- Make sure all dependencies are installed
- Check Python version (3.10+)

---

## 📝 License

MIT License - feel free to use, modify, and distribute!

---

## 🙏 Acknowledgments

- OpenAI GPT-4 for powering the intelligence
- Python community for excellent libraries
- All contributors and testers

---

## 🚀 Future Enhancements

- [ ] Support for images in questions
- [ ] Spaced repetition algorithm
- [ ] Multi-user support
- [ ] Web interface
- [ ] Mobile app
- [ ] Question sharing/import/export
- [ ] Study schedules and reminders
- [ ] Progress graphs and trends

---

## 📧 Contact & Support

- **Issues:** [GitHub Issues](https://github.com/TuringCollegeSubmissions/ksusan-SAE.3.5/issues)
- **Discussions:** [GitHub Discussions](https://github.com/TuringCollegeSubmissions/ksusan-SAE.3.5/discussions)
- **Email:** kemigisa32@gmail.com

---

## ⭐ Show Your Support

If this project helped you learn better, give it a ⭐ on GitHub!

---

**Built with ❤️ and AI • Happy Learning! 🎓**
