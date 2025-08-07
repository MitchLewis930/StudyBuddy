from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain
from langchain_openai import ChatOpenAI

def get_question_chain():
    prompt = ChatPromptTemplate.from_template(
        """
You are a tutor. Given the following content, generate a multiple choice question with 4 options and indicate the correct one.

Content:
{context}

Format:
Question: ...\n
A. ...\n
B. ...\n
C. ...\n
D. ...\n
Answer: ...
"""
    )
    
    llm = ChatOpenAI(model_name="gpt-4", temperature=0.7)
    return prompt | llm
    #return LLMChain(llm=llm, prompt=prompt)
