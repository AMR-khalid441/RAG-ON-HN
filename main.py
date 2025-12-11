from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from vector1 import retriever

# here is a simple rag .. to ask anything about the comments of HN website ,


model = OllamaLLM(model="llama3.2")

template = """
You are an expert in analyzing online discussions.

Here are some relevant Hacker News comments: {comments}

Answer the user's query based only on these comments. 
Be concise, accurate, and informative.

User's query: {user_query}
"""


prompt = ChatPromptTemplate.from_template(template)
chain = prompt | model

while True:
    print("\n\n-------------------------------")
    question = input("Ask your question (q to quit): ")
    print("\n\n")
    if question == "q":
        break
    
    comments = retriever.invoke(question)
    result = chain.invoke({"comments": comments, "user_query": question})
    print(result)