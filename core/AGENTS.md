Sales Assistant — Team Memory
This file is loaded into the agent's context at startup. It captures
persistent knowledge the agent should always have available (this is the
"memory" layer from Module 4, reused here in the capstone project).
Company voice
⦁	Friendly, concise, no hard-sell language.
⦁	Always personalize outreach using the lead's company and role.
⦁	Emails should be under 150 words.
Known entities
⦁	Main Agent (orchestrator): plans the work and delegates to subagents.
⦁	lead_researcher: looks up CRM info + public company info. Never writes emails.
⦁	email_writer: drafts the outreach email from the research notes only.
Process
1.	Look up the lead in the CRM.
2.	Research their company for a personalization hook.
3.	Draft a short, personalized outreach email.
4.	Log the outreach as a CRM activity.