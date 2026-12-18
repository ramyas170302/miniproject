
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from agents.department_agent import identify_department
from agents.complaint_drafting_agent import draft_complaint_email
from agents.priority_agent import classify_complaint_priority

from services.translation_service import translate_to_english

from database.db import get_department_by_category


# -----------------------------------------
# 1. DEFINE WORKFLOW STATE
# -----------------------------------------

class ComplaintState(TypedDict):
    citizen_name: str
    citizen_email: str
    complaint: str
    category: str
    language: str

    translated_complaint: str
    department: str
    department_email: str

    priority: str
    priority_reason: str

    drafted_email: str


# -----------------------------------------
# 2. TRANSLATION AGENT
# -----------------------------------------

def translation_node(state):

    translated_text = translate_to_english(
        state["complaint"],
        source_language="Auto-detect"
    )

    return {
        "translated_complaint": translated_text
    }


# -----------------------------------------
# 3. DEPARTMENT IDENTIFICATION AGENT
# -----------------------------------------

def department_node(state):

    department = identify_department(
        state["translated_complaint"]
    )

    # Use the citizen's selected category
    # if the AI cannot identify the department.

    if department == "Other":
        department = state["category"]

    department_email = ""

    if department != "Other":
        department_data = get_department_by_category(department)

        if department_data:
            department_email = department_data["email"]

    return {
        "department": department,
        "department_email": department_email
    }


# -----------------------------------------
# 4. PRIORITY CLASSIFICATION AGENT
# -----------------------------------------

def priority_node(state):

    priority, reason = classify_complaint_priority(
        state["translated_complaint"]
    )

    return {
        "priority": priority,
        "priority_reason": reason
    }


# -----------------------------------------
# 5. EMAIL DRAFTING AGENT
# -----------------------------------------

def drafting_node(state):

    drafted_email = draft_complaint_email(
        citizen_name=state["citizen_name"],
        category=state["department"],
        complaint=state["complaint"],
        language=state["language"]
    )

    return {
        "drafted_email": drafted_email
    }


# -----------------------------------------
# 6. BUILD LANGGRAPH WORKFLOW
# -----------------------------------------

graph = StateGraph(ComplaintState)

graph.add_node("translation_agent", translation_node)

graph.add_node("department_agent", department_node)

graph.add_node("priority_agent", priority_node)

graph.add_node("drafting_agent", drafting_node)


# Define execution order

graph.add_edge(START, "translation_agent")

graph.add_edge("translation_agent", "department_agent")

graph.add_edge("department_agent", "priority_agent")

graph.add_edge("priority_agent", "drafting_agent")

graph.add_edge("drafting_agent", END)


# Compile workflow

complaint_workflow = graph.compile()
