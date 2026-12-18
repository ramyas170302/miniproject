
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

from config.settings import GROQ_API_KEY, GROQ_MODEL


# Initialize Groq LLM
llm = ChatGroq(
    groq_api_key=GROQ_API_KEY,
    model=GROQ_MODEL,
    temperature=0
)


def identify_department(complaint):
    """
    Identify the government department
    based on the citizen's complaint.
    """

    system_prompt = """
    You are an AI government complaint classification assistant.

    Identify the most suitable department for the complaint.

    Available departments:
    1. Garbage
    2. Water
    3. Electricity
    4. Road
    5. Streetlight
    6. Drainage

    Return ONLY the department name.
    If the complaint does not match any category,
    return Other.
    """

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Complaint: {complaint}")
    ]

    response = llm.invoke(messages)

    department = response.content.strip()

    allowed_departments = [
        "Garbage",
        "Water",
        "Electricity",
        "Road",
        "Streetlight",
        "Drainage",
        "Other"
    ]

    # Validate AI response
    if department not in allowed_departments:
        return "Other"

    return department


# Test the agent
if __name__ == "__main__":

    complaint = "Garbage has not been collected for five days."

    result = identify_department(complaint)

    print("Citizen Complaint:", complaint)
    print("Identified Department:", result)
