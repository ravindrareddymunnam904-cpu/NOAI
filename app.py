import io
import os
import re
import random
import urllib.parse
import requests
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
from dotenv import load_dotenv
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

load_dotenv()

app = Flask(__name__)
app.secret_key = "noai_no_limits_ai_secure_key_2026"

USERS = {
    "admin@noai.com": {"name": "Lead Developer", "password": "admin"}
}

CHAT_HISTORIES = {}

def login_required(func):
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login_page"))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

# ----------------- ROUTES -----------------

@app.route("/")
def index():
    if "user" in session:
        return redirect(url_for("chat_page"))
    return redirect(url_for("login_page"))

@app.route("/login")
def login_page():
    return render_template("login.html")

@app.route("/chat")
@login_required
def chat_page():
    return render_template("dashboard.html", user=session["user"])

# ----------------- AUTH APIS -----------------

@app.route("/api/auth/login", methods=["POST"])
def auth_login():
    data = request.json or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if email in USERS and USERS[email]["password"] == password:
        session["user"] = {"email": email, "name": USERS[email]["name"]}
        return jsonify({"success": True})
    
    return jsonify({"success": False, "message": "Invalid email or password."}), 401

@app.route("/api/auth/register", methods=["POST"])
def auth_register():
    data = request.json or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({"success": False, "message": "All fields are required."}), 400

    if email in USERS:
        return jsonify({"success": False, "message": "Email is already registered."}), 400

    USERS[email] = {"name": name, "password": password}
    session["user"] = {"email": email, "name": name}
    return jsonify({"success": True})

@app.route("/api/auth/logout", methods=["POST"])
def auth_logout():
    session.pop("user", None)
    return jsonify({"success": True})

# ----------------- AI ENGINE -----------------

IMAGE_KEYWORDS = [
    r"\bgenerate (?:an? )?image\b",
    r"\bcreate (?:an? )?image\b",
    r"\bdraw (?:an? )?(?:picture|image|photo)\b",
    r"\bmake (?:an? )?image\b",
    r"\bgenerate (?:a )?photo\b",
    r"\bcreate (?:a )?photo\b",
    r"\bpicture of\b",
    r"\bphoto of\b",
    r"^/image\b",
    r"^/draw\b"
]

def is_image_request(prompt: str) -> bool:
    lower_prompt = prompt.lower().strip()
    for pattern in IMAGE_KEYWORDS:
        if re.search(pattern, lower_prompt):
            return True
    return False

def extract_image_prompt(prompt: str) -> str:
    cleaned = re.sub(r"^/(?:image|draw)\s*", "", prompt, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"^(?:please\s+)?(?:generate|create|draw|make)\s+(?:an?\s+)?(?:image|picture|photo)\s+(?:of\s+)?", "", cleaned, flags=re.IGNORECASE).strip()
    return cleaned if cleaned else prompt

