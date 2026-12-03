import os
import re
import uuid

from flask import (Flask, abort, redirect, render_template_string, request,
                   send_from_directory, url_for)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB upload limit

UPLOAD_DIR = os.path.join(app.root_path, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
ALLOWED = {"png", "jpg", "jpeg", "gif", "webp"}

CARDS = []  # in-memory list (no database needed)


# ---------- helpers ----------
def normalize_image_url(url):
    """Google Drive share links -> direct image links. Only http(s) allowed."""
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        return ""
    if "drive.google.com" in url:
        m = re.search(r"/d/([\w-]+)", url) or re.search(r"[?&]id=([\w-]+)", url)
        if m:
            return f"https://drive.google.com/thumbnail?id={m.group(1)}&sz=w800"
    return url


def get_image(form, files, current=""):
    """Uploaded photo wins, then URL, otherwise keep the current image."""
    f = files.get("photo")
    if f and f.filename:
        ext = f.filename.rsplit(".", 1)[-1].lower()
        if ext in ALLOWED:
            name = f"{uuid.uuid4().hex}.{ext}"
            f.save(os.path.join(UPLOAD_DIR, name))
            return url_for("uploaded", name=name)
    url = form.get("image_url", "").strip()
    if url:
        return normalize_image_url(url)
    return current


def find_card(card_id):
    for c in CARDS:
        if c["id"] == card_id:
            return c
    abort(404)


# ---------- templates ----------
STYLE = """
<style>
  :root { --bg:#07070f; --panel:#12121e; --line:#25253a; --txt:#ecebff;
          --mute:#9a99b8; --a:#3ee8b5; --b:#8b7bff; --c:#ffc861; --red:#ff6b81; }
  * { box-sizing:border-box; margin:0; }
  body { font-family:system-ui,sans-serif; background:var(--bg); color:var(--txt);
         display:flex; min-height:100vh;
         background-image:radial-gradient(circle at 80% 0%, #1b1440 0, transparent 40%); }
  aside { width:220px; padding:24px 18px; border-right:1px solid var(--line); }
  .logo { font-weight:800; font-size:20px; background:linear-gradient(90deg,var(--a),var(--b));
          -webkit-background-clip:text; color:transparent; margin-bottom:28px; }
  aside a { display:block; padding:10px 12px; border-radius:10px; color:var(--mute);
            text-decoration:none; margin-bottom:6px; font-size:14px; }
  aside a.on { background:var(--panel); color:var(--txt); border:1px solid var(--line); }
  main { flex:1; padding:28px; max-width:1100px; }
  h1 { font-size:26px; margin-bottom:4px; }
  .sub { color:var(--mute); margin-bottom:22px; font-size:14px; }
  .stats { display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin-bottom:22px; }
  .panel { background:var(--panel); border:1px solid var(--line); border-radius:18px; padding:18px; }
  .stat b { font-size:28px; color:var(--c); display:block; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  .stat span { color:var(--mute); font-size:13px; }
  .grid { display:grid; grid-template-columns:1fr 1fr; gap:18px; }
  label { font-size:12px; color:var(--mute); letter-spacing:.08em; text-transform:uppercase; }
  input, textarea { width:100%; padding:11px; margin:6px 0 14px; border-radius:10px;
                    border:1px solid var(--line); background:var(--bg); color:var(--txt); font:inherit; }
  input[type=file] { padding:9px; }
  input:focus, textarea:focus { outline:2px solid var(--b); }
  .hint { color:var(--mute); font-size:12px; margin:-8px 0 14px; }
  .btn { display:inline-block; width:100%; padding:12px; border:0; border-radius:10px; font-weight:700;
         cursor:pointer; color:#04120d; background:linear-gradient(90deg,var(--a),var(--b));
         text-align:center; text-decoration:none; font-size:14px; }
  .btn.small { width:auto; padding:6px 12px; font-size:12px; }
  .btn.ghost { background:transparent; color:var(--txt); border:1px solid var(--line); }
  .btn.del { background:transparent; color:var(--red); border:1px solid var(--red); }
  .card { text-align:center; position:relative; overflow:hidden; }
  .card::before { content:""; position:absolute; inset:0 0 auto 0; height:70px;
                  background:linear-gradient(90deg,var(--a),var(--b),var(--c)); opacity:.35; }
  .card img, .ph { position:relative; width:104px; height:104px; border-radius:50%;
                   object-fit:cover; border:4px solid var(--panel); margin-top:20px; background:var(--line); }
  .card h2 { margin:12px 0 6px; }
  .card p { color:var(--mute); font-size:14px; line-height:1.5; }
  .tag { display:inline-block; margin-top:12px; padding:4px 12px; border-radius:99px;
         border:1px solid var(--a); color:var(--a); font-size:11px; letter-spacing:.08em; }
  .row { display:flex; gap:10px; align-items:center; padding:12px 0; border-top:1px solid var(--line); }
  .row img, .row .dot { width:40px; height:40px; border-radius:50%; object-fit:cover; background:var(--line); flex:none; }
  .row .info { flex:1; min-width:0; }
  .row small { color:var(--mute); display:block; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  .row form { display:inline; }
  h3 { font-size:15px; margin-bottom:10px; }
  @media (max-width:800px) {
    body { flex-direction:column; }
    aside { width:100%; display:flex; gap:8px; align-items:center; border-right:0;
            border-bottom:1px solid var(--line); padding:12px; overflow-x:auto; }
    .logo { margin:0 10px 0 0; white-space:nowrap; } aside a { margin:0; white-space:nowrap; }
    .grid { grid-template-columns:1fr; } main { padding:16px; }
    .row { flex-wrap:wrap; }
  }
</style>
"""

PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Profile Card Studio</title>
{{ style|safe }}
</head>
<body>
<aside>
  <div class="logo">CardStudio</div>
  <a class="on" href="/">Dashboard</a>
  <a href="#create">Create</a>
  <a href="#all">All cards</a>
</aside>
<main>
  <h1>Profile Card Studio</h1>
  <p class="sub">Fill the form, the Python backend processes the POST request and returns your card.</p>

  <div class="stats">
    <div class="panel stat"><b>{{ cards|length }}</b><span>Cards generated</span></div>
    <div class="panel stat"><b>{{ latest.name if latest else "-" }}</b><span>Latest name</span></div>
    <div class="panel stat"><b>POST</b><span>Request method</span></div>
  </div>

  <div class="grid">
    <form class="panel" id="create" method="POST" action="/add" enctype="multipart/form-data">
      <h3>Create card</h3>
      <label>Name</label>
      <input type="text" name="name" placeholder="Alex Johnson" required>
      <label>Bio</label>
      <textarea name="bio" rows="3" placeholder="A third-year student passionate about web development" required></textarea>
      <label>Upload photo</label>
      <input type="file" name="photo" accept="image/*">
      <label>or Image URL (Google Drive link also works)</label>
      <input type="url" name="image_url" placeholder="https://drive.google.com/file/d/.../view">
      <p class="hint">Drive file must be shared as "Anyone with the link".</p>
      <button class="btn" type="submit">Generate Card</button>
    </form>

    <div class="panel card">
      {% if latest and latest.image_url %}
        <img src="{{ latest.image_url }}" referrerpolicy="no-referrer" alt="photo">
      {% else %}<div class="ph" style="margin:20px auto 0"></div>{% endif %}
      <h2>{{ latest.name if latest else "Your name" }}</h2>
      <p>{{ latest.bio if latest else "Your bio will appear here after you generate a card." }}</p>
      <span class="tag">{{ "GENERATED" if latest else "PREVIEW" }}</span>
    </div>
  </div>

  <div class="panel" id="all" style="margin-top:18px">
    <h3>All cards</h3>
    {% for c in cards|reverse %}
      <div class="row">
        {% if c.image_url %}<img src="{{ c.image_url }}" referrerpolicy="no-referrer" alt="">{% else %}<div class="dot"></div>{% endif %}
        <div class="info">{{ c.name }}<small>{{ c.bio }}</small></div>
        <a class="btn small ghost" href="{{ url_for('edit', card_id=c.id) }}">Edit</a>
        <form method="POST" action="{{ url_for('delete', card_id=c.id) }}"
              onsubmit="return confirm('Delete this card?')">
          <button class="btn small del" type="submit">Delete</button>
        </form>
      </div>
    {% else %}
      <p class="sub">No cards yet.</p>
    {% endfor %}
  </div>
</main>
</body>
</html>
"""

EDIT = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Edit card</title>
{{ style|safe }}
</head>
<body>
<aside>
  <div class="logo">CardStudio</div>
  <a href="/">Dashboard</a>
  <a class="on" href="#">Edit card</a>
</aside>
<main>
  <h1>Edit card</h1>
  <p class="sub">Change the details. Leave the photo fields empty to keep the current photo.</p>
  <div class="grid">
    <form class="panel" method="POST" enctype="multipart/form-data">
      <label>Name</label>
      <input type="text" name="name" value="{{ card.name }}" required>
      <label>Bio</label>
      <textarea name="bio" rows="3" required>{{ card.bio }}</textarea>
      <label>Upload new photo</label>
      <input type="file" name="photo" accept="image/*">
      <label>or new Image URL (Google Drive link also works)</label>
      <input type="url" name="image_url" placeholder="https://drive.google.com/file/d/.../view">
      <button class="btn" type="submit">Save changes</button>
      <p style="margin-top:12px"><a class="btn ghost" href="/">Cancel</a></p>
    </form>
    <div class="panel card">
      {% if card.image_url %}
        <img src="{{ card.image_url }}" referrerpolicy="no-referrer" alt="photo">
      {% else %}<div class="ph" style="margin:20px auto 0"></div>{% endif %}
      <h2>{{ card.name }}</h2>
      <p>{{ card.bio }}</p>
      <span class="tag">CURRENT</span>
    </div>
  </div>
</main>
</body>
</html>
"""


# ---------- routes ----------
@app.route("/")
def index():
    latest = CARDS[-1] if CARDS else None
    return render_template_string(PAGE, style=STYLE, cards=CARDS, latest=latest)


@app.route("/add", methods=["POST"])
def add():
    name = request.form.get("name", "").strip()
    bio = request.form.get("bio", "").strip()
    if name and bio:
        CARDS.append({
            "id": uuid.uuid4().hex,
            "name": name,
            "bio": bio,
            "image_url": get_image(request.form, request.files),
        })
    return redirect(url_for("index"))


@app.route("/edit/<card_id>", methods=["GET", "POST"])
def edit(card_id):
    card = find_card(card_id)
    if request.method == "POST":
        card["name"] = request.form.get("name", "").strip() or card["name"]
        card["bio"] = request.form.get("bio", "").strip() or card["bio"]
        card["image_url"] = get_image(request.form, request.files, card["image_url"])
        return redirect(url_for("index"))
    return render_template_string(EDIT, style=STYLE, card=card)


@app.route("/delete/<card_id>", methods=["POST"])
def delete(card_id):
    card = find_card(card_id)
    CARDS.remove(card)
    return redirect(url_for("index"))


@app.route("/uploads/<name>")
def uploaded(name):
    return send_from_directory(UPLOAD_DIR, name)


if __name__ == "__main__":
    app.run(debug=True)
