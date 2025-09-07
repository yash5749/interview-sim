# Interview Simulator

A comprehensive interview simulation platform that uses free open-source LLMs (via Ollama) to provide realistic interview experiences with AI-powered evaluation and feedback.

## 🚀 Features

- **Multiple Interview Types**: Technical and behavioral interview modes
- **Role-Specific Questions**: Tailored questions for Software Engineers, Product Managers, and Data Analysts
- **AI-Powered Evaluation**: Uses Ollama with Mistral model for intelligent answer assessment
- **Real-time Feedback**: Get instant scores and detailed feedback on your answers
- **Session Management**: Track your progress across multiple interview sessions
- **Performance Analytics**: View aggregate scores and improvement suggestions
- **Export Capabilities**: Download session data as JSON for further analysis

## 🏗️ Architecture

### Backend (FastAPI)
- **API Server**: RESTful API built with FastAPI
- **LLM Integration**: Ollama integration for answer evaluation
- **Data Storage**: JSON-based session storage
- **Question Bank**: Curated questions for different roles and interview types

### Frontend (Streamlit)
- **Interactive UI**: User-friendly web interface
- **Session Management**: Start, navigate, and complete interview sessions
- **Real-time Evaluation**: Submit answers and receive immediate feedback
- **Progress Tracking**: Navigate between questions and view session summaries

## 📋 Prerequisites

- Python 3.8 or higher
- Ollama installed and running locally
- Git (for cloning the repository)

### Manual Setup

#### 1. Install Ollama
Visit [Ollama.ai](https://ollama.ai) and install Ollama for your operating system.

#### 2. Pull the Mistral Model
```bash
ollama pull mistral
```

#### 3. Install Python Dependencies
```bash
python3 -m pip install -r requirements.txt
```

#### 4. Start Ollama
```bash
ollama serve
```

#### 5. Start the Backend API
```bash
cd backend
python3 -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

#### 6. Start the Frontend (in a new terminal)
```bash
cd frontend
python3 -m streamlit run app.py
```

The web interface will be available at `http://localhost:8501`

## 📖 Usage Guide

### Starting an Interview Session

1. **Open the Web Interface**: Navigate to `http://localhost:8501`
2. **Configure Session**:
   - Select your role (Software Engineer, Product Manager, Data Analyst)
   - Choose interview mode (Technical or Behavioral)
   - Set number of questions (1-8)
3. **Click "Start Interview"** to begin

### Answering Questions

1. **Read the Question**: Each question is displayed clearly with context
2. **Type Your Answer**: Use the text area to provide your response
3. **Submit for Evaluation**: Click "Submit Answer" to get AI feedback
4. **Review Feedback**: See scores for clarity, correctness, completeness, and overall performance
5. **Navigate**: Use Previous/Next buttons to move between questions

### Session Management

- **Skip Questions**: Use the "Skip" button to move to the next question
- **Retry Evaluation**: Click "Retry last submitted" to re-evaluate your answer
- **View Summary**: Click "Show final summary" to see aggregate performance
- **Export Data**: Download your session data as JSON for analysis

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
OLLAMA_API_URL=http://localhost:11434
OLLAMA_MODEL=mistral
```

### Customizing Questions

Edit `backend/question_bank.json` to add or modify questions:

```json
{
  "role_name": {
    "technical": [
      {
        "id": "unique-id",
        "text": "Your question here"
      }
    ],
    "behavioral": [
      {
        "id": "unique-id", 
        "text": "Your behavioral question here"
      }
    ]
  }
}
```

## 📊 API Endpoints

### Create Session
```http
POST /create_session
Content-Type: application/json

{
  "role": "Software Engineer",
  "mode": "technical",
  "n_questions": 5
}
```

### Submit Answer
```http
POST /answer
Content-Type: application/json

{
  "session_id": "sess-abc123",
  "question_id": "se-tech-1",
  "answer_text": "Your answer here"
}
```

### Get Session Summary
```http
GET /summary/{session_id}
```

## 🎯 Evaluation Criteria

The AI evaluates answers based on:

- **Clarity (0-10)**: How well-structured and understandable the answer is
- **Correctness (0-10)**: Technical accuracy and factual correctness
- **Completeness (0-10)**: Thoroughness and depth of the response
- **Overall (0-10)**: General impression and interview readiness

## 🔍 Troubleshooting

### Common Issues

1. **Ollama Connection Error**
   - Ensure Ollama is running: `ollama serve`
   - Check if Mistral model is installed: `ollama list`
   - Verify API URL in environment variables

2. **Frontend Can't Connect to Backend**
   - Ensure backend is running on port 8000
   - Check API_URL in frontend/app.py
   - Verify CORS settings in backend

3. **Empty or Invalid LLM Responses**
   - Check Ollama logs for errors
   - Try restarting Ollama service
   - Verify model is properly loaded

### Logs and Debugging

- Backend logs: Check terminal where uvicorn is running
- Ollama logs: Check `ollama logs` command
- Frontend logs: Check Streamlit interface for errors

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is open source and available under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the logs for error messages
3. Create an issue in the repository
4. Contact the development team

## 🔮 Future Enhancements

- [ ] User authentication and session persistence
- [ ] More interview roles and question types
- [ ] Video interview simulation
- [ ] Advanced analytics dashboard
- [ ] Integration with popular LLM providers
- [ ] Mobile-responsive design
- [ ] Multi-language support

---

**Happy Interviewing! 🎯**
