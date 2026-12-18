
from langchain_groq import ChatGroq
from config.settings import GROQ_API_KEY, GROQ_MODEL


def classify_complaint_priority(complaint):
    """
    Analyze a citizen complaint and return its priority and reason.
    """

    if not GROQ_API_KEY or not GROQ_MODEL:
        return "Medium", "AI configuration is missing. Manual review required."

    try:
        llm = ChatGroq(
            groq_api_key=GROQ_API_KEY,
            model=GROQ_MODEL,
            temperature=0
        )

        prompt = f"""
You are an AI assistant for a government complaint management system.

Analyze the following citizen complaint and classify its priority.

Priority levels:

High:
Serious problems involving immediate danger, major public safety
risks, severe infrastructure damage, or essential service emergencies.

Medium:
Problems affecting citizens or public services that need attention
but do not indicate an immediate emergency.

Low:
Minor issues with limited impact and no immediate safety risk.

Complaint:
{complaint}

Important rules:
1. Select only High, Medium, or Low.
2. Do not invent facts.
3. Give a short reason based only on the complaint.
4. If information is insufficient, choose Medium and mention
   that manual review is required.

Return exactly in this format:

Priority: High
Reason: Short explanation.
"""

        response = llm.invoke(prompt)
        result = response.content.strip()

        priority = "Medium"
        reason = "AI response could not be interpreted. Manual review required."

        for line in result.splitlines():
            if line.lower().startswith("priority:"):
                detected_priority = line.split(":", 1)[1].strip().title()

                if detected_priority in ["High", "Medium", "Low"]:
                    priority = detected_priority

            elif line.lower().startswith("reason:"):
                reason = line.split(":", 1)[1].strip()

        return priority, reason

    except Exception as error:
        print("Priority Agent Error:", error)

        return (
            "Medium",
            "AI classification failed. Manager review is required."
        )


if __name__ == "__main__":

    sample_complaint = (
        "A major water pipeline has burst and water is flooding the road."
    )

    priority, reason = classify_complaint_priority(sample_complaint)

    print("Complaint:", sample_complaint)
    print("Priority:", priority)
    print("Reason:", reason)
