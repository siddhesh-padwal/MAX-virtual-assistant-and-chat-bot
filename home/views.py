from django.shortcuts import render
from django.contrib.auth.decorators import login_required

# home/views.py
import os
import json
import re
import datetime
import webbrowser     # used only as a server-side helper for local testing (not for production)
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .models import Chat
from dotenv import load_dotenv

load_dotenv()


# Google Generative AI (Gemini)
try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except Exception:
    GENAI_AVAILABLE = False

if GENAI_AVAILABLE:
    genai_api_key = os.getenv("GOOGLE_API_KEY")
    if genai_api_key:
        genai.configure(api_key=genai_api_key)
    else:
        GENAI_AVAILABLE = False

def landing_page(request):
    return render(request, "landing.html")

@login_required
def home_page(request):
    return render(request, "home.html")
def about_page(request):
    return render(request, "about.html")
def contact_page(request):
    return render(request, "contact.html")

def _is_open_website(text):
    # Examples: "open youtube", "open facebook.com", "go to github"
    m = re.search(r"\b(open|go to|visit|load)\b\s*(https?://\S+|\S+\.\S+|\w+)", text, re.I)
    if m:
        target = m.group(2)
        if not target.startswith("http"):
            # if looks like domain, add https
            if "." in target:
                target = "https://" + target
            else:
                # simple service names -> search
                target = "https://www.google.com/search?q=" + target
        return target
    # also support explicit "open youtube", "open google"
    if re.search(r"\byoutube\b", text, re.I):
        return "https://www.youtube.com"
    if re.search(r"\bgoogle\b", text, re.I):
        return "https://www.google.com"
    return None


def _is_play_song(text):
    # examples: "play [song]" or "play song [name]" -> use YouTube search URL
    m = re.search(r"\bplay\b\s+(?:the\s+)?(?:song\s+)?(.+)", text, re.I)
    if m:
        query = m.group(1).strip()
        query_safe = re.sub(r"\s+", "+", query)
        url = f"https://www.youtube.com/results?search_query={query_safe}"
        return url, query
    return None


def _is_search(text):
    # explicit search command
    m = re.search(r"\b(search for|search|find)\b\s+(.+)", text, re.I)
    if m:
        q = m.group(2).strip()
        url = "https://www.google.com/search?q=" + re.sub(r"\s+", "+", q)
        return url, q
    return None


def _is_time_request(text):
    if re.search(r"\b(time|what time)\b", text, re.I):
        now = datetime.datetime.now().strftime("%I:%M %p, %d %b %Y")
        return now
    return None


def _is_launch_app(text):
    # NOTE: launching local apps from a web app is unsafe on production.
    # Here we detect simple requests; we'll respond with instructions or a custom URL if possible.
    m = re.search(r"\b(open|launch|start)\b\s+(calculator|notepad|chrome|vscode|vs code|spotify|spotify app)\b", text, re.I)
    if m:
        app = m.group(2).lower()
        return app
    return None


@csrf_exempt
def chat_api(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request method"}, status=400)

    data = {}
    user_message = ""

    # Try to parse JSON from body
    if request.content_type == "application/json":
        try:
            data = json.loads(request.body.decode("utf-8"))
            user_message = (data.get("message") or "").strip()
        except Exception as e:
            return JsonResponse({"error": f"Invalid JSON: {str(e)}"}, status=400)
    else:
        # Fallback: try form data
        user_message = (request.POST.get("message") or "").strip()

    if not user_message:
        return JsonResponse({"error": "Empty message"}, status=400)

    user = request.user if request.user.is_authenticated else None

    # 1) Command parsing (local)
    # Priority: explicit commands -> open website, play song, search, time, launch app
    action = None
    reply_text = None

    # open website
    url = _is_open_website(user_message)
    if url:
        reply_text = f"Opening {url} for you."
        action = {"type": "open_url", "value": url}

    # play song
    if not action:
        ps = _is_play_song(user_message)
        if ps:
            url, query = ps
            reply_text = f"Playing results for '{query}' on YouTube."
            action = {"type": "open_url", "value": url}

    # search
    if not action:
        s = _is_search(user_message)
        if s:
            url, q = s
            reply_text = f"Searching for '{q}'."
            action = {"type": "open_url", "value": url}

    # time
    if not action:
        t = _is_time_request(user_message)
        if t:
            reply_text = f"The current time is {t}."
            action = {"type": "none", "value": None}

    # launch app (local)
    if not action:
        app = _is_launch_app(user_message)
        if app:
            # server-side attempt (only makes sense during local dev)
            # production: instead instruct user how to open app or provide custom protocol handler.
            try:
                if os.name == "nt":
                    # Windows - naive mapping
                    if app in ("notepad", "notepad++"):
                        os.startfile("notepad.exe")
                        reply_text = f"Launched {app} on server (local dev)."
                        action = {"type": "none", "value": None}
                    elif app in ("calculator",):
                        os.system("start calc")
                        reply_text = f"Launched {app} on server (local dev)."
                        action = {"type": "none", "value": None}
                    elif app in ("vscode", "vs code"):
                        os.system("code .")
                        reply_text = f"Attempting to launch VS Code (server)."
                        action = {"type": "none", "value": None}
                    else:
                        reply_text = f"I can't launch {app} from the web server. If you're local, use a desktop helper."
                        action = {"type": "none", "value": None}
                else:
                    reply_text = f"I can't launch {app} from this server environment."
                    action = {"type": "none", "value": None}
            except Exception as e:
                reply_text = f"Failed to launch {app}: {e}"
                action = {"type": "none", "value": None}

    # 2) If no local action detected, ask Gemini (LLM) for a conversational reply
    if not action:
        if GENAI_AVAILABLE:
            try:
                model = genai.GenerativeModel("gemini-2.0-flash")
                response = model.generate_content(f"You are Max, an ai assitant that answer user with precision and detects mood based on text and handels human emmotions and compliments .\n\nUser: {user_message}")
                bot_reply = response.text.strip()
                reply_text = bot_reply
                action = {"type": "none", "value": None}
            except Exception as e:
                error_str = str(e)
                # Check for API quota/rate limit errors
                if any(keyword in error_str for keyword in ["quota", "rate limit", "429", "resource exhausted", "RESOURCE_EXHAUSTED"]):
                    reply_text = "Sorry, try other function this is not available currently."
                else:
                    reply_text = f"Sorry, Gemini request failed: {error_str}"
                action = {"type": "none", "value": None}
        else:
            # fallback simple reply
            reply_text = "I can't access the conversation API right now. Try a simple command like 'open youtube' or 'play song name'."
            action = {"type": "none", "value": None}

    # 3) Save chat to DB
    try:
        Chat.objects.create(user=user, message=user_message, response=reply_text)
    except Exception:
        # ignore DB errors in dev
        pass

    # 4) Return structured result
    return JsonResponse({
        "response": reply_text,
        "action": action,
    })
