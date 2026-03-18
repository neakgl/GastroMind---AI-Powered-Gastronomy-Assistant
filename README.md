# GastroMind - AI Powered Gastronomy Assistant

**Video Demo:** []

## Overview

GastroMind is an intelligent web application designed to generate personalized dinner menus based on natural language user prompts. Unlike traditional recipe apps or food ordering sites that rely on static keyword filtering or simple categorization, GastroMind utilizes a **Weighted Scoring Algorithm** and **Natural Language Processing (NLP)** techniques to understand user intent, analyze constraints, and apply culinary rules.

The project is specifically built around the logic of **Turkish Cuisine**, handling its unique gastronomic rules (e.g., pairing specific kebabs with specific drinks) and linguistic complexities (e.g., handling synonyms and negations). The application provides a seamless, single-page-application (SPA) experience where users can generate menus, view detailed reasoning for AI selections, and save their favorite combinations.

## Distinctiveness and Complexity

This project satisfies the distinctiveness and complexity requirements of the CS50W Capstone course in several significant ways. It deviates entirely from the standard "e-commerce" or "social network" paradigms by functioning as a **Decision Support System**.

### 1. Distinctiveness
Most web applications are CRUD (Create, Read, Update, Delete) centric. While GastroMind includes CRUD operations (saving and deleting menus), its core value proposition is **algorithmic decision making**.
* **Not an E-commerce Site:** Users are not browsing a catalog to buy items. They input abstract desires (e.g., *"I want something spicy but no meat"*), and the system *constructs* a result for them.
* **Not a Social Network:** The focus is on the interaction between the user and the "AI Chef," not between users.
* **Algorithmic Core:** The distinctiveness lies in the `views.py` logic which acts as an expert system. It interprets natural language, resolves conflicts (e.g., user wants "Kebab" but is "Vegetarian"), and applies domain-specific knowledge stored in the database.

### 2. Complexity
The project involves complexity on both the back-end (Django) and front-end (JavaScript), exceeding the complexity of previous course projects.

#### Back-end Complexity (Django & Python)
* **Natural Language Processing (NLP):** The system does not just search for substrings. It tokenizes the user input, filters out stop-words, and crucially, handles **negations**. If a user types *"soğan istemiyorum"* (I don't want onions), the system detects the negation suffix or keyword and adds it to a "forbidden" list rather than a "search" list.
* **Dynamic Synonym Expansion:** To mimic human understanding, the system queries a `Synonym` model. If a user searches for *"Glutensiz"* (Gluten-free), the backend automatically expands the query to include related terms like *"Çölyak"* or *"Unsuz"*, ensuring comprehensive search results.
* **Weighted Scoring Engine:** The heart of the application is a scoring algorithm. Candidate food items are not returned randomly; they are ranked based on:
    1.  **Direct Match:** Using Regex `\b` boundaries to match whole words (preventing "et" from matching inside "lezz**et**li") (+1000 points).
    2.  **Gastronomy Rules:** Checking the `GastronomyRule` model to pair side dishes with main courses (e.g., matching "Fish" with "Arugula Salad" adds +100 points).
    3.  **Cuisine Consistency:** Ensuring the menu is thematically consistent (e.g., Turkish main course gets bonus points with Turkish desserts).
* **API Architecture:** The backend exposes JSON API endpoints (`/api/generate`, `/api/save`, `/api/delete`) rather than just rendering HTML templates, allowing for a decoupled front-end experience.

#### Front-end Complexity (JavaScript)
* **Asynchronous Operations:** The application relies heavily on `fetch` with `async/await`. Menu generation, saving, and deleting happen without page reloads.
* **Dynamic DOM Manipulation:** The interface is built dynamically. When data returns from the API, JavaScript iterates through the JSON response to construct Bootstrap cards, badges, and lists programmatically.
* **Error Handling & UX:** The frontend implements robust error handling. It distinguishes between authentication errors (401), server errors (500), and logic errors. It manages UI states by showing loading spinners ("The Chef is thinking...") and providing immediate feedback (alerts, button state changes) to the user.

## File Contents

* **`finalproject/`**:
    * `settings.py`: Configured to include the `gastromind` app.
    * `urls.py`: Includes paths for the main app.
* **`gastromind/`**: The main application directory.
    * **`models.py`**: Contains four distinct models:
        * `FoodItem`: The core data entity with attributes for flavor profiles and cuisine.
        * `GastronomyRule`: Stores logic for food pairing (e.g., Key: "Burger", Pair: "Fries").
        * `Synonym`: Stores linguistic relationships for the NLP engine.
        * `SavedMenu`: Links a `User` to a JSON-serialized version of a generated menu.
    * **`views.py`**: The brain of the application. It contains the complex `menuyu_olustur` algorithm, API endpoints, and authentication views (login/register).
    * **`urls.py`**: Defines API routes (`api/generate`, `api/save`, `api/delete/<id>`) and page routes.
    * **`templates/gastromind/`**:
        * `layout.html`: Base template with responsive Navbar and Bootstrap CDN.
        * `index.html`: The main dashboard. Contains the JavaScript logic for sending prompts to the AI and rendering the results.
        * `saved_menus.html`: Displays user history. Contains JavaScript logic for deleting menus with animation.
        * `login.html` & `register.html`: User authentication forms.
* **`seed.py`**: A custom Python script designed to populate the database with initial Turkish cuisine data, synonyms, and gastronomy rules. This is essential for the AI to function out-of-the-box.
* **`requirements.txt`**: Lists dependencies (`Django`).

## How to Run

1.  **Install Dependencies:**
    Navigate to the project's root directory and install the required Python packages.
    ```bash
    pip install -r requirements.txt
    ```

2.  **Apply Migrations:**
    Initialize the database schema for the application.
    ```bash
    python manage.py makemigrations
    python manage.py migrate
    ```

3.  **Populate the Database (Crucial Step):**
    The AI algorithm requires data (Food Items, Synonyms, and Rules) to function correctly. Since the database starts empty, **you must run the seed script** to load the initial Turkish cuisine dataset. Without this step, the application will not generate any menus.
    ```bash
    python seed.py
    ```

4.  **Create a Superuser (Optional):**
    If you want to access the Django Admin interface to manage foods or rules manually:
    ```bash
    python manage.py createsuperuser
    ```

5.  **Run the Server:**
    Start the Django development server.
    ```bash
    python manage.py runserver
    ```

6.  **Usage:**
    * Access the application at `http://127.0.0.1:8000`.
    * **Register** for a new account or **Log In**.
    * Enter a prompt in the search box
    * Click **"Menüyü Oluştur"** to see the AI's recommendations.
    * Click **"Bu Menüyü Kaydet"** to save the result to your profile.

## Additional Information

* **Mobile Responsiveness:** The application utilizes the **Bootstrap 5** grid system. Menu cards display in a 3-column layout on desktop and stack vertically on mobile devices. The navigation bar is collapsible.
* **Turkish Language Support:** The NLP engine is tuned for Turkish grammar (suffix handling) and cultural context, but the code structure allows for adaptation to other languages.
