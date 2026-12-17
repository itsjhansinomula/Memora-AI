
# 🧠 Memora-AI
### AI Customer Support Memory Agent

Memora-AI is an AI-powered customer support assistant that remembers previous customer interactions and provides personalized support using Hindsight Memory and Groq AI.

## 🚀 Features
- Remembers previous customer support issues.
- Retrieves relevant customer history.
- Provides personalized AI responses.
- Keeps customer memories isolated using unique tags.
- Suggests troubleshooting steps based on previous interactions.

## 🛠️ Technologies Used
- Python
- Streamlit
- Hindsight Memory
- Groq AI
- GitHub

## ⚙️ Installation

1. Clone this repository:
   `git clone YOUR_GITHUB_REPOSITORY_URL`

2. Install dependencies:
   `pip install streamlit hindsight-client groq python-dotenv`

3. Create a `.env` file in the project folder and add:

   ```
   HINDSIGHT_API_KEY=your_hindsight_api_key
   HINDSIGHT_BANK_ID=memora-support
   HINDSIGHT_BASE_URL=https://api.hindsight.ai
   GROQ_API_KEY=your_groq_api_key
   ```

4. Run the application:
   `py -m streamlit run app.py`

## 🧠 How Hindsight Memory Works

1. Customer submits a support issue.
2. Memora-AI stores the interaction in Hindsight.
3. When the customer returns, previous memories are retrieved.
4. Groq AI uses the retrieved history to generate a personalized response.
5. Unique customer tags help keep customer memories separate.

## 🎯 Project Goal

To improve customer support by providing continuity across multiple conversations instead of treating every request as a new issue.

## 👩‍💻 Built For
AI Agents That Learn Using Hindsight Hackathon
