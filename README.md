# Profile Card Studio

Flask dashboard app. Create, edit and delete profile cards (name, bio, photo).

- Photo: upload a file, or paste an image URL
- Google Drive share links are converted automatically (file must be shared as "Anyone with the link")
- Cards are kept in memory (no database); uploaded photos are saved in the `uploads/` folder

## Run
```
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000
