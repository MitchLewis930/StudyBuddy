from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain
from langchain_openai import ChatOpenAI

def get_feedback_chain():
    prompt = ChatPromptTemplate.from_template(
    """

    Evaluate the student's answer to the following question. 

    Question: {question}
    Student's Answer: {user_answer}
    Correct Answer: {correct_answer}
    Reference:
    {context}

    Return a JSON object with:
    - 'correct': true or false
    - 'feedback': a sentence of explanation

    RETURN JSON ONLY. Example:
    {{"correct": true, "feedback": "Good job! Your answer is accurate."}}
    """


    )
    llm = ChatOpenAI(model_name="gpt-4", temperature=0.7)
    return prompt |llm
    #return LLMChain(llm=llm, prompt=prompt)
