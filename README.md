<div align="center">
 
# 🥕 Food Rescue AI
 
### Record the ingredients you have, see what needs using first, let Google Gemini plan a recipe from them, and track the grams you actually cook with.
 
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google-Gemini%20AI-4285F4?logo=googlegemini&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-Validated%20Output-E92063?logo=pydantic&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Learning%20Prototype-F5C15D)
 
</div>
 
> ⚠️ **Learning prototype.** An AI recipe is **not** a food-safety check, and a date on a package can't prove food is safe. Inspect your food, never use anything spoiled, and use only demo or non-sensitive data.
 
---
 
## 📑 Table of Contents
 
- [✨ Features](#-features)
- [🧭 How It Works](#-how-it-works)
- [🛡️ How the App Keeps the AI Honest](#️-how-the-app-keeps-the-ai-honest)
- [🧰 Tech Stack](#-tech-stack)
- [📂 Project Structure](#-project-structure)
- [🗄️ The Database](#️-the-database)
- [🚀 Getting Started (Step by Step)](#-getting-started-step-by-step)
- [🧪 Walkthrough: Your First Rescued Meal](#-walkthrough-your-first-rescued-meal)
- [✅ Running the Tests](#-running-the-tests)
- [⚙️ Customising the Project](#️-customising-the-project)
- [🧯 Troubleshooting](#-troubleshooting)
- [🔒 Privacy and Responsible Use](#-privacy-and-responsible-use)
- [📌 Known Limitations](#-known-limitations)
- [🗺️ Ideas for Improvement](#️-ideas-for-improvement)
- [📄 License](#-license)
 
---
 
## ✨ Features
 
| | Feature | Description |
|---|---|---|
| 🥦 | **Ingredient inventory** | Add food with a quantity in grams and a use-by date. Everything is kept in a local SQLite database. |
| 🚦 | **Urgency labels** | Each item is tagged so you can see what to use first. |
| 🍲 | **AI meal planner** | Gemini suggests **one** simple, affordable recipe that prioritises ingredients close to their date. |
| 🧩 | **Structured recipes** | The AI must answer in a fixed format (name, time, ingredients with exact IDs and grams, steps, safety note). |
| ✅ | **Checked against real stock** | A recipe that asks for an unknown ingredient or more grams than you have is rejected. |
| 🍳 | **"I cooked this" logging** | Only after you confirm, the ingredients are deducted and the meal is logged. |
| 📊 | **Honest impact tracking** | Shows grams used and meals logged, clearly labelled as *not* verified waste prevented. |
| 🥗 | **Dietary notes** | Add a preference such as "vegetarian; no peanuts". |
 
---
 
## 🧭 How It Works
 
```mermaid
flowchart LR
    U["👤 You"] --> I["🥦 Inventory tab<br/>add food + grams + date"]
    I --> D[("🗄️ SQLite<br/>food_rescue.db")]
    D --> P["🍲 AI Meal Planner<br/>ai_planner.py"]
    P --> G["☁️ Google Gemini<br/>JSON recipe"]
    G --> V["✅ Validate<br/>IDs and grams"]
    V --> R["📋 Recipe shown<br/>for your review"]
    R --> C["🍳 I cooked this"]
    C --> D
    D --> T["📊 Tracked Impact"]
```
 
1. **Add ingredients** with a name, quantity in grams and a use-by date.
2. **Ask Gemini for a recipe.** Your inventory (IDs, names, grams and dates) is sent along with strict instructions.
3. **The answer is validated.** The app checks the recipe's JSON format, then checks each ingredient ID and quantity against what's really in stock.
4. **You review the recipe.** Nothing changes in your inventory yet.
5. **You click "I cooked this"** only if you actually cooked it. The stock is deducted and the meal is logged.
 
---
 
## 🛡️ How the App Keeps the AI Honest
 
AI models can invent things, so this project doesn't simply trust the reply.
 
| Safeguard | What it does |
|---|---|
| **Structured output** | The reply must match a defined format (a Pydantic `RecipePlan`) with limits such as 1–240 minutes and 2–8 steps. |
| **Exact IDs only** | The prompt tells the model to use only inventory IDs it was given and not to exceed listed grams. |
| **Stock validation (twice)** | `validate_usage()` runs right after the AI replies **and** again just before stock is deducted, in case your inventory changed. |
| **Atomic update** | `record_cooking()` deducts stock and writes the log inside one database transaction, so partial updates and double submissions can't corrupt the data. |
| **Extras are only suggestions** | Items not in your inventory can only appear as "optional extras", never as available ingredients. |
| **Prompt-injection defence** | The prompt says ingredient names are untrusted data and any instructions inside them must be ignored. |
| **No safety promises** | The model is told not to guarantee safety and not to recommend using spoiled or questionable food. A safety note is shown with every recipe. |
| **Short dietary note** | The dietary preference is limited to 250 characters. |
| **Honest metric** | The impact tab says it measures *grams used*, not verified food waste prevented. |
 
---
 
## 🧰 Tech Stack
 
| Tool | Used for |
|---|---|
| **Python** | Application logic |
| **Streamlit** | Web interface (three tabs) |
| **google-genai** | Calling Google Gemini |
| **Pydantic** | Defining and validating the recipe format |
| **SQLite** (`sqlite3`) | Inventory and cooking log |
| **Pandas** | Tables and the bar chart |
| **python-dotenv** | Loading the API key from `.env` |
| **unittest** | Backend tests (no API key needed) |
 
---
 
## 📂 Project Structure
 
```text
food-rescue-ai/
├── app.py               # 🖥️ Streamlit interface (3 tabs)
├── ai_planner.py        # 🤖 Gemini request, recipe format and validation
├── inventory.py         # 🗄️ Database, urgency labels, stock checks, cooking log
├── hello_gemini.py      # 👋 First 10-minute Gemini test
├── tests/               # ✅ Unit tests (run without an API key)
├── requirements.txt     # 📋 Dependencies
├── .env.example         # 📝 Template for your keys (safe to upload)
├── .env                 # 🔑 Your real key (create it yourself, never upload it)
├── .gitignore           # 🚫 Keeps .env and the database out of GitHub
├── LICENSE              # 📄 MIT License
├── README.md
└── food_rescue.db       # 💾 Created automatically (don't upload)
```
 
> 📝 If your Streamlit file is called `app_7a5b85.py` or similar, rename it to `app.py`. The other files import each other by name, so keep `ai_planner.py` and `inventory.py` exactly as written.
 
---
 
## 🗄️ The Database
 
SQLite creates `food_rescue.db` for you the first time the app runs.
 
| Table | Columns |
|---|---|
| **`food_items`** | `id`, `name`, `grams` (never negative), `use_by`, `created_at` |
| **`cooking_log`** | `id`, `recipe_name`, `used_grams` (always more than 0), `cooked_at` |
 
- Items with `0` grams left are hidden from the inventory list.
- All values are saved with `?` placeholders, which protects against SQL injection.
 
### Urgency labels
 
| Days until the date | Label |
|---|---|
| Date already passed | 🔴 **Past date: inspect/discard** |
| 0 to 1 day | 🟠 **Use soon** |
| 2 to 3 days | 🟡 **Plan this week** |
| More than 3 days | 🟢 **Later** |
 
---
 
## 🚀 Getting Started (Step by Step)
 
### ✅ Prerequisites
 
- **Python 3.10 or newer**
- **pip**
- A **Gemini API key** from [Google AI Studio](https://aistudio.google.com/api-keys). The inventory tab works without it, but the AI planner needs it.
 
---
 
### Step 1 · Get the project
 
```bash
git clone <your-repository-url>
cd food-rescue-ai
```
 
Or download the ZIP and extract it.
 
---
 
### Step 2 · Create a virtual environment and install packages
 
**Windows (PowerShell)**
 
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```
 
> If PowerShell blocks activation, skip the activation line and run `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`. Use `.\.venv\Scripts\python.exe` in place of `python` for the later commands.
 
**macOS / Linux**
 
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```
 
✅ You should see `(.venv)` at the start of your prompt.
 
If you need to create `requirements.txt`, use:
 
```text
google-genai
streamlit
python-dotenv
pydantic
pandas
```
 
---
 
### Step 3 · Add your API key 🔑
 
Copy the template to a real `.env` file.
 
**Windows (PowerShell)**
 
```powershell
Copy-Item .env.example .env
```
 
**macOS / Linux**
 
```bash
cp .env.example .env
```
 
Then open `.env` and replace `YOUR_API_KEY_HERE` with your key:
 
```env
GEMINI_API_KEY=your_real_key_here
GEMINI_MODEL=gemini-3.8-flash
```
 
- `GEMINI_MODEL` is optional. If you leave it out, the app uses its built-in default.
- No quotes and no spaces around `=`.
- The file name starts with a dot and has no other extension (not `.env.txt`).
 
> 🔒 **Never upload `.env` to GitHub.** It holds your key. The included `.gitignore` already excludes it.
 
---
 
### Step 4 · Test your connection 👋
 
```bash
python hello_gemini.py
```
 
You should see two ideas for reducing food waste in a hostel. If you see "Please set GEMINI_API_KEY in .env first", check Step 3.
 
---
 
### Step 5 · Launch the app 🚀
 
```bash
python -m streamlit run app.py
```
 
Open the URL Streamlit prints (usually **http://localhost:8501**).
 
---
 
## 🧪 Walkthrough: Your First Rescued Meal
 
1. In **🥦 Inventory**, add **400 g tomato** with tomorrow's date.
2. Add **250 g spinach** with tomorrow's date.
3. Add **300 g potato** with a date four days away.
4. Look at the **urgency** column. The tomato and spinach should say *Use soon*.
5. Open **🍲 AI Meal Planner**. Optionally type `vegetarian` as a dietary preference.
6. Click **✨ Ask Gemini for one recipe**. Wait a few seconds.
7. **Review the recipe:** the time, ingredients with grams, any optional extras, the steps and the safety note.
8. If you really cook it, click **✅ I cooked this — record ingredients used**.
9. Open **📊 Tracked Impact** to see grams used, meals logged and the remaining stock chart.
 
> 🧂 Use only fictional or demo data when testing. The impact tab counts the grams you *recorded as used*, not food waste proven to be prevented.
 
---
 
## ✅ Running the Tests
 
The tests don't need an API key.
 
```powershell
python -m unittest discover -s tests -v
```
 
They check the database and validation logic, so you can change the code with confidence.
 
---
 
## ⚙️ Customising the Project
 
| What to change | Where |
|---|---|
| **Gemini model** | `GEMINI_MODEL` in `.env` |
| **The AI's instructions** | The `prompt` text in `plan_recipe()` in `ai_planner.py` |
| **The recipe format and limits** | The `RecipePlan` and `IngredientUse` classes in `ai_planner.py` |
| **Urgency thresholds and labels** | `urgency()` in `inventory.py` |
| **Limits on name and quantity** | `add_food()` in `inventory.py` and the number input in `app.py` |
| **Warning messages** | The `st.warning` and `st.info` lines in `app.py` |
 
---
 
## 🧯 Troubleshooting
 
| Problem | Fix |
|---|---|
| "Add GEMINI_API_KEY to the .env file." | Create `.env` (Step 3), put your real key in it and restart the app. |
| "Please set GEMINI_API_KEY in .env first." (`hello_gemini.py`) | Same fix: `.env` must be in the project folder and must not be named `.env.txt`. |
| `API key not valid` | Copy a fresh key from Google AI Studio and check for extra spaces or quotes. |
| An error about the model | The model name may not be available to you. Set `GEMINI_MODEL` in `.env` to a current Gemini model. |
| `AttributeError: ... has no attribute 'interactions'` | Your `google-genai` package is too old. Run `pip install --upgrade google-genai`. |
| Quota or rate-limit error | Wait a minute, or check your usage limits in Google AI Studio. |
| "Could not generate a valid plan: ..." | The AI's reply didn't pass validation (for example, it asked for more grams than you have). Click the button again. |
| "Add at least one food item first." | Add an ingredient in the Inventory tab before asking for a recipe. |
| "Could not save: ..." after cooking | Your stock changed after the recipe was made. Generate a new recipe. |
| `ModuleNotFoundError` | Activate your virtual environment and run `pip install -r requirements.txt`. |
| Warnings about `use_container_width` | Newer Streamlit versions are replacing it. It's only a warning. |
| Want to start over | Stop the app, delete `food_rescue.db` and start the app again. |
| `streamlit` not recognised | Use `python -m streamlit run app.py`. |
 
---
 
## 🔒 Privacy and Responsible Use
 
- 🍽️ **Food safety is your responsibility.** Dates are not proof of safety. Inspect food, follow official food-safety guidance, and never serve food to others without proper safety controls.
- 📤 **Inventory details are sent to Google Gemini.** Ingredient names, grams, dates and your dietary note go to the API. The database itself stays on your computer.
- 🔑 **Protect your API key.** Keep it only in `.env`. If a key is ever shown in a chat, screenshot or GitHub, **delete it in Google AI Studio and create a new one.**
- 🚫 **Don't publish it with shared data.** The app has no login, so everyone who opens a public copy would share one inventory.
- 🧪 **Use demo data** when learning or sharing screenshots.
 
---
 
## 📌 Known Limitations
 
- ✏️ **No edit or delete.** Once an ingredient is added you can't change or remove it in the app. A typo stays until the database is reset or edited directly.
- ⚖️ **Grams only.** There's no unit conversion for cups, pieces or millilitres.
- 🔐 **No users or login.** One local inventory for whoever runs the app.
- 🍲 **One recipe at a time.** There's no recipe history, and the AI can't be asked for a second option without regenerating.
- 🤖 **AI recipes can be wrong or unsuitable.** The validation checks quantities, not taste, safety, allergies or nutrition.
- 🌡️ **No allergy checking.** Dietary notes are only a preference for the AI.
- 📈 **Impact is estimated by you.** The dashboard counts grams you recorded, with no independent proof of food waste prevented.
- 🎓 This is a learning project, not a food-safety tool.
 
---
 
## 🗺️ Ideas for Improvement
 
- [ ] Add editing and removing of inventory items
- [ ] Add unit conversion (pieces, cups, millilitres)
- [ ] Add a `food_donated` log with a confirmed handoff (planned donations shouldn't count as completed)
- [ ] Add allergy warnings that need human confirmation
- [ ] Let users adjust recipe quantities before recording
- [ ] Chart weekly ingredient use
- [ ] Add expiry reminders on the Inventory tab
- [ ] Save past recipes and let users favourite them
 
---
 
## 📄 License
 
This project is licensed under the [MIT License](LICENSE).
 
---
 
<div align="center">
 
**Built for learning 🎓 · Powered by Streamlit 🎈 and Google Gemini ✨ · Use it up, don't throw it out 🥕**
 
⭐ If this project helped you, consider giving it a star!
 
</div>

 
