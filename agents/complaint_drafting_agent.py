
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

from config.settings import GROQ_API_KEY, GROQ_MODEL


# Initialize Groq AI model
llm = ChatGroq(
    groq_api_key=GROQ_API_KEY,
    model=GROQ_MODEL,
    temperature=0.3
)


def draft_complaint_email(
    citizen_name,
    category,
    complaint,
    language="English"
):
    """
    Generate a formal government complaint email.
    """

    system_prompt = f"""
    You are a professional government complaint email writer.

    Your task is to convert the citizen's complaint
    into a polite and formal email.

    Follow these rules:
    1. Write a suitable email subject.
    2. Start with Respected Sir/Madam.
    3. Explain the citizen's problem clearly.
    4. Request the department to take necessary action.
    5. End with a polite thank you.
    6. Do not invent facts or additional details.
    7. Use the requested language: {language}.

    Return the complete email only.
    """

    user_prompt = f"""
    Citizen Name: {citizen_name}
    Complaint Category: {category}
    Complaint Description: {complaint}

    Generate a formal complaint email.
    """

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ]

    response = llm.invoke(messages)

    return response.content.strip()


# Test the agent
if __name__ == "__main__":

    email = draft_complaint_email(
        citizen_name="Ramya",
        category="Garbage",
        complaint=(
            "Garbage has not been collected "
            "in our area for five days."
        ),
        language="English"
    )

    print("\nGenerated Complaint Email:\n")
    print(email)
