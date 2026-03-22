from crewai import Task, Crew
from agents.researcher import research_agent
from agents.writer import writer_agent
import os

# Take input
topic = input("Enter research topic: ")

# Define tasks
research_task = Task(
    description=f"Research the topic: {topic}. Provide detailed insights on trends, developments, challenges, and future scope.",
    expected_output="Detailed research points about the topic",
    agent=research_agent
)

write_task = Task(
    description=f"Create a well-structured report based on the research about: {topic}",
    expected_output="Formatted report with headings and clear explanation",
    agent=writer_agent
)

# Create crew
crew = Crew(
    agents=[research_agent, writer_agent],
    tasks=[research_task, write_task],
    verbose=True
)

# Run crew
result = crew.kickoff()

print("\n===== FINAL REPORT =====\n")
print(result)

# 🔥 Save result (IMPORTANT for your project requirement)
os.makedirs("knowledge_base", exist_ok=True)

filename = topic.replace(" ", "_") + ".txt"
filepath = os.path.join("knowledge_base", filename)

with open(filepath, "w", encoding="utf-8") as f:
    f.write(str(result))

print(f"\nReport saved to: {filepath}")