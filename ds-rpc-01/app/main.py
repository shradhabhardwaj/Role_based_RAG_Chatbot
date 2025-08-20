from typing import Dict
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBasic, HTTPBasicCredentials

#---new imports---
import os
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai

#security imports for JWT(JSON Web Token)
from jose import JWTError, jwt
from fastapi import Header
import secrets # for generating secret key

#RAG imports
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer
from openai import OpenAI

#---Load Environment Variables from .env file---
load_dotenv()

#----JWT Security Configuration---
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

#-----RAG setup-------
#initializing models and clients once to be reused across requests.
try:
    embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    qdrant_client=QdrantClient("localhost", port=6333)
    genai.configure(api_key=os.getenv("GOOLE_API_KEY"))
    llm_model=genai.GenerativeModel('gemini-1.5-flash-latest')
    QDRANT_COLLECION_NAME="finsolve_docs"

except Exception as e:
    print(f"Error during RAG setup: {e}")


app = FastAPI()
security = HTTPBasic()

# Dummy user database
users_db: Dict[str, Dict[str, str]] = {
    "Tony": {"password": "password123", "role": "Engineering"},
    "Bruce": {"password": "securepass", "role": "Marketing"},
    "Sam": {"password": "financepass", "role": "Finance"},
    "Peter": {"password": "pete123", "role": "Engineering"},
    "Sid": {"password": "sidpass123", "role": "Marketing"},
    "Natasha": {"password": "hrpass123", "role": "HR"}
}

#---adding pydantic models for data validation for FAST API(will define what datataye of the request and responce data will be.)---

#--for defining the datatype of input from user---
class ChatQuery(BaseModel):
    query:str    #-> query will be of string type.

#---for defining the autherization context---
class TokenData(BaseModel):
    #->  username and assword will be of string type. None indicates the fiedas are optional.
    username:str | None=None
    role:str | None=None


# Authentication dependency
"""def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    username = credentials.username
    password = credentials.password
    user = users_db.get(username)
    if not user or user["password"] != password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"username": username, "role": user["role"]}
"""

def create_access_token(data:dict):
    #---create a JWT access Token.---
    to_encode=data.copy()
    encodeed_jwt=jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=ALGORITHM)
    return encodeed_jwt

def get_current_user(token:str=Header(..., description="Bearer token for authentication")):
    #---dependency to decode and validate a JWT token and get the users role---
    credentials_exception=HTTPException(
        status_code=401,
        detail="Could not validate credetials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload=jwt.decode(token, JWT_SECRET_KEY, algorithms=[ALGORITHM])
        username: str=payload.get("sub")
        role: str=payload.get("role")
        if username is None or role is None:
            raise credentials_exception
        return TokenData(username=username, role=role)
    except JWTError:
        raise credentials_exception

# Login endpoint
"""@app.get("/login")
def login(user=Depends(authenticate)):
    return {"message": f"Welcome {user['username']}!", "role": user["role"]}
"""
@app.post("/login", summary="User Login")
def login(credentials: HTTPBasicCredentials=Depends(security)):
    #Logs a user in using basic auth and returns a JWT token.   
    username=credentials.username
    password=credentials.password
    user=users_db.get(username)
    if not user or user["password"] != password:
        raise HTTPException(status_code=401, details="Invalid username or password")
    
    #create token with username and role
    access_token=create_access_token(data={"sub":username, "role":user["role"]})
    return {"access_token": access_token, "token_type": "bearer", "role":user["role"]}
# Protected test endpoint
"""@app.get("/test")
def test(user=Depends(authenticate)):
    return {"message": f"Hello {user['username']}! You can now chat.", "role": user["role"]}
"""

# Protected chat endpoint
@app.post("/chat", summary="Process a chat query")

def chat(request: ChatQuery, current_user: TokenData=Depends(get_current_user)):
    user_query=request.query
    user_role=current_user.role

    #embed the user's query:
    query_vector=embedding_model.encode(user_query).tolist()

    #secure retrival
    role_filter=None
    if user_role != "C-Level":
        role_filter=models.Filter(must=[models.FieldCondition(key="metadata.allowed_roles", match=models.MatchValue(value=user_role))])
    retrived_docs=qdrant_client.search(collection_name=QDRANT_COLLECION_NAME,
        query_vector=query_vector,
        query_filter=role_filter,
        limit=5)
    if not retrived_docs:
        return {"response":"I'm sorry,  I couldn't find any information relevant to your role for that query.", "sources": []} 
    # 3. Augment (Create the prompt for the LLM)
    context = "\n---\n".join([doc.payload['content'] for doc in retrived_docs])
    sources = list(set([doc.payload['metadata']['source'] for doc in retrived_docs]))
    prompt = f"""
    You are FinSolve's expert AI assistant. Answer the user's question based *only* on the provided context.
    If the context doesn't contain the answer, say that you don't have enough information.
    Cite the sources you used from the list provided.

    CONTEXT:
    {context}
    
    USER QUESTION: {user_query}

    ANSWER:
    """

    # 4. Generate response from LLM
    try:
        completion = llm_model.generate_content(prompt)
        response_content = completion.text
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM communication error: {e}")

    return {"response": response_content, "sources": sources}

"""def query(user=Depends(authenticate), message: str = "Hello"):
    return "Implement this endpoint."   """