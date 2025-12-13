# Max - AI Assistant Web App

Max is a Django-based web application that serves as an intelligent AI assistant. It leverages Google's Gemini AI for conversational interactions and includes features for performing various actions like opening websites, playing songs on YouTube, searching the web, telling the time, and more. The app includes user authentication for personalized experiences.

## Features

- **Conversational AI**: Chat with Max using Google's Gemini AI for natural language responses.
- **Command-Based Actions**:
  - Open websites (e.g., "open youtube", "go to github.com")
  - Play songs on YouTube (e.g., "play [song name]")
  - Search the web (e.g., "search for [query]")
  - Tell the current time
  - Launch local apps (development mode only, e.g., calculator, notepad)
- **User Authentication**: Sign up, log in, and log out functionality.
- **Chat History**: Stores conversation history in the database.
- **Responsive UI**: Clean, user-friendly interface with static CSS styling.

## Requirements

- Python 3.8 or higher
- Django 4.x or higher
- Google Generative AI (Gemini) API key
- Other dependencies listed in `requirements.txt` (if present)

## Installation

1. **Clone the Repository**:

   ```bash
   git clone <repository-url>
   cd max
   ```

2. **Set Up Virtual Environment**:

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**:

   ```bash
   pip install django python-dotenv google-generativeai
   ```

   If you have a `requirements.txt` file, use:

   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables**:

   - Create a `.env` file in the project root.
   - Add your Google API key:
     ```
     GOOGLE_API_KEY=your_google_api_key_here
     ```
   - Note: Ensure `.env` is added to `.gitignore` to avoid committing sensitive data.

5. **Database Setup**:

   - Run migrations:
     ```bash
     python manage.py makemigrations
     python manage.py migrate
     ```
   - Create a superuser (optional, for admin access):
     ```bash
     python manage.py createsuperuser
     ```

6. **Django Settings**:
   - Ensure `max/settings.py` exists with appropriate configurations (e.g., database, installed apps, static files, etc.). If missing, create it based on Django's default settings.

## Usage

1. **Run the Development Server**:

   ```bash
   python manage.py runserver
   ```

   Access the app at `http://127.0.0.1:8000/`.

2. **Navigate the App**:

   - **Landing Page**: Introduction to Max.
   - **Sign Up/Login**: Create an account or log in.
   - **Home**: Main chat interface (requires login).
   - **About/Contact**: Static pages with information.

3. **Interacting with Max**:
   - Type messages in the chat box.
   - Use commands like "open youtube" or ask questions for AI responses.
   - Actions will be performed client-side where possible (e.g., opening URLs).

## Project Structure

- `max/`: Main Django project directory.
- `home/`: App for home page, chat functionality, and AI integration.
- `login/`: App for user authentication (signup, login, logout).
- `static/`: CSS files for styling.
- `templates/`: HTML templates for pages.
- `manage.py`: Django management script.

## Contributing

Contributions are welcome! Please fork the repository and submit a pull request with your changes.

## License

This project is licensed under the MIT License. See the LICENSE file for details.

## Notes

- Local app launching is intended for development/testing and may not work in production environments.
- Ensure your Google API key has the necessary permissions for Gemini AI.
- For production deployment, configure settings for security (e.g., DEBUG=False, secure database, etc.).
