import os
import requests
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import HTMLResponse
from PIL import Image
from PIL.ExifTags import TAGS
import uvicorn

# অ্যাপ তৈরি
app = FastAPI()

# ওসিন্ট (OSINT) এর জন্য সোশ্যাল মিডিয়া লিস্ট
SOCIAL_SITES = {
    "Facebook": "https://www.facebook.com/{}",
    "Instagram": "https://www.instagram.com/{}",
    "GitHub": "https://github.com/{}",
    "TikTok": "https://www.tiktok.com/@{}",
    "Twitter": "https://twitter.com/{}"
}

# ব্রাউজার ইউজার এজেন্ট (যাতে ফেসবুক ব্লক না করে)
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36'
}

@app.get("/", response_class=HTMLResponse)
async def home():
    # এটি আপনার টুলের মূল ড্যাশবোর্ড (ইউজার ইন্টারফেস)
    return """
    <html>
        <head>
            <title>CTH Cyber Intelligence</title>
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
                body { font-family: 'Segoe UI', sans-serif; background: #0d1117; color: white; text-align: center; padding: 20px; }
                .container { background: #161b22; padding: 30px; border-radius: 15px; display: inline-block; border: 1px solid #30363d; box-shadow: 0 4px 10px rgba(0,0,0,0.5); }
                input { padding: 12px; margin: 10px; border-radius: 5px; border: 1px solid #30363d; background: #0d1117; color: white; width: 80%; }
                button { padding: 12px 25px; background: #238636; color: white; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; }
                button:hover { background: #2ea043; }
                h2 { color: #58a6ff; }
            </style>
        </head>
        <body>
            <div class="container">
                <h2>CTH Intel-Guard (Alpha)</h2>
                <p>Security Analysis & OSINT Tool</p>
                <form action="/analyze" method="post" enctype="multipart/form-data">
                    <input type="text" name="username" placeholder="Target Username (e.g. shimul123)" required><br>
                    <p style="font-size: 12px; color: #8b949e;">Upload a photo to check metadata</p>
                    <input type="file" name="file" required><br>
                    <button type="submit">Start Investigation</button>
                </form>
                <footer style="margin-top: 20px; font-size: 10px; color: #8b949e;">Developed by CTH - We Protect Bangladesh</footer>
            </div>
        </body>
    </html>
    """

@app.post("/analyze")
async def analyze_target(username: str = Form(...), file: UploadFile = File(...)):
    report = {
        "Target": username,
        "OSINT_Results": {},
        "Image_Analysis": "None",
        "Metadata": {}
    }

    # ১. ওসিন্ট সার্চ (বিনা এপিআই-তে আইডি খোঁজা)
    for site, url in SOCIAL_SITES.items():
        target_url = url.format(username)
        try:
            # টাইমআউট দিয়েছি যাতে সার্ভার হ্যাং না হয়
            res = requests.get(target_url, headers=HEADERS, timeout=5)
            if res.status_code == 200:
                report["OSINT_Results"][site] = f"ACTIVE: {target_url}"
            else:
                report["OSINT_Results"][site] = "Not Found"
        except:
            report["OSINT_Results"][site] = "Connection Error"

    # ২. মেটাডেটা অ্যানালাইসিস (ছবি আসল কি না দেখা)
    try:
        img = Image.open(file.file)
        exif = img._getexif()
        if exif:
            for tag, val in exif.items():
                tag_name = TAGS.get(tag, tag)
                report["Metadata"][str(tag_name)] = str(val)
            report["Image_Analysis"] = "Metadata Found. Possible Original Capture."
        else:
            report["Image_Analysis"] = "No Metadata. Image might be AI-generated, edited, or downloaded from social media."
    except:
        report["Image_Analysis"] = "Could not process image."

    return report

if __name__ == "__main__":
    # রেন্ডার সার্ভারের জন্য পোর্ট কনফিগারেশন
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
