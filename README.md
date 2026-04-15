# 🕹️ AI GameBuilder Crew  
### 🚀 Autonomous Multi-Agent Pipeline for Intelligent Game Development

An advanced **Agentic AI system** that builds complete games using a **multi-agent architecture**.

This project leverages **CrewAI + Gemini 2.5 Flash Lite** to simulate a **fully autonomous game development studio** — capable of planning, coding, validating, and executing games independently.

> ⚡ It doesn’t just generate code — it builds, runs, and fixes games automatically.

---

## 🚀 The Workflow

The system operates through a **hierarchy of intelligent agents**, each responsible for a stage in the game development lifecycle:

### 🧠 Agent Pipeline

- 📐 **Requirement Architect**  
  Converts raw user ideas into structured game mechanics  

- 👨‍💻 **Senior Engineer**  
  Builds modular and scalable game logic using `pygame`  

- ⚙️ **Autonomous Validator**  
  - Scans code using AST  
  - Detects missing dependencies  
  - Installs required packages  
  - Executes the game  

- 🧪 **Chief QA Agent**  
  - Validates runtime output  
  - Detects failures  
  - Reassigns tasks if needed  

---

## 🎮 Generated Games

The system can generate:

- 🐍 Snake  
- 👻 Pacman  
- 🚗 Car Racing  
- 🏃 Sidewalk Surfer  

> 📸 Check attached screenshots in this repo for generated outputs

---

## 🛠️ Tech Stack

| Category        | Tools Used |
|----------------|-----------|
| 🤖 Orchestration | CrewAI |
| 🧠 LLM Models   | Gemini 2.5 Flash Lite / Nemotron 120B (via OpenRouter) |
| 💾 Database     | Weaviate (Vector DB for RAG memory) |
| 🎮 Game Engine  | Pygame |
| ⚙️ Tools        | Custom AutonomousFileRunner (Subprocess + AST) |

---

## 🧠 Custom Feature: Smart Runtime Execution

This project includes a **Self-Configuring Execution Engine** — one of its most powerful features 🚀

When a game file is generated:

- 📦 Scans `.py` file using **Abstract Syntax Trees (AST)**  
- 🔎 Detects missing imports (e.g., `pygame`, `numpy`, `Pillow`)  
- ⚡ Installs required packages automatically  
- ▶️ Executes the game  
- 📋 Captures logs for debugging  

👉 This enables **fully autonomous execution without manual setup**

---

## 🔧 Installation & Setup

### 1️⃣ Environment Configuration

Create a `.env` file in the root directory:
GEMINI_API_KEY=your_key
WEAVIATE_URL=your_weaviate_endpoint
WEAVIATE_API_KEY=your_weaviate_key
SERPER_API_KEY=your_serper_key


---

### 2️⃣ Install Dependencies

```bash
pip install crewai crewai-tools pygame litellm python-dotenv
3️⃣ Run the Project
python main.py
📂 Project Structure
├── config/
│   ├── agents.yaml      # Agent roles & personalities
│   └── tasks.yaml       # Pipeline workflow
├── tools/
│   └── runner.py        # AutonomousFileRunner (AST + subprocess)
├── crew_file.py         # CrewAI setup & tool binding
└── main.py              # Entry point
💡 Key Highlights
🔥 Fully autonomous multi-agent system
🧠 Structured reasoning + execution loop
⚙️ Auto dependency resolution using AST
🎮 End-to-end game generation
🚀 Production-style agent orchestration
🚀 Future Improvements
🌐 Web-based UI for game generation
🎤 Voice-based interaction
🧠 RL-based agent optimization
🎮 More advanced game engines (Unity / Unreal pipelines)
🤝 Contributing

Contributions are welcome!
Feel free to fork, improve, and raise PRs 🚀

📜 License

MIT License © Jatavath Jeevan

⭐ Support

If you like this project, consider giving it a ⭐ on GitHub!


---

# 🔥 Now you can:
👉 Copy → paste into `README.md` → done  
👉 It will render perfectly on GitHub  

---

If you want next:
👉 I can add **badges (stars, Python version, license)**  
👉 or make it **top trending README with GIF demo 🔥**  

Just tell 👍
