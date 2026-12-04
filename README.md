# Profile Card Studio

A form-based web application built with **Python (Flask)**. Users enter their name, bio and a photo, and the backend processes the request and returns a formatted **profile card** on a creative dashboard-style interface. Cards can be edited and deleted at any time.

This project demonstrates how data travels from the frontend (HTML form) to the backend (Python) through **POST requests**, and how the backend sends a formatted response back to the UI.

---

## Table of Contents

1. [Features](#features)
2. [Tech Stack](#tech-stack)
3. [Project Structure](#project-structure)
4. [How It Works](#how-it-works)
5. [Routes (API Endpoints)](#routes-api-endpoints)
6. [Installation and Setup](#installation-and-setup)
7. [How to Use](#how-to-use)
8. [Using Google Drive Photos](#using-google-drive-photos)
9. [Validation and Security](#validation-and-security)
10. [Limitations](#limitations)
11. [Future Improvements](#future-improvements)
12. [Troubleshooting](#troubleshooting)
13. [Author](#author)

---

## Features

- **Create profile cards** from a form with name, bio and photo.
- **Two ways to add a photo:** upload an image file, or paste an image URL.
- **Google Drive support:** Drive share links are automatically converted into direct image links so the photo displays correctly.
- **Edit cards:** change the name, bio or photo of an existing card.
- **Delete cards:** remove a card after a confirmation prompt.
- **Dashboard UI:** sidebar navigation, statistics cards, live card preview and a list of all generated cards.
- **Responsive design:** the layout adapts to phone screens (the sidebar becomes a top bar).
- **No database required:** cards are stored in memory, which keeps the project simple.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3, Flask |
| Frontend | HTML, CSS (embedded in the Flask templates) |
| Templating | Jinja2 (comes with Flask) |
| Storage | In-memory Python list, uploaded photos saved in the `uploads/` folder |

---

## Project Structure

```
profile-card-studio/
|-- app.py              # Main Flask application (routes, logic, HTML templates)
|-- requirements.txt    # Python dependencies (Flask)
|-- README.md           # Project documentation
|-- uploads/            # Created automatically; stores uploaded photos
```

The whole application lives in a single file, `app.py`, to keep it easy to read and run. It contains:

- **Helper functions** for image handling and card lookup
- **HTML templates** (dashboard page and edit page) stored as Python strings
- **Flask routes** that handle every request

---

## How It Works

### 1. The frontend sends data

The user fills the form on the dashboard. When **Generate Card** is clicked, the browser sends the form data to the server using an HTTP **POST** request. The form uses `enctype="multipart/form-data"` so that a photo file can be sent along with the text fields.

### 2. The backend processes the data

The Flask route `/add` receives the request and:

1. Reads `name` and `bio` from `request.form`.
2. Decides which image to use (see below).
3. Creates a card record with a unique ID and stores it in the `CARDS` list.
4. Redirects the user back to the dashboard.

### 3. Image handling logic

The function `get_image()` picks the image in this order:

1. **Uploaded file** (if a photo was selected and its extension is allowed). The file is saved to `uploads/` with a random unique name, and the card stores the URL `/uploads/<filename>`.
2. **Image URL** (if one was typed). The URL is passed through `normalize_image_url()`.
3. **Existing image** (when editing and both fields are empty), so the old photo is kept.

### 4. Google Drive link conversion

A normal Drive share link looks like:

```
https://drive.google.com/file/d/FILE_ID/view?usp=sharing
```

This is a web page, not an image, so it cannot be shown inside an `<img>` tag. The function `normalize_image_url()` extracts the `FILE_ID` and converts the link to:

```
https://drive.google.com/thumbnail?id=FILE_ID&sz=w800
```

which returns the actual picture.

### 5. The backend returns the formatted card

The dashboard route `/` renders the page with Jinja2. The latest card is shown in the preview panel, and all cards are listed with **Edit** and **Delete** buttons. The page also shows live statistics such as the number of cards generated and the latest name.

---

## Routes (API Endpoints)

| Method | Route | Purpose |
|--------|-------|---------|
| GET | `/` | Shows the dashboard with the form, preview card and card list |
| POST | `/add` | Receives form data and creates a new card |
| GET | `/edit/<card_id>` | Shows the edit form for one card |
| POST | `/edit/<card_id>` | Saves the changes to a card |
| POST | `/delete/<card_id>` | Deletes a card |
| GET | `/uploads/<name>` | Serves an uploaded photo |

---

## Installation and Setup

### Requirements

- Python 3.8 or higher ([python.org](https://www.python.org/downloads/)). During installation on Windows, tick **Add Python to PATH**.

### Steps

1. **Download or clone** the project and open the project folder in a terminal (on Windows, type `cmd` in the folder's address bar and press Enter).

2. **(Optional) Create a virtual environment:**
   ```
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```

3. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

4. **Run the app:**
   ```
   python app.py
   ```

5. **Open the app** in your browser:
   ```
   http://127.0.0.1:5000
   ```

6. Press `Ctrl + C` in the terminal to stop the server.

---

## How to Use

1. Enter your **name** and **bio**.
2. Add a photo, either by choosing a file under **Upload photo** or by pasting a link under **Image URL**.
3. Click **Generate Card**. The card appears in the preview panel and in the **All cards** list.
4. Click **Edit** next to a card to change its details. Leave the photo fields empty to keep the current photo.
5. Click **Delete** to remove a card (a confirmation is shown first).

---

## Using Google Drive Photos

1. Upload the photo to Google Drive.
2. Right-click the photo and choose **Share**.
3. Under **General access**, select **Anyone with the link**.
4. Click **Copy link** and paste it into the **Image URL** field.

If the file is private, Google blocks the image and it will not display.

---

## Validation and Security

- Only links starting with `http://` or `https://` are accepted as image URLs.
- Only image files with the extensions `png`, `jpg`, `jpeg`, `gif` and `webp` can be uploaded.
- Uploaded files are renamed with a random unique ID, so file names cannot overwrite each other or contain unsafe characters.
- Upload size is limited to **5 MB**.
- Jinja2 automatically escapes user-entered text, which protects against HTML injection.
- Image tags use `referrerpolicy="no-referrer"` so that external image hosts are less likely to block the request.

---

## Limitations

- Cards are stored in memory, so **they are cleared when the server restarts**.
- The app is designed to run locally with Flask's development server. It is not production-ready.
- It cannot be hosted on GitHub Pages, because GitHub Pages only serves static files and this app needs a running Python server.
- There are no user accounts, so every visitor sees the same cards.

---

## Future Improvements

- Store cards permanently using SQLite or a JSON file.
- Add user login so each person has their own cards.
- Add card themes, colors and social media links.
- Download a card as an image or PDF.
- Deploy the app on a platform that supports Python, such as Render or PythonAnywhere.

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `'python' is not recognized` | Install Python and tick **Add Python to PATH**, then reopen the terminal. |
| `'pip' is not recognized` | Use `python -m pip install -r requirements.txt`. |
| Photo does not appear | Make sure the URL is a direct image link, or the Drive file is shared with **Anyone with the link**. You can also upload the photo instead. |
| Port 5000 already in use | Close the other app using it, or change the last line of `app.py` to `app.run(debug=True, port=5001)`. |
| Cards disappeared | The server was restarted. Cards are stored in memory only. |

---

## Author

**Kamali R**
2nd-year CSE (AI & ML) student, VSB Engineering College

- GitHub: [kamali07official-jpg](https://github.com/kamali07official-jpg)
- LinkedIn: [Kamali Rathinamoorthi](https://www.linkedin.com/in/kamali-rathinamoorthi-040783440)