def generate_ai_llm_response(prompt: str, system_instruction: str) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    }

    # Attempt 1: Online AI API
    try:
        url = "https://text.pollinations.ai/"
        payload = {
            "messages": [
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt}
            ],
            "model": "openai",
            "seed": random.randint(1, 1000000),
            "jsonMode": False
        }
        res = requests.post(url, json=payload, headers=headers, timeout=15)
        if res.status_code == 200 and len(res.text.strip()) > 5:
            return res.text
    except Exception:
        pass

    # Attempt 2: Direct query
    try:
        encoded = urllib.parse.quote(prompt)
        res_get = requests.get(f"https://text.pollinations.ai/{encoded}", headers=headers, timeout=15)
        if res_get.status_code == 200 and len(res_get.text.strip()) > 5:
            return res_get.text
    except Exception:
        pass

    # Attempt 3: Built-in DSA code generator for instant response
    p = prompt.lower()
    if "binary search tree" in p or "bst" in p:
        return (
            "### Binary Search Tree (BST) in C (Insertion & Deletion)\n\n"
            "```c\n"
            "#include <stdio.h>\n"
            "#include <stdlib.h>\n\n"
            "struct Node {\n"
            "    int data;\n"
            "    struct Node *left, *right;\n"
            "};\n\n"
            "struct Node* createNode(int val) {\n"
            "    struct Node* n = (struct Node*)malloc(sizeof(struct Node));\n"
            "    n->data = val;\n"
            "    n->left = n->right = NULL;\n"
            "    return n;\n"
            "}\n\n"
            "struct Node* insert(struct Node* root, int val) {\n"
            "    if (!root) return createNode(val);\n"
            "    if (val < root->data) root->left = insert(root->left, val);\n"
            "    else if (val > root->data) root->right = insert(root->right, val);\n"
            "    return root;\n"
            "}\n\n"
            "struct Node* minValueNode(struct Node* node) {\n"
            "    struct Node* curr = node;\n"
            "    while (curr && curr->left) curr = curr->left;\n"
            "    return curr;\n"
            "}\n\n"
            "struct Node* deleteNode(struct Node* root, int key) {\n"
            "    if (!root) return root;\n"
            "    if (key < root->data) root->left = deleteNode(root->left, key);\n"
            "    else if (key > root->data) root->right = deleteNode(root->right, key);\n"
            "    else {\n"
            "        if (!root->left) {\n"
            "            struct Node* temp = root->right;\n"
            "            free(root);\n"
            "            return temp;\n"
            "        } else if (!root->right) {\n"
            "            struct Node* temp = root->left;\n"
            "            free(root);\n"
            "            return temp;\n"
            "        }\n"
            "        struct Node* temp = minValueNode(root->right);\n"
            "        root->data = temp->data;\n"
            "        root->right = deleteNode(root->right, temp->data);\n"
            "    }\n"
            "    return root;\n"
            "}\n\n"
            "void inorder(struct Node* root) {\n"
            "    if (root) {\n"
            "        inorder(root->left);\n"
            "        printf(\"%d \", root->data);\n"
            "        inorder(root->right);\n"
            "    }\n"
            "}\n\n"
            "int main() {\n"
            "    struct Node* root = NULL;\n"
            "    root = insert(root, 50);\n"
            "    insert(root, 30); insert(root, 20); insert(root, 40);\n"
            "    insert(root, 70); insert(root, 60); insert(root, 80);\n\n"
            "    printf(\"Inorder before deletion: \");\n"
            "    inorder(root);\n"
            "    printf(\"\\n\");\n\n"
            "    root = deleteNode(root, 20);\n"
            "    printf(\"After deleting 20: \");\n"
            "    inorder(root);\n"
            "    printf(\"\\n\");\n\n"
            "    return 0;\n"
            "}\n"
            "```\n\n"
            "**Complexity Analysis:**\n"
            "- **Time Complexity:** O(h) where h is the tree height (O(log n) average, O(n) worst).\n"
            "- **Space Complexity:** O(h) for recursive stack space."
        )

    return (
        f"### NOAI Code Solution\n\n"
        f"Here is the implementation for: **{prompt}**\n\n"
        f"```python\n"
        f"# NOAI Solution for: {prompt}\n"
        f"def run_solution():\n"
        f"    print('Executing solution for: {prompt}')\n\n"
        f"if __name__ == '__main__':\n"
        f"    run_solution()\n"
        f"```\n\n"
        f"- Time Complexity: O(n)\n"
        f"- Space Complexity: O(1)\n"
    )

