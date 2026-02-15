# 🎬 Smart Movie Decider

An AI-powered movie discovery application that translates your natural language vibes into perfect movie recommendations. Built with **FastAPI**, **Next.js**, **Gemini AI**, and **TMDB**.

## ✨ Features

- **Natural Language Search**: Describe your mood, the occasion, or who you're watching with (e.g., *"90s sci-fi for a family night, something high rated and fun"*).
- **Personalized Suggestions**: Uses your local "Favorite" list to understand your taste and guide future AI recommendations.
- **Automatic Filtering**: Movies marked as "Seen" are automatically filtered out from search results.
- **Curator's Note**: AI-generated reasoning explaining precisely why each movie was picked for your specific query.
- **Premium UI**: Ultra-refined design with glassmorphism, micro-animations, YouTube trailers, cast info, and high-quality posters.

## 🛠️ Tech Stack

- **Frontend**: Next.js (App Router), Tailwind CSS, Lucide Icons.
- **Backend**: FastAPI (Python), SQLite.
- **AI/ML**: Google Gemini 2.5 Flash.
- **Data Source**: TMDB API (The Movie Database).

## 🚀 Getting Started

### Prerequisites

You will need the following API keys in a root `.env` file:

- `GEMINI_API_KEY`: Get it from [Google AI Studio](https://aistudio.google.com/).
- `TMDB_API_READ_ACCESS_TOKEN`: Get it from your [TMDB Account Settings](https://www.themoviedb.org/settings/api).

### Installation

1. **Clone the repository**:

   ```bash
   git clone <your-repo-url>
   cd smart-movie-decider-v1
   ```

2. **Backend Setup**:

   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   python main.py
   ```

   *The backend will run on `http://localhost:8000`.*

3. **Frontend Setup**:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

   *The frontend will run on `http://localhost:3000`.*

## 📂 Project Structure

```text
├── backend/
│   ├── database.py    # SQLite configuration and action storage
│   ├── main.py        # FastAPI routes and search logic
│   ├── services.py    # AI parsing, TMDB fetching, and reasoning
│   └── movies.db      # Local SQLite database file
├── frontend/
│   ├── src/app/
│   │   ├── page.tsx   # Main interactive UI
│   │   └── globals.css # Custom design system and animations
└── .env               # API Keys (Protected)
```

## 🌐 Deployment

### Deployment Strategy

Since this app uses a local SQLite database, it is currently optimized for local use. For a full production deployment (e.g., Vercel), we recommend the following:

1. **Database**: Migrate SQLite to a cloud provider like **Supabase** (PostgreSQL) to ensure your "Seen" and "Favorite" lists persist across devices.
2. **Frontend**: Deploy the `frontend` folder to **Vercel**. Connect the project to your GitHub repo, and it will auto-deploy on every push.
3. **Backend**: Deploy the `backend` folder to a service like **Render**, **Railway**, or **Railway**.
4. **Environment Variables**: Ensure you add your `GEMINI_API_KEY` and `TMDB_API_READ_ACCESS_TOKEN` to the environment variables section of your hosting provider.

## 🛡️ License

MIT License. Feel free to use and modify for your own movie nights!
