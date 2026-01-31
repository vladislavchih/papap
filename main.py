import os
import sqlite3
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

app = FastAPI()

# Определяем путь к БД в зависимости от окружения
if os.path.exists("/data"):  # На Amvera
    DB_PATH = "/data/miniapp.db"
else:  # Локально
    os.makedirs("data", exist_ok=True)
    DB_PATH = "data/miniapp.db"

print(f"Использую базу данных: {DB_PATH}")

# Разрешаем CORS для любых запросов
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Создаем папку static если её нет
static_dir = "static"
os.makedirs(static_dir, exist_ok=True)

# Создаем index.html если его нет
index_html_path = os.path.join(static_dir, "index.html")
if not os.path.exists(index_html_path):
    print("Создаю index.html...")
    html_content = '''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Telegram Mini App</title>
    <script src="https://telegram.org/js/telegram-web-app.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        h1 { color: #333; margin-bottom: 20px; text-align: center; }
        .user-info {
            background: #f5f5f5;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
        }
        .message-form { margin-bottom: 30px; }
        textarea {
            width: 100%;
            padding: 15px;
            border: 2px solid #ddd;
            border-radius: 10px;
            resize: vertical;
            min-height: 100px;
            font-size: 16px;
            margin-bottom: 15px;
        }
        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 30px;
            border-radius: 10px;
            font-size: 16px;
            cursor: pointer;
            width: 100%;
            transition: transform 0.2s;
            margin: 5px 0;
        }
        button:hover { transform: translateY(-2px); }
        button:disabled { opacity: 0.5; cursor: not-allowed; }
        .stats {
            background: #e8f4fd;
            padding: 20px;
            border-radius: 10px;
            margin-top: 20px;
        }
        .loader { display: none; text-align: center; margin: 20px 0; }
        .success {
            background: #d4edda;
            color: #155724;
            padding: 15px;
            border-radius: 10px;
            margin: 15px 0;
            display: none;
        }
        .error {
            background: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 10px;
            margin: 15px 0;
            display: none;
        }
        .debug {
            background: #f0f0f0;
            padding: 10px;
            border-radius: 5px;
            margin-top: 10px;
            font-size: 12px;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📱 Telegram Mini App (Локальная версия)</h1>
        
        <div class="user-info">
            <p><strong>ID пользователя:</strong> <span id="userId">123456</span></p>
            <p><strong>Имя пользователя:</strong> <span id="username">test_user</span></p>
            <p><strong>Статус:</strong> <span id="status" style="color: green;">✅ Локальный режим</span></p>
        </div>
        
        <div class="message-form">
            <h3>Отправить сообщение:</h3>
            <textarea id="messageInput" placeholder="Введите ваше сообщение..."></textarea>
            <button onclick="sendMessage()" id="sendButton">📤 Отправить сообщение</button>
        </div>
        
        <div class="loader" id="loader">
            <p>Отправка...</p>
        </div>
        
        <div class="success" id="successMessage">
            Сообщение успешно отправлено!
        </div>
        
        <div class="error" id="errorMessage">
            Произошла ошибка
        </div>
        
        <div class="stats">
            <h3>📊 Ваша статистика:</h3>
            <p>Отправлено сообщений: <span id="messageCount">0</span></p>
            <button onclick="loadStats()" id="statsButton">🔄 Обновить статистику</button>
            <button onclick="checkBackend()" id="debugButton">🔍 Проверить бэкенд</button>
        </div>
        
        <div class="debug">
            <p><strong>Отладка:</strong> <span id="debugInfo">Готов к работе</span></p>
        </div>
    </div>

    <script>
        let userId = 123456;
        let username = 'test_user';
        
        async function sendMessage() {
            const message = document.getElementById('messageInput').value.trim();
            
            if (!message) {
                showError('Введите сообщение');
                return;
            }
            
            showLoader();
            hideMessages();
            disableButtons(true);
            
            try {
                const response = await fetch('/api/send_message', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        user_id: userId,
                        username: username,
                        message: message
                    })
                });
                
                const data = await response.json();
                updateDebug(`Ответ: ${JSON.stringify(data)}`);
                
                if (response.ok) {
                    showSuccess('Сообщение сохранено!');
                    document.getElementById('messageInput').value = '';
                    if (data.message_count !== undefined) {
                        document.getElementById('messageCount').textContent = data.message_count;
                    }
                } else {
                    showError(data.detail || 'Ошибка при отправке');
                }
            } catch (error) {
                console.error('Error:', error);
                updateDebug(`Ошибка: ${error.message}`);
                showError('Ошибка сети');
            } finally {
                hideLoader();
                disableButtons(false);
            }
        }
        
        async function loadStats() {
            disableButtons(true);
            updateDebug('Загрузка статистики...');
            
            try {
                const response = await fetch(`/api/stats/${userId}`);
                const data = await response.json();
                updateDebug(`Статистика: ${JSON.stringify(data)}`);
                
                if (data.message_count !== undefined) {
                    document.getElementById('messageCount').textContent = data.message_count;
                }
            } catch (error) {
                console.error('Ошибка:', error);
                updateDebug(`Ошибка статистики: ${error.message}`);
            } finally {
                disableButtons(false);
            }
        }
        
        async function checkBackend() {
            updateDebug('Проверка бэкенда...');
            try {
                const response = await fetch('/api/health');
                const data = await response.json();
                updateDebug(`Бэкенд: ${JSON.stringify(data)}`);
                alert(`Бэкенд работает!\\nПуть к БД: ${data.db_path}`);
            } catch (error) {
                updateDebug(`Бэкенд недоступен: ${error.message}`);
            }
        }
        
        // Вспомогательные функции
        function showLoader() {
            document.getElementById('loader').style.display = 'block';
        }
        
        function hideLoader() {
            document.getElementById('loader').style.display = 'none';
        }
        
        function showSuccess(message) {
            const el = document.getElementById('successMessage');
            el.textContent = message;
            el.style.display = 'block';
            setTimeout(() => el.style.display = 'none', 3000);
        }
        
        function showError(message) {
            const el = document.getElementById('errorMessage');
            el.textContent = message;
            el.style.display = 'block';
            setTimeout(() => el.style.display = 'none', 5000);
        }
        
        function hideMessages() {
            document.getElementById('successMessage').style.display = 'none';
            document.getElementById('errorMessage').style.display = 'none';
        }
        
        function disableButtons(disabled) {
            document.getElementById('sendButton').disabled = disabled;
            document.getElementById('statsButton').disabled = disabled;
            document.getElementById('debugButton').disabled = disabled;
        }
        
        function updateDebug(message) {
            document.getElementById('debugInfo').textContent = message;
        }
        
        // Загружаем статистику при старте
        window.onload = function() {
            updateDebug('Приложение загружено');
            loadStats();
        };
    </script>
</body>
</html>'''
    
    with open(index_html_path, "w", encoding="utf-8") as f:
        f.write(html_content)