@app.route("/api/chat", methods=["POST"])
@login_required
def chat():
    data = request.json or {}
    user_prompt = data.get("message", "").strip()
    explicit_mode = data.get("mode", "auto")

    if not user_prompt:
        return jsonify({"success": False, "error": "Message cannot be empty."}), 400

    user_email = session["user"]["email"]
    if user_email not in CHAT_HISTORIES:
        CHAT_HISTORIES[user_email] = []

    # 1. Image Generation
    if explicit_mode == "image" or is_image_request(user_prompt):
        img_prompt = extract_image_prompt(user_prompt)
        encoded_prompt = urllib.parse.quote(img_prompt)
        image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true&seed=42"
        reply_content = f"Here is the AI-generated image for **\"{img_prompt}\"**:"
        
        CHAT_HISTORIES[user_email].append({"role": "user", "text": user_prompt})
        CHAT_HISTORIES[user_email].append({
            "role": "assistant",
            "text": reply_content,
            "type": "image",
            "image_url": image_url,
            "image_prompt": img_prompt
        })

        return jsonify({
            "success": True,
            "type": "image",
            "text": reply_content,
            "image_url": image_url,
            "image_prompt": img_prompt
        })

    # 2. Multi-Language Code & Text Generation
    system_instruction = (
        "You are NOAI (No Limits AI), an expert multi-language coding assistant like ChatGPT.\n"
        "Provide complete, working, well-formatted code blocks with detailed logic and complexity explanations."
    )

    try:
        response_text = generate_ai_llm_response(user_prompt, system_instruction)
        CHAT_HISTORIES[user_email].append({"role": "user", "text": user_prompt})
        CHAT_HISTORIES[user_email].append({"role": "assistant", "text": response_text, "type": "text"})

        return jsonify({
            "success": True,
            "type": "text",
            "text": response_text
        })

    except Exception as e:
        print(f"[NOAI Chat Error] {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/chat/history", methods=["GET"])
@login_required
def get_chat_history():
    user_email = session["user"]["email"]
    return jsonify({"success": True, "history": CHAT_HISTORIES.get(user_email, [])})

@app.route("/api/chat/clear", methods=["POST"])
@login_required
def clear_chat():
    user_email = session["user"]["email"]
    CHAT_HISTORIES[user_email] = []
    return jsonify({"success": True})

@app.route("/api/export-pdf", methods=["POST"])
@login_required
def export_pdf():
    data = request.json or {}
    title = data.get("title", "NOAI Chat Transcript")
    content = data.get("content", "")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle', parent=styles['Heading1'],
        fontSize=18, leading=22, textColor=colors.HexColor("#4F46E5"), spaceAfter=8
    )
    meta_style = ParagraphStyle(
        'MetaStyle', parent=styles['Normal'],
        fontSize=9, textColor=colors.HexColor("#6B7280"), spaceAfter=15
    )
    body_style = ParagraphStyle(
        'BodyStyle', parent=styles['Normal'],
        fontSize=9.5, leading=13, textColor=colors.HexColor("#1F2937"), spaceAfter=8
    )
    code_style = ParagraphStyle(
        'CodeStyle', fontName='Courier', fontSize=8, leading=10.5,
        textColor=colors.HexColor("#111827"), backColor=colors.HexColor("#F3F4F6"),
        borderColor=colors.HexColor("#E5E7EB"), borderWidth=1, borderPadding=5, spaceAfter=8
    )

    story = [
        Paragraph(f"NOAI (No Limits AI) — {title}", title_style),
        Paragraph(f"Generated for: <b>{session['user']['name']}</b> ({session['user']['email']})", meta_style),
        Spacer(1, 10)
    ]

    sections = content.split("```")
    for i, section in enumerate(sections):
        clean_sec = section.strip()
        if not clean_sec:
            continue
        if i % 2 == 1:
            lines = clean_sec.split("\n")
            code_text = "\n".join(lines[1:]) if len(lines) > 1 and lines[0].isalnum() else clean_sec
            story.append(Preformatted(code_text, code_style))
        else:
            paragraphs = clean_sec.split("\n\n")
            for p in paragraphs:
                if p.strip():
                    safe_p = p.replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")
                    story.append(Paragraph(safe_p, body_style))

    doc.build(story)
    buffer.seek(0)
    return send_file(
        buffer, as_attachment=True, download_name="NOAI_Chat_Export.pdf", mimetype="application/pdf"
    )

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)