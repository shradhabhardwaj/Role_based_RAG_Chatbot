# 🤖 FinSolve AI Assistant - Role-Based RAG Chatbot

A sophisticated **Role-Based Access Control (RBAC)** chatbot powered by **Retrieval-Augmented Generation (RAG)** that provides secure, contextual responses based on user roles and permissions.

---

## 🎯 Project Objective

**Role-Based RAG Chatbot** is an intelligent chatbot system that ensures **data security** and **role-based access control** across different organizational departments. Users receive tailored responses based on their assigned roles, with the system retrieving only the data they're authorized to access.

---

## ✨ Key Features

### 🔐 Role-Based Access Control
- **JWT-based Authentication** with secure session management
- **Six distinct user roles** with granular permissions
- **Dynamic data filtering** based on user credentials

### 🧠 Advanced RAG Pipeline
- **Vector-based document retrieval** using Qdrant
- **Context-aware response generation** with Google Gemini
- **Source attribution** for transparency and verification

### 🚀 Modern Tech Stack
- **FastAPI** backend with async support
- **Streamlit** frontend with real-time chat interface
- **Sentence Transformers** for semantic search
- **Role-based document chunking** and indexing

---

## 👥 Roles & Permissions

| Role | Access Level | Data Sources |
|------|-------------|--------------|
| **C-Level Executives** | 🔓 **Full Access** | All company data across departments |
| **Finance Team** | 💰 **Financial Data** | Reports, budgets, expenses, reimbursements |
| **Marketing Team** | 📊 **Campaign Data** | Performance metrics, customer feedback, sales data |
| **HR Team** | 👨‍💼 **Employee Data** | Attendance, payroll, performance reviews |
| **Engineering** | ⚙️ **Technical Data** | Architecture docs, dev processes, guidelines |
| **Employee Level** | 📋 **General Info** | Company policies, events, FAQs |

---

## 🛠 Tech Stack

### Backend
- **FastAPI** - High-performance API framework
- **Python 3.9+** - Core programming language
- **JWT (Jose)** - Secure authentication tokens
- **Qdrant** - Vector database for document retrieval

### AI/ML
- **Google Gemini (Gemini-1.5-flash)** - Large Language Model
- **Sentence Transformers** - Semantic embeddings (`all-MiniLM-L6-v2`)
- **LangChain** - Document processing and chunking

### Frontend
- **Streamlit** - Interactive web application
- **Session Management** - Persistent chat history

### Data Processing
- **PyPDF** - PDF document processing
- **Pandas** - CSV data handling
- **RecursiveCharacterTextSplitter** - Intelligent text chunking

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Qdrant server running locally
- Google AI API key

### Installation

Clone the repository:
git clone https://github.com/shradhabhardwaj/Role_based_RAG_Chatbot

cd Role_based_RAG_Chatbot

Create a virtual environment:
python -m venv venv

venv\Scripts\activate

Install dependencies:
pip install -r requirements.txt

### Environment Setup

Create a `.env` file in the project root.

GOOGLE_API_KEY=your_google_api_key_here
JWT_SECRET_KEY=your_jwt_secret_key_here
JWT_ALGORITHM=HS256

### Launch the Application

1. **Start Qdrant server** (follow Qdrant documentation)

2. **Ingest documents**:
   python app/injest.py

3. **Start the backend**:
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

4. **Launch the frontend**:
   streamlit run app/frontend.py


5. **Access the application**: Open `http://localhost:8501`

---

## 👤 Demo Users

| Username | Password       | Role         |
|----------|----------------|--------------|
| Tony     | password123    | Engineering  |
| Bruce    | securepass     | Marketing    |
| Sam      | financepass    | Finance      |
| Natasha  | hrpass123      | HR           |
| Peter    | pete123        | Engineering  |
| Sid      | sidpass123     | Marketing    |

---

## 📁 Project Structure
Role Based RAG Chatbot/

├── app/

│ ├── init.py

│ ├── frontend.py # Streamlit chat interface

│ ├── main.py # FastAPI backend

│ ├── injest.py # Document ingestion pipeline

│ └── requirements.txt # App-specific dependencies

├── resources/

│ └── data/

│ ├── finance/ # Financial documents

│ ├── marketing/ # Marketing materials

│ ├── hr/ # HR documents

│ ├── engineering/ # Technical documentation

│ └── general/ # General company info

├── requirements.txt # Project dependencies

├── .gitignore


---

## 🔌 API Endpoints

### Authentication
- `POST /login` - User authentication with basic auth
{
"access_token": "jwt_token",
"token_type": "bearer",
"role": "Finance"
}

text

### Chat
- `POST /chat` - Process chat queries (requires JWT token)
{
"query": "What was our Q4 revenue?"
}

text

**Response:**
{
"response": "Based on our financial reports...",
"sources": ["quarterly_report_q4_2024.md"]
}

text

---

## 🔧 Key Technical Features

### 1. **Secure Document Ingestion**
- The chatbot should authenticate users and assign them their roles.
- Intelligent document chunking with overlap
- Vector embeddings for semantic search

### 2. **Advanced RAG Pipeline**
- Role-based filtering at the vector database level
- Context-aware prompt engineering
- Source attribution for transparency

### 3. **Production-Ready Security**
- JWT token-based authentication
- Role-based access control (RBAC)
- Session management with auto-expiration

### 4. **Scalable Architecture**
- Async FastAPI backend
- Modular component design
- Vector database for fast retrieval

---

## 🚦 Usage Examples

### Finance Team Query
User: "What were our marketing expenses last quarter?"
Bot: "According to our Q4 2024 financial report, marketing expenses totaled $245,000..."
Sources: quarterly_financial_report.md

text

### Engineering Query
User: "What's our deployment process?"
Bot: "Our deployment follows a three-stage pipeline: development, staging, and production..."
Sources: engineering_master_doc.md


---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -m "Add new feature"`
4. Push to branch: `git push origin feature-name`
5. Submit a Pull Request

---




