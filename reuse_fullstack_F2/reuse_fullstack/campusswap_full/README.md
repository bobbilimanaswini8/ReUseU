# CampusSwap — Full Stack Setup Guide
**Python Flask + MySQL Backend | White & Navy Formal Theme**

---

## Project Structure

```
campusswap_full/
├── run.bat              ← Windows: double-click to start
├── run.sh               ← Mac/Linux: run in terminal
├── index.html           ← Entry point
│
├── backend/
│   ├── app.py           ← Flask app entry point
│   ├── config.py        ← MySQL credentials & settings
│   ├── db.py            ← Database connection & table creation
│   ├── requirements.txt ← Python packages
│   └── routes/
│       ├── auth.py      ← Login / logout / session
│       ├── items.py     ← Add, edit, browse, notify-sold
│       └── admin.py     ← Admin: manage all items, notifications, users
│
└── frontend/
    ├── css/
    │   ├── style.css        ← Design system (navy & white theme)
    │   └── components.css   ← Item cards, modals, badges
    ├── js/
    │   ├── api.js           ← All API calls in one place
    │   └── items.js         ← Item card renderer
    └── pages/
        ├── login.html       ← Student & Admin login
        ├── choice.html      ← Buy or Sell selection
        ├── sell.html        ← List & manage your items
        ├── buy.html         ← Browse & contact sellers
        └── admin.html       ← Full admin panel
```

---

## Prerequisites

| Tool | Minimum Version | Download |
|------|----------------|---------|
| Python | 3.9+ | https://python.org/downloads |
| MySQL | 8.0+ | https://dev.mysql.com/downloads/mysql/ |
| pip | (comes with Python) | — |

---

## Step 1 — Configure MySQL Credentials

Open `backend/config.py` and update:

```python
MYSQL_HOST     = "localhost"
MYSQL_PORT     = 3306
MYSQL_USER     = "root"          # your MySQL username
MYSQL_PASSWORD = "root"          # your MySQL password
MYSQL_DB       = "campusswap"    # database name (auto-created)
```

> **Note:** The database and all tables are created automatically when you start the server.

---

## Step 2 — Start the Backend

### Windows
```
Double-click  run.bat
```

### Mac / Linux
```bash
chmod +x run.sh
./run.sh
```

### Manually (any OS)
```bash
cd backend
pip install -r requirements.txt
python app.py
```

You should see:
```
✅  Database 'campusswap' ready.
✅  CampusSwap backend running at http://localhost:5000
```

---

## Step 3 — Open the Frontend

Open your browser and go to:
```
frontend/pages/login.html
```

Or open `index.html` in the root folder — it will redirect automatically.

> **Important:** Open the file directly in your browser (file:// is fine).
> The frontend calls the Flask API at `http://localhost:5000`.

---

## Login Credentials

| Role | Username | Password |
|------|----------|----------|
| Student | Any alphanumeric Roll No. (e.g. `CS2024001`) | Same as Roll No. |
| Admin | `admin` | `admin123` |

---

## API Endpoints Reference

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/student-login` | Student login |
| POST | `/api/auth/admin-login` | Admin login |
| POST | `/api/auth/logout` | Logout |
| GET | `/api/auth/me` | Get current session |

### Items (Student)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/items/` | Browse available items |
| GET | `/api/items/mine` | My listed items |
| POST | `/api/items/` | Add new listing |
| PUT | `/api/items/<id>` | Edit listing (owner only) |
| POST | `/api/items/<id>/notify-sold` | Notify admin of sale |
| GET | `/api/items/stats` | Marketplace stats |

### Admin
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/admin/summary` | Dashboard stats |
| GET | `/api/admin/items` | All listings |
| PUT | `/api/admin/items/<id>` | Edit any item |
| DELETE | `/api/admin/items/<id>` | Delete any item |
| GET | `/api/admin/notifications` | All sold notifications |
| POST | `/api/admin/notifications/<id>/resolve` | Confirm or reject sale |
| GET | `/api/admin/users` | All registered users |

---

## Changing Admin Password

In `backend/config.py`:
```python
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "your_new_password"
```

---

## Troubleshooting

**"Can't connect to MySQL"**
- Make sure MySQL is running
- Check credentials in `config.py`
- Try `mysql -u root -p` in terminal to verify connection

**"Module not found"**
- Run `pip install -r requirements.txt` manually inside `backend/`

**"CORS error" in browser console**
- Make sure Flask is running on port 5000
- Open the HTML files directly (not via another server on a different port)

**Port 5000 already in use**
- Change port in `app.py`: `app.run(debug=True, port=5001)`
- Update `API_BASE` in `frontend/js/api.js` to match