# Раздаем статические файлы
app.mount("/static", StaticFiles(directory=static_dir), name="static")

def init_db():
    """Инициализация базы данных"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE,
                username TEXT,
                message_count INTEGER DEFAULT 0
            )
        ''')
        conn.commit()
        conn.close()
        print(f"✅ База данных инициализирована: {DB_PATH}")
    except Exception as e:
        print(f"❌ Ошибка при инициализации БД: {e}")

# Инициализируем БД сразу
init_db()

class MessageRequest(BaseModel):
    user_id: int
    username: str
    message: str

# Главная страница - отдаем index.html
@app.get("/")
async def read_root():
    return FileResponse(index_html_path)

@app.get("/api/health")
def health_check():
    return {
        "status": "Backend is running", 
        "db_path": DB_PATH,
        "db_exists": os.path.exists(DB_PATH),
        "static_files": os.listdir(static_dir) if os.path.exists(static_dir) else []
    }

@app.post("/api/send_message")
async def send_message(data: MessageRequest):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE user_id = ?", (data.user_id,))
        user = cursor.fetchone()
        
        if user:
            cursor.execute(
                "UPDATE users SET message_count = message_count + 1 WHERE user_id = ?",
                (data.user_id,)
            )
        else:
            cursor.execute(
                "INSERT INTO users (user_id, username, message_count) VALUES (?, ?, 1)",
                (data.user_id, data.username)
            )
        
        conn.commit()
        cursor.execute("SELECT message_count FROM users WHERE user_id = ?", (data.user_id,))
        count = cursor.fetchone()[0]
        conn.close()
        
        return {
            "status": "success",
            "message": f"Сообщение от {data.username} сохранено",
            "message_count": count
        }
    except Exception as e:
        print(f"Ошибка при сохранении сообщения: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats/{user_id}")
def get_stats(user_id: int):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT username, message_count FROM users WHERE user_id = ?",
            (user_id,)
        )
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                "username": result[0],
                "message_count": result[1]
            }
        else:
            return {"message_count": 0}
    except Exception as e:
        print(f"Ошибка при получении статистики: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/debug")
def debug_info():
    """Информация для отладки"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        count = cursor.fetchone()[0]
        cursor.execute("SELECT user_id, username, message_count FROM users LIMIT 5")
        users = cursor.fetchall()
        conn.close()
        
        return {
            "status": "ok",
            "db_path": DB_PATH,
            "db_exists": os.path.exists(DB_PATH),
            "total_users": count,
            "users": users,
            "working_dir": os.getcwd(),
            "files": os.listdir("."),
            "static_dir": static_dir,
            "static_files": os.listdir(static_dir) if os.path.exists(static_dir) else []
        }
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    print("=" * 50)
    print("Запуск Telegram Mini App")
    print(f"Текущая директория: {os.getcwd()}")
    print(f"Путь к БД: {DB_PATH}")
    print(f"Статическая папка: {static_dir}")
    print("=" * 50)
    print("Откройте в браузере: http://localhost:8000")
    print("=" * 50)
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
