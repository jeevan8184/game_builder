from typing import List
from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import FileWriterTool, WeaviateVectorSearchTool,SerperDevTool
import os
import weaviate
from weaviate.classes.init import Auth
from dotenv import load_dotenv

load_dotenv()


WEAVIATE_URL = "https://xwhwza5ltimtwiafg33vuw.c0.asia-southeast1.gcp.weaviate.cloud"
WEAVIATE_API_KEY=os.getenv("WEAVIATE_API_KEY")

# llm = LLM(
#     model="gemini/gemini-2.5-flash-lite",
#     temperature=0.1,
#     api_key=os.getenv("GEMINI_API_KEY")
# )

llm = LLM(
    model="openrouter/nvidia/nemotron-3-super-120b-a12b:free",
    temperature=0.2,
    api_key=os.getenv("OPENROUTER_API_KEY")
)


# client = weaviate.connect_to_weaviate_cloud(
#     cluster_url=WEAVIATE_URL,
#     auth_credentials=Auth.api_key(WEAVIATE_API_KEY),
# )

# print(client.is_ready())

weaviate_tool = WeaviateVectorSearchTool(
    collection_name='gameBuilder', 
    limit=4,
    weaviate_cluster_url=WEAVIATE_URL,
    weaviate_api_key=WEAVIATE_API_KEY,
)

search_tool = SerperDevTool(
    api_key=os.getenv("SERPER_API_KEY"),
)


@CrewBase
class GameBuilderCrew:
    """GameBuilder crew"""
    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def prompt_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["prompt_agent"],
            llm=llm,
            verbose=True,
            tools=[search_tool,weaviate_tool]
        )

    @agent
    def senior_engineer_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['senior_engineer_agent'],
            llm=llm,
            allow_delegation=False,
            verbose=True
        )
    
    @agent
    def qa_engineer_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['qa_engineer_agent'],
            llm=llm,
            allow_delegation=False,
            verbose=True
        )
    
    @agent
    def chief_qa_engineer_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['chief_qa_engineer_agent'],
            llm=llm,
            allow_delegation=True,
            verbose=True
        )

    @agent
    def file_saver_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['file_saver_agent'],
            llm=llm,
            tools=[FileWriterTool()],
            allow_delegation=False,
            verbose=True
        )
    @task
    def prompt_task(self) -> Task:
        return Task(
            config=self.tasks_config["prompt_task"],
            agent=self.prompt_agent()
        )

    @task
    def code_task(self) -> Task:
        return Task(
            config=self.tasks_config['code_task'],
            agent=self.senior_engineer_agent()
        )

    @task
    def review_task(self) -> Task:
        return Task(
            config=self.tasks_config['review_task'],
            agent=self.qa_engineer_agent(),
            # output_json=ResearchRoleRequirements
        )

    @task
    def evaluate_task(self) -> Task:
        return Task(
            config=self.tasks_config['evaluate_task'],
            agent=self.chief_qa_engineer_agent()
        )

    @task
    def save_game_task(self) -> Task:
        return Task(
            config=self.tasks_config['save_game_task'],
            agent=self.file_saver_agent()
        )


    @crew
    def crew(self) -> Crew:
        """Creates the GameBuilderCrew"""
        return Crew(
            agents=self.agents,  # Automatically created by the @agent decorator
            tasks=self.tasks,  # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True, 
        )



