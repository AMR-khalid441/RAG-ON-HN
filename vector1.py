from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
import os
import json

# simple logic to migrate data from json to document , then generate embeddings with local model
# saving all this together in chroma db 
# also creating embeddings first with d
with open("comments.json", "r", encoding="utf-8") as f:
    hn_comments = json.load(f)


emb_model = OllamaEmbeddings(model="mxbai-embed-large")
db_location = "./chrome_langchain_db"    

add_documents = not os.path.exists(db_location)

docs = []
doc_ids = []

for comment in hn_comments:
    d = Document(
        page_content=comment["title"] + "\n" + comment["content"],
        metadata={
            "story_url": comment["story_url"],
            "comments_url": comment["comments_url"]
        },
        id=str(comment["id"])
    )
    docs.append(d)
    doc_ids.append(str(comment["id"]))

store = Chroma(
    collection_name="comments",
    persist_directory=db_location,
    embedding_function=emb_model
)

if add_documents:
    store.add_documents(documents=docs, ids=doc_ids)

retriever = store.as_retriever(
    search_kwargs={"k": 5}
                            )


