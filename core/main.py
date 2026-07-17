"""
Assignment 23 - Module 5: Putting It All Together
Sales Assistant Deep Agent — the capstone project.

Combines everything from earlier modules:
  - Planning (built into deepagents via the todo tool)
  - Delegation to a subagent team (lead_researcher, email_writer)
  - Persistent memory (core/AGENTS.md, loaded at startup)
  - Tools (mock CRM + mock company research)

This graph is also exposed for local deployment via `langgraph dev`
(see langgraph.json in the project root).

Run directly with:
    python -m core.main
"""

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from deepagents import create_deep_agent

from core.tools import get_lead_info, log_activity, search_company

load_dotenv()

# Gemini has no free tier for Egypt-based accounts -> using Groq.
# llama-4-scout has the highest free-tier TPM (30k), which matters because
# deepagents' built-in middleware (planning/filesystem/subagents) adds a
# fairly large system prompt on every call.
model = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=os.environ["GROQ_API_KEY"],
    temperature=0,
    max_retries=2,
)
# ---- Subagent team ----
lead_researcher_subagent = {
    "name": "lead_researcher",
    "description": (
        "Use this to research a lead before outreach. Give it a lead_id and "
        "it will look up their CRM info and research their company. Returns "
        "research notes only - does NOT write emails."
    ),
    "system_prompt": (
        "You are a sales research specialist. Given a lead_id: "
        "1) call get_lead_info to pull their CRM record, "
        "2) call search_company using their company name to find a personalization hook, "
        "3) return a short set of research notes (CRM info + company hook). "
        "Do not draft any email - that is another agent's job."
    ),
    "tools": [get_lead_info, search_company],
}

email_writer_subagent = {
    "name": "email_writer",
    "description": (
        "Use this to draft a personalized outreach email. Give it the lead's "
        "research notes and it will return a short, personalized email."
    ),
    "system_prompt": (
        "You are an outreach email specialist. Given research notes about a "
        "lead, write a short (under 150 words), friendly, personalized "
        "outreach email. Use only facts from the notes you were given - do "
        "not invent details. No hard-sell language."
    ),
}

orchestrator_prompt = """You are the Sales Assistant orchestrator.

For every request to prepare outreach for a lead:
1. Delegate to `lead_researcher` with the lead_id to get research notes.
2. Delegate to `email_writer` with those notes to draft the outreach email.
3. Call `log_activity` yourself to log that outreach was drafted for this lead.
4. Return the final email to the user as your answer.

Always delegate research and writing - do not do them yourself.
"""

agent = create_deep_agent(
    model=model,
    system_prompt=orchestrator_prompt,
    subagents=[lead_researcher_subagent, email_writer_subagent],
    tools=[log_activity],
    memory=["core/AGENTS.md"],
)


def run(lead_id: str):
    print(f">>> Preparing outreach for {lead_id} ...")
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": f"Prepare outreach for lead_id: {lead_id}",
                }
            ]
        }
    )
    print(">>> Done!")
    final_message = result["messages"][-1]
    print("\n=== FINAL OUTREACH EMAIL ===\n")
    print(final_message.content)
    return result


if __name__ == "__main__":
    run("lead_001")
