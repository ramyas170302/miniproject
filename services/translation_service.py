
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

from config.settings import GROQ_API_KEY, GROQ_MODEL


# Initialize the Groq language model
llm = ChatGroq(
    groq_api_key=GROQ_API_KEY,
    model=GROQ_MODEL,
    temperature=0
)


def translate_to_english(text, source_language="Auto-detect"):

    """
    Translate a citizen's complaint into English.

    Parameters:
        text: Original complaint
        source_language: English, Kannada, Hindi or Auto-detect

    Returns:
        Translated complaint in English
    """

    if not text or not text.strip():
        raise ValueError("Complaint text cannot be empty.")

    system_prompt = """
    You are a professional translator.

    Translate the citizen's complaint into clear English.

    Rules:
    1. Preserve the original meaning.
    2. Do not add new information.
    3. Do not remove important details.
    4. Keep names and locations unchanged.
    5. If the text is already English, return it unchanged.
    6. Return only the translated text.
    """

    user_prompt = f"""
    Source language: {source_language}

    Citizen complaint:
    {text}
    """

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ]

    response = llm.invoke(messages)

    return response.content.strip()


# Test the translation service
if __name__ == "__main__":

    complaint = "ನಮ್ಮ ಪ್ರದೇಶದಲ್ಲಿ ಐದು ದಿನಗಳಿಂದ ನೀರು ಬರುತ್ತಿಲ್ಲ."

    translated_text = translate_to_english(
        complaint,
        source_language="Kannada"
    )

    print("Original Complaint:")
    print(complaint)

    print("\nTranslated Complaint:")
    print(translated_text)
