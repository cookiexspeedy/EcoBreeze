
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(
    title="EcoBreeze Owner Panel",
    description="Private owner control panel for EcoBreeze",
    version="1.0.0"
)


@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>EcoBreeze Owner Panel</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {
                background: #101a16;
                color: white;
                font-family: Arial;
                padding: 25px;
            }
            .card {
                background: #1c2b24;
                padding: 20px;
                border-radius: 15px;
                margin-top: 20px;
            }
            button {
                padding: 12px 20px;
                border: 0;
                border-radius: 8px;
                background: #42c98b;
                color: #10251b;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <h1>🌿 EcoBreeze</h1>
        <h2>Private Owner Panel</h2>

        <div class="card">
            <h3>Bot Hosting</h3>
            <p>Status: Not deployed</p>
            <p>Bot: EcoBreeze</p>
            <button disabled>Start Bot</button>
            <button disabled>Restart Bot</button>
            <button disabled>Stop Bot</button>
            <p>Hosting controls will be connected later.</p>
        </div>

        <div class="card">
            <h3>System Information</h3>
            <p>Owner Panel: Online</p>
            <p>Hosting: Not connected</p>
        </div>
    </body>
    </html>
    """


@app.get("/health")
async def health():
    return {"status": "healthy"}
