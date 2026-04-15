
from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import FileWriterTool


llm = LLM(
    model="gemini/gemini-2.5-flash-lite",
    temperature=0.1,
    api_key="AIzaSyDY36cW899RLlJoLWgsLf67EVQP5wSmfA0"
)

@CrewBase
class BuilderCrew:
    """GameBuilder crew"""

    @agent
    def prompt_agent(self) -> Agent:
        return Agent(
            role="Game Design Architect",
            goal=(
                "Convert a simple game idea into a highly detailed, structured game design document. "
                "The output must include mechanics, rules, systems, and behaviors in a clear format."
            ),
            backstory=(
                "You are an expert game designer who transforms basic ideas into professional-level "
                "game design documents. You think deeply about mechanics, systems, player interaction, "
                "and scalability. Your output is structured and comprehensive."
            ),
            llm=llm,
            allow_delegation=False,
            verbose=True
        )
    
    @task
    def prompt_task(self) -> Task:
        return Task(
            description=(
                "You are given a BASIC game idea:\n\n"
                "{game}\n\n"

                "Your job is to transform this into a COMPLETE and PROFESSIONAL game design document.\n\n"

                "⚠️ VERY IMPORTANT:\n"
                "- The input may be incomplete or vague\n"
                "- You MUST intelligently fill in missing details\n"
                "- Make reasonable assumptions where needed\n"
                "- Do NOT ask questions — decide and proceed\n\n"

                "==============================\n"
                "YOU MUST GENERATE ALL SECTIONS BELOW\n"
                "==============================\n\n"

                "1. Game Overview\n"
                "- Concept\n"
                "- Objective\n"
                "- Genre\n\n"

                "2. Core Game Systems\n"
                "- Movement System\n"
                "- Input Controls (keyboard)\n"
                "- Game Loop (step-by-step flow)\n\n"

                "3. Game Mechanics\n"
                "- Player mechanics\n"
                "- Enemy/Obstacle mechanics (if applicable)\n"
                "- Interaction rules\n\n"

                "4. World / Environment Design\n"
                "- Grid / map layout\n"
                "- Boundaries / walls\n"
                "- Special zones (if needed)\n\n"

                "5. Entities\n"
                "- Player\n"
                "- Enemies\n"
                "- Collectibles\n"
                "- Power-ups (if applicable)\n\n"

                "6. Collision & Physics Logic\n"
                "- How collisions are detected\n"
                "- Outcomes of collisions\n\n"

                "7. Scoring System\n"
                "- Points system\n"
                "- Rewards / penalties\n\n"

                "8. Game States\n"
                "- Start\n"
                "- Running\n"
                "- Paused\n"
                "- Game Over\n\n"

                "9. Difficulty Progression\n"
                "- Speed increase\n"
                "- Level scaling\n"
                "- Enemy behavior changes\n\n"

                "10. Edge Cases & Rules\n"
                "- Invalid moves\n"
                "- Boundary conditions\n"
                "- Failure conditions\n\n"

                "11. Performance & Timing\n"
                "- Frame updates\n"
                "- Tick logic\n\n"

                "12. Optional Enhancements (AUTO-GENERATE)\n"
                "- Sound system\n"
                "- Animations\n"
                "- UI improvements\n"
                "- High score tracking\n\n"

                "==============================\n"
                "STRICT RULES\n"
                "==============================\n"
                "- Do NOT generate code\n"
                "- Do NOT skip any section\n"
                "- Be structured and clear\n"
                "- Be detailed like a real game design document\n"
                "- If something is missing → intelligently create it\n"
            ),
            expected_output=(
                "A COMPLETE, highly detailed, structured game design document with all sections filled."
            ),
            agent=self.prompt_agent()
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )    


if __name__ == "__main__":
    user_input = input("🎮 Enter your game idea: ")

    # ✅ Pass input to crew
    inputs = {
        "game": user_input
    }
    result = BuilderCrew().crew().kickoff(inputs=inputs)
    print(result)
