import os
import requests
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import HTMLResponse
from PIL import Image
from PIL.ExifTags import TAGS
import uvicorn

app = FastAPI()

SOCIAL_SITES = {
    "Facebook": "https://www.facebook.com/{}",
    "Instagram": "https://www.instagram.com/{}",
    "GitHub": "https://github.com/{}",
    "TikTok": "https://www.tiktok.com/@{}",
    "Twitter": "https://twitter.com/{}"
}

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36'
}

# এটি একটি ফাংশন যা এইচটিএমএল ডিজাইনকে সুন্দর করে দেখাবে
def get_html_template(content: str):
    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>CTH Intel-Guard | Professional OSINT Tool</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body {{ background-color: #0d1117; color: #c9d1d9; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
            .card {{ background-color: #161b22; border: 1px solid #30363d; color: white; border-radius: 12px; }}
            .btn-primary {{ background-color: #238636; border: none; }}
            .btn-primary:hover {{ background-color: #2ea043; }}
            .status-found {{ color: #3fb950; font-weight: bold; }}
            .status-notfound {{ color: #f85149; }}
            .header-title {{ color: #58a6ff; font-weight: bold; border-bottom: 2px solid #58a6ff; padding-bottom: 10px; }}
            pre {{ background: #010409; padding: 15px; color: #79c0ff; border-radius: 8px; overflow-x: auto; }}
        </style>
    </head>
    <body>
        <div class="container py-5">
            <div class="row justify-content-center">
                <div class="col-md-8">
                    {content}
                </div>
            </div>
            <footer class="text-center mt-5 text-secondary">
                <small>Powered by <strong>CTH Cyber Team Help SHADOW JOKER</strong> | We Protect Bangladesh</small>
            </footer>
        </div>
    </body>
    </html>
    """

@app.get("/", response_class=HTMLResponse)
async def home():
    form_html = """
    <div class="card shadow-lg p-4">
        <div class="text-center">
            <h2 class="header-title mb-4">CTH INTEL-GUARD</h2>
            <p class="text-secondary">Professional OSINT & Metadata Forensic Tool</p>
        </div>
        <form action="/analyze" method="post" enctype="multipart/form-data">
            <div class="mb-3">
                <label class="form-label">Target Username</label>
                <input type="text" name="username" class="form-control bg-dark text-white border-secondary" placeholder="e.g. shadow123" required>
            </div>
            <div class="mb-3">
                <label class="form-label">Upload Evidence Photo</label>
                <input type="file" name="file" class="form-control bg-dark text-white border-secondary" required>
            </div>
            <div class="d-grid">
                <button type="submit" class="btn btn-primary btn-lg">Start Investigation</button>
            </div>
        </form>
    </div>
    """
    return get_html_template(form_html)

@app.post("/analyze", response_class=HTMLResponse)
async def analyze_target(username: str = Form(...), file: UploadFile = File(...)):
    # OSINT Search
    osint_html = "<h5>Social Media Discovery</h5><ul class='list-group mb-4'>"
    for site, url in SOCIAL_SITES.items():
        target_url = url.format(username)
        try:
            res = requests.get(target_url, headers=HEADERS, timeout=5)
            status = f"<span class='status-found'>Found</span> - <a href='{target_url}' target='_blank' class='text-info'>Visit Profile</a>" if res.status_code == 200 else "<span class='status-notfound'>Not Found</span>"
            osint_html += f"<li class='list-group-item bg-dark text-white border-secondary d-flex justify-content-between align-items-center'>{site} <span>{status}</span></li>"
        except:
            osint_html += f"<li class='list-group-item bg-dark text-white border-secondary d-flex justify-content-between align-items-center'>{site} <span class='text-warning'>Error</span></li>"
    osint_html += "</ul>"

    # Metadata Analysis
    meta_info = ""
    try:
        img = Image.open(file.file)
        exif = img._getexif()
        if exif:
            meta_info = "<h5>Exif Metadata (Found)</h5><table class='table table-dark table-striped small'><tbody>"
            for tag, val in exif.items():
                tag_name = TAGS.get(tag, tag)
                meta_info += f"<tr><td>{tag_name}</td><td>{val}</td></tr>"
            meta_info += "</tbody></table>"
        else:
            meta_info = "<div class='alert alert-warning'>No Metadata Found. The image might be AI generated or stripped.</div>"
    except:
        meta_info = "<div class='alert alert-danger'>Could not process the image file.</div>"

    result_content = f"""
    <div class="card p-4 shadow-lg">
        <h3 class="text-info mb-3">Investigation Report: @{username}</h3>
        <hr class="border-secondary">
        {osint_html}
        {meta_info}
        <div class="mt-3 text-center">
            <a href="/" class="btn btn-outline-light">Analyze Another</a>
        </div>
    </div>
    """
    return get_html_template(result_content)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
