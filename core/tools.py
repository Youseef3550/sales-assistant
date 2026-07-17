"""
Tools used by the Sales Assistant deep agent and its subagents.
Mock CRM + mock web search so the whole thing runs with just a Groq key
(no extra paid CRM/search API needed for the demo).
"""

from langchain_core.tools import tool

# ---- Mock CRM "database" ----
_CRM_DB = {
    "lead_001": {
        "name": "Sara Ahmed",
        "company": "NovaRetail",
        "role": "Head of Operations",
        "industry": "E-commerce",
        "notes": "Downloaded our pricing PDF last week. Not contacted yet.",
    },
    "lead_002": {
        "name": "Omar Farouk",
        "company": "BuildTrust Construction",
        "role": "IT Manager",
        "industry": "Construction",
        "notes": "Attended our webinar. Asked about integration with existing ERP.",
    },
}

_ACTIVITY_LOG = []


@tool
def get_lead_info(lead_id: str) -> str:
    """Look up a lead's info in the CRM by lead_id (e.g. 'lead_001').

    Args:
        lead_id: the CRM id of the lead
    """
    lead = _CRM_DB.get(lead_id)
    if not lead:
        return f"No lead found with id '{lead_id}'. Available ids: {list(_CRM_DB.keys())}"
    return (
        f"Name: {lead['name']}\n"
        f"Company: {lead['company']}\n"
        f"Role: {lead['role']}\n"
        f"Industry: {lead['industry']}\n"
        f"Notes: {lead['notes']}"
    )


@tool
def log_activity(lead_id: str, activity: str) -> str:
    """Log a sales activity (e.g. 'sent outreach email') against a lead in the CRM.

    Args:
        lead_id: the CRM id of the lead
        activity: short description of what was done
    """
    _ACTIVITY_LOG.append({"lead_id": lead_id, "activity": activity})
    return f"Logged activity for {lead_id}: {activity}"


# ---- Mock company research tool (swap for Tavily for real web search) ----
_COMPANY_KB = {
    "novaretail": (
        "NovaRetail is a mid-size e-commerce company (~150 employees) selling home "
        "goods online. They've been expanding into new markets and have publicly "
        "mentioned struggling with inventory management across warehouses."
    ),
    "buildtrust construction": (
        "BuildTrust Construction is a regional construction firm (~300 employees). "
        "They rely on an older ERP system and have mentioned wanting better "
        "integration between field teams and back-office systems."
    ),
}


@tool
def search_company(company_name: str) -> str:
    """Search for public information about a company to help personalize outreach.

    Args:
        company_name: name of the company to research
    """
    key = company_name.lower().strip()
    for k, v in _COMPANY_KB.items():
        if k in key or key in k:
            return f"[research on '{company_name}']: {v}"
    return (
        f"[research on '{company_name}']: No specific info found in mock KB. "
        "Draft outreach using only the CRM notes."
    )
