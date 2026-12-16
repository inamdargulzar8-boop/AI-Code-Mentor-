"""
AI Code Mentor
Run with: streamlit run app.py

Required packages:
    pip install streamlit groq

Set your Groq API key before starting:
    Windows PowerShell:
        $env:GROQ_API_KEY="your_new_groq_api_key"
    macOS/Linux:
        export GROQ_API_KEY="your_new_groq_api_key"

Optional:
    GROQ_MODEL=openai/gpt-oss-120b (optional)

IMPORTANT:
This prototype runs code locally using your operating system's Python,
GCC/G++, Java and Node.js tools. subprocess timeouts are included, but
this is NOT a secure sandbox. Only run code you trust.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import sqlite3
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional
import base64

import streamlit as st
import streamlit.components.v1 as components
from groq import Groq
from dotenv import load_dotenv

load_dotenv(
    dotenv_path=Path(__file__).resolve().parent / ".env",
    override=True
)

ASSET_DIR = Path(__file__).parent / "assets"

def get_sticker(filename):
    image_path = ASSET_DIR / filename
    if image_path.exists():
        return base64.b64encode(
            image_path.read_bytes()
        ).decode()
    return ""

# --------------------------- APP CONFIGURATION ---------------------------

st.set_page_config(
    page_title="AI Code Mentor",
    page_icon="🤖",
    layout="wide",
)

# --------------------------- VISUAL THEME ---------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    :root {
        --bg: #080d1b;
        --panel: #111a2d;
        --panel2: #17243b;
        --line: rgba(148, 163, 184, .18);
        --text: #eef3ff;
        --muted: #9eacc4;
        --cyan: #67e8f9;
        --violet: #a78bfa;
        --pink: #f0abfc;
    }
    html { scroll-behavior: smooth; }
    .stApp {
        background:
          radial-gradient(ellipse at 8% 2%, rgba(124, 92, 230, .19), transparent 34%),
          radial-gradient(ellipse at 94% 12%, rgba(34, 211, 238, .12), transparent 30%),
          radial-gradient(ellipse at 55% 100%, rgba(139, 92, 246, .08), transparent 40%),
          linear-gradient(145deg, #080d1b 0%, #10172a 52%, #090f1e 100%);
        color: var(--text);
        font-family: 'DM Sans', sans-serif;
    }
    [data-testid="stHeader"] { background: rgba(8,13,27,.78); }
    [data-testid="stToolbar"] { right: 1rem; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #151d35 0%, #10172a 58%, #0d1425 100%);
        border-right: 1px solid rgba(167,139,250,.20);
    }
    [data-testid="stSidebar"] > div { padding-top: 1.5rem; }
    [data-testid="stSidebar"] * { font-family: 'DM Sans', sans-serif; }
    [data-testid="stSidebar"] h1 {
        color: #f5f3ff; font-weight: 800; letter-spacing: -.04em;
        font-size: 1.45rem;
    }
    h1, h2, h3 {
        color: #f4f6ff !important; font-family: 'DM Sans', sans-serif !important;
        letter-spacing: -.035em;
    }
    h2 { font-weight: 800 !important; }
    p, label, .stMarkdown, .stCaption { color: #d5def5; }
    [data-testid="stCaptionContainer"] p { color: var(--muted) !important; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: var(--line) !important; border-radius: 18px !important;
        background: rgba(17,26,45,.38);
    }
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    .stTextArea textarea {
        background: rgba(19,29,50,.94) !important;
        color: #f4f6ff !important;
        border: 1px solid rgba(167,139,250,.28) !important;
        border-radius: 13px !important;
        transition: border-color .22s ease, box-shadow .22s ease, transform .22s ease;
    }
    div[data-baseweb="select"] > div:hover,
    div[data-baseweb="input"] > div:hover,
    .stTextArea textarea:hover {
        border-color: rgba(103,232,249,.65) !important;
        box-shadow: 0 0 0 3px rgba(103,232,249,.07) !important;
    }
    div[data-baseweb="select"] > div:focus-within,
    div[data-baseweb="input"] > div:focus-within,
    .stTextArea textarea:focus {
        border-color: var(--cyan) !important;
        box-shadow: 0 0 0 3px rgba(103,232,249,.12), 0 0 22px rgba(103,232,249,.08) !important;
    }
    .stTextArea textarea, .stCode, pre, code {
        font-family: 'JetBrains Mono', monospace !important;
    }
    .stTextArea textarea { line-height: 1.65; }
    .stButton > button {
        border-radius: 13px; border: 1px solid rgba(103,232,249,.30);
        background: linear-gradient(110deg, #6655c8 0%, #765fd2 48%, #267e9a 100%);
        color: #fff; font-weight: 700; min-height: 2.75rem;
        letter-spacing: .01em;
        transition: transform .22s ease, box-shadow .22s ease, border-color .22s ease, filter .22s ease;
        box-shadow: 0 7px 22px rgba(76, 82, 174, .20);
    }
    .stButton > button:hover {
        border-color: var(--cyan); color: white; transform: translateY(-2px);
        filter: brightness(1.10);
        box-shadow: 0 10px 28px rgba(103,232,249,.17), 0 0 18px rgba(167,139,250,.12);
    }
    .stButton > button:active { transform: translateY(0) scale(.99); }
    div[role="radiogroup"] { gap: .55rem; }
    div[role="radiogroup"] label {
        background: linear-gradient(145deg, rgba(167,139,250,.10), rgba(34,211,238,.045));
        border: 1px solid rgba(148,163,184,.20); padding: .62rem .9rem;
        border-radius: 13px; margin-right: .25rem;
        transition: border-color .2s ease, background .2s ease, transform .2s ease, box-shadow .2s ease;
    }
    div[role="radiogroup"] label:hover {
        border-color: rgba(103,232,249,.62); transform: translateY(-2px);
        box-shadow: 0 7px 20px rgba(103,232,249,.08);
    }
    div[role="radiogroup"] label:has(input:checked) {
        border-color: rgba(103,232,249,.72);
        background: linear-gradient(120deg, rgba(124,92,230,.23), rgba(34,211,238,.12));
        box-shadow: inset 0 0 0 1px rgba(103,232,249,.10), 0 5px 18px rgba(103,232,249,.07);
    }
    [data-testid="stTabs"] [data-baseweb="tab-list"] {
    gap: 12px;
    border: 1px solid rgba(139, 92, 246, .22);
    background: linear-gradient(120deg, #111a30, #17243b);
    padding: 10px;
    border-radius: 16px;
}

[data-testid="stTabs"] button[role="tab"] {
    border-radius: 12px;
    padding: 12px 19px;
    color: #b8c5df;
    font-weight: 750;
    background: rgba(255,255,255,.035);
    border: 1px solid rgba(148,163,184,.12);
    transition: all .25s ease;
}

[data-testid="stTabs"] button[role="tab"]:hover {
    color: #67e8f9;
    background: rgba(103,232,249,.10);
    transform: translateY(-2px);
}

[data-testid="stTabs"] button[aria-selected="true"] {
    color: #ffffff !important;
    background: linear-gradient(110deg, #6655c8, #267e9a) !important;
    border: 1px solid rgba(103,232,249,.55);
    box-shadow: 0 5px 18px rgba(103,232,249,.16);
}
    [data-testid="stTabs"] button[role="tab"] {
        border-radius: 11px 11px 7px 7px; font-weight: 750;
        padding: .72rem 1rem; color: #aebbd2;
        transition: background .2s ease, color .2s ease, transform .2s ease;
    }
    [data-testid="stTabs"] button[role="tab"]:hover {
        color: #fff; background: rgba(167,139,250,.12); transform: translateY(-1px);
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
        color: var(--cyan) !important;
        background: linear-gradient(180deg, rgba(167,139,250,.16), rgba(34,211,238,.06));
        border-bottom: 2px solid var(--pink) !important;
    }
    [data-testid="stAlert"] { border-radius: 14px; border: 1px solid rgba(148,163,184,.16); }
    [data-testid="stExpander"] {
        border: 1px solid rgba(148,163,184,.17); border-radius: 14px;
        background: rgba(17,26,45,.45);
    }
    /* Premium code preview editor */
.stCodeBlock,
[data-testid="stCode"] {
    border: 1px solid rgba(139, 120, 255, .35) !important;
    border-radius: 16px !important;
    background: linear-gradient(
        135deg,
        #171b38 0%,
        #17283f 55%,
        #142d3b 100%
    ) !important;
    box-shadow:
        0 8px 28px rgba(0, 0, 0, .20),
        0 0 18px rgba(103, 232, 249, .07);
    overflow: hidden;
}

.stCodeBlock pre,
[data-testid="stCode"] pre {
    background: transparent !important;
    line-height: 1.75 !important;
}

.stCodeBlock code,
[data-testid="stCode"] code {
    background: transparent !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: .92rem !important;
}

.stCodeBlock:hover,
[data-testid="stCode"]:hover {
    border-color: rgba(103, 232, 249, .55) !important;
}
    hr { border-color: var(--line) !important; }

    /* Premium developer sidebar */
    .sidebar-brand {
        position: relative; overflow: hidden; padding: 1rem .9rem;
        border: 1px solid rgba(167,139,250,.25); border-radius: 17px;
        background: linear-gradient(135deg, rgba(124,92,230,.19), rgba(34,211,238,.07));
        box-shadow: 0 10px 28px rgba(0,0,0,.16); margin-bottom: .8rem;
    }
    .sidebar-brand:after {
        content: "{ }"; position: absolute; right: .55rem; top: .1rem;
        font: 800 3.8rem 'JetBrains Mono', monospace; color: rgba(167,139,250,.10);
        transform: rotate(-10deg); pointer-events: none;
    }
    .sidebar-brand-title { color: #f5f3ff; font-size: 1.18rem; font-weight: 800; letter-spacing: -.04em; }
    .sidebar-brand-sub { color: #9eacc4; font-size: .76rem; margin-top: .25rem; }
    .sidebar-eyebrow {
        color: #7dd3fc; font: 700 .67rem 'JetBrains Mono', monospace;
        letter-spacing: .13em; margin: 1.1rem 0 .55rem;
    }
    .sidebar-tool {
        display: flex; align-items: center; gap: .65rem; padding: .58rem .65rem;
        margin: .28rem 0; border: 1px solid transparent; border-radius: 11px;
        color: #d7e1f5; background: rgba(255,255,255,.025);
        transition: all .2s ease; font-size: .86rem;
    }
    .sidebar-tool:hover {
        transform: translateX(4px); border-color: rgba(103,232,249,.32);
        background: rgba(103,232,249,.07); box-shadow: 0 5px 16px rgba(34,211,238,.06);
    }
    .tool-icon {
        display: inline-flex; align-items: center; justify-content: center;
        width: 27px; height: 27px; border-radius: 8px;
        color: #c4b5fd; background: rgba(167,139,250,.13); font-size: .9rem;
    }
    .stack-pills { display: flex; flex-wrap: wrap; gap: .38rem; }
    .stack-pill {
        border: 1px solid rgba(103,232,249,.20); border-radius: 99px;
        padding: .28rem .55rem; color: #b9eaf2; background: rgba(34,211,238,.06);
        font-size: .69rem; font-family: 'JetBrains Mono', monospace;
    }
    .model-card {
        padding: .7rem .75rem; border-radius: 12px; margin-top: .7rem;
        border: 1px solid rgba(167,139,250,.20); background: rgba(167,139,250,.07);
    }
    .model-label { color: #a78bfa; font: 700 .64rem 'JetBrains Mono', monospace; letter-spacing: .12em; }
    .model-name { color: #e5e7ff; font-size: .78rem; margin-top: .25rem; overflow-wrap: anywhere; }

    /* Hero banner */
    .mentor-hero {
        position: relative; isolation: isolate; overflow: hidden;
        display: flex; align-items: center; min-height: 205px;
        padding: 2rem 2.25rem; border: 1px solid rgba(167,139,250,.30);
        border-radius: 23px;
        background:
          radial-gradient(ellipse at 83% 48%, rgba(34,211,238,.16), transparent 28%),
          radial-gradient(ellipse at 12% 100%, rgba(139,92,246,.22), transparent 42%),
          linear-gradient(115deg, #151d37 0%, #17243b 55%, #102638 100%);
        box-shadow: 0 18px 48px rgba(0,0,0,.24), inset 0 1px 0 rgba(255,255,255,.035);
        margin: .2rem 0 1.35rem; transition: transform .3s ease, border-color .3s ease, box-shadow .3s ease;
    }
    .mentor-hero:hover {
        transform: translateY(-3px); border-color: rgba(103,232,249,.58);
        box-shadow: 0 22px 54px rgba(62,74,155,.23), 0 0 26px rgba(34,211,238,.07);
    }
    .mentor-hero:before {
        content: ""; position: absolute; z-index: -1; inset: 0;
        background: linear-gradient(110deg, transparent 20%, rgba(255,255,255,.055) 48%, transparent 72%);
        transform: translateX(-110%); animation: heroSweep 8s ease-in-out infinite;
    }
    .mentor-hero:after {
        content: "</>"; position: absolute; right: 12.5rem; top: .2rem;
        color: rgba(173,190,255,.075); font: 800 6.3rem 'JetBrains Mono', monospace;
        transform: rotate(-9deg); pointer-events: none;
    }
    .mentor-hero h1 {
        margin: 0 0 .5rem; font-size: clamp(2rem, 3.4vw, 2.8rem);
        letter-spacing: -.055em; font-weight: 800;
    }
    .mentor-hero h1 span { color: #67e8f9 !important; }
    .mentor-hero p { margin: 0; color: #c0cce0; font-size: .98rem; max-width: 600px; line-height: 1.7; }
    .mentor-hero .hero-kicker {
        color: #8ce6ed; font: 700 .68rem 'JetBrains Mono', monospace;
        letter-spacing: .15em; margin-bottom: .8rem;
    }
    .hero-art {
        position: absolute; right: 1.9rem; top: 50%;
        transform: translateY(-50%); width: 145px; height: 155px;
        opacity: .98; filter: drop-shadow(0 8px 24px rgba(103,232,249,.18));
        animation: coderFloat 4.8s ease-in-out infinite;
        transform-origin: center;
    }
    .hero-copy { position: relative; z-index: 1; max-width: 72%; }
    .section-chip {
        display: inline-flex; align-items: center; gap: .45rem;
        padding: .34rem .75rem; border-radius: 99px;
        background: linear-gradient(100deg, rgba(125,211,199,.10), rgba(167,139,250,.12));
        color: #b5f2ed; border: 1px solid rgba(125,211,199,.24);
        font: 700 .68rem 'JetBrains Mono', monospace; letter-spacing: .04em;
        box-shadow: 0 4px 16px rgba(34,211,238,.06);
    }
    .workspace-intro { color: #aebbd2; margin: .55rem 0 1.15rem; }
    .section-heading-note {
        color: #aab8d0; font-size: .9rem; margin-top: -.25rem; margin-bottom: 1rem;
    }
    @keyframes heroSweep {
        0%, 66% { transform: translateX(-110%); }
        100% { transform: translateX(110%); }
    }
    @keyframes coderFloat {
        0%, 100% { transform: translateY(-50%); }
        50% { transform: translateY(calc(-50% - 8px)); }
    }
    @media (max-width: 700px) {
        .hero-art { opacity: .24; right: .3rem; width: 120px; }
        .hero-copy { max-width: 100%; }
        .mentor-hero { padding: 1.35rem; min-height: 180px; }
        .mentor-hero:after { right: 2rem; }
        div[role="radiogroup"] label { padding: .45rem .55rem; }
    }
    @media (prefers-reduced-motion: reduce) {
        *, *:before, *:after { scroll-behavior: auto !important; animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
    }
    .sidebar-brain-sticker {
    display: block;
    width: 65px;
    height: 65px;
    object-fit: contain;
    margin-top: 8px;
    filter: drop-shadow(0 0 10px rgba(103,232,249,.25));
    transition: transform .3s ease;
}

.sidebar-brain-sticker:hover {
    transform: scale(1.12) rotate(-5deg);
}
.feature-sticker {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-left: 18px;
    vertical-align: middle;
}

.feature-sticker img {
    width: 100px;
    height: 100px;
    object-fit: contain;
    filter: drop-shadow(0 0 12px rgba(103, 232, 249, .25));
    transition: transform .3s ease;
}

.feature-sticker img:hover {
    transform: scale(1.12);
}
/* Developer section headings */
h3 {
    color: #e5eaff !important;
    font-size: 1.55rem !important;
    font-weight: 800 !important;
    text-shadow: 0 0 18px rgba(103,232,249,.12);
}

/* Feature stickers */
.feature-sticker {
    display: flex;
    justify-content: center;
    align-items: center;
    margin: 8px 0 16px;
}

.feature-sticker img {
    width: 90px;
    height: 90px;
    object-fit: contain;
    filter: drop-shadow(0 0 13px rgba(167,139,250,.30));
    transition: transform .3s ease;
}

.feature-sticker img:hover {
    transform: translateY(-5px) scale(1.08);
}
/* Dropdown menu */
[data-baseweb="popover"] {
    background: #151f36 !important;
    border: 1px solid rgba(103,232,249,.35) !important;
    border-radius: 13px !important;
    box-shadow: 0 12px 35px rgba(0,0,0,.45) !important;
}

[data-baseweb="popover"] ul {
    background: #151f36 !important;
}

[data-baseweb="popover"] li {
    background: #151f36 !important;
    color: #dce7ff !important;
    font-family: 'JetBrains Mono', monospace !important;
    transition: background .2s ease;
}

[data-baseweb="popover"] li:hover {
    background: rgba(103,232,249,.13) !important;
    color: #67e8f9 !important;
}

[data-baseweb="popover"] li[aria-selected="true"] {
    background: linear-gradient(100deg, rgba(124,92,230,.35), rgba(34,211,238,.18)) !important;
    color: #ffffff !important;
}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="mentor-hero">
      <div class="hero-copy">
        <div class="hero-kicker">CREATIVE TECHNOLOGY · AI-POWERED DEVELOPMENT</div>
        <h1>AI Code Mentor <span>/</span></h1>
        <p>From first idea to finished solution — design, develop and debug with an intelligent coding companion.</p>
      </div>
      <img
    class="hero-art"
    src="data:image/png;base64,{get_sticker('ai_robot.png')}"
    alt="AI Code Mentor Robot"
/>
    </div>
    """,
    unsafe_allow_html=True,
)

TECHNOLOGY_GROUPS = {
    "Programming": ["Python", "C", "C++", "Java", "C#", "PHP", "Go", "Ruby", "Rust", "Kotlin"],
    "Web Development": ["HTML", "CSS", "JavaScript", "TypeScript", "React"],
    "Database": ["SQL (SQLite)", "MySQL", "PostgreSQL", "MongoDB (NoSQL)", "Redis"],
    "Data Science & AI": ["R", "Julia", "MATLAB"],
    "Other": ["JSON", "XML", "YAML", "Bash", "PowerShell"],
}
SUPPORTED_LANGUAGES = [item for group in TECHNOLOGY_GROUPS.values() for item in group]
MODEL_NAME = "openai/gpt-oss-120b"
EXECUTION_TIMEOUT_SECONDS = 10
COMPILATION_TIMEOUT_SECONDS = 20


# --------------------------- API CONFIGURATION ---------------------------

def get_api_key() -> Optional[str]:
    """Read the API key from environment variables or Streamlit secrets."""
    key = os.getenv("GROQ_API_KEY")
    if key:
        return key.strip()

    try:
        key = st.secrets.get("GROQ_API_KEY", "")
        return key.strip() if key else None
    except Exception:
        return None


def get_groq_client() -> Groq:
    """Create a Groq client only when an API key is configured."""
    api_key = get_api_key()
    if not api_key:
        raise RuntimeError(
            "Groq API key not found. Set GROQ_API_KEY as an environment "
            "variable or add it to .streamlit/secrets.toml."
        )
    return Groq(api_key=api_key)


def ask_ai(system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
    """Send a request to Groq and return the assistant response."""
    client = get_groq_client()
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
    )
    answer = response.choices[0].message.content
    if not answer:
        raise RuntimeError("The AI returned an empty response.")
    return answer.strip()


# --------------------------- AI FEATURES ---------------------------

def clean_code(response: str) -> str:
    """Extract code from a Markdown code block without deleting valid code lines."""
    text = response.strip()
    match = re.search(r"```(?:[a-zA-Z0-9_+#.-]+)?\s*\n(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return re.sub(r"^```|```$", "", text, flags=re.MULTILINE).strip()


def generate_code(problem: str, language: str, level: str = "Beginner") -> str:
    technology_guidance = {
        "Python": "Return a complete Python 3 program. Use input() for interactive input.",
        "C": "Return a complete standard C program with headers and main().",
        "C++": "Return a complete standard C++ program with headers and main().",
        "Java": "Return a complete Java class with a valid main method; prefer class Main.",
        "JavaScript": "Return runnable Node.js JavaScript. For stdin, read with fs.readFileSync(0, 'utf8').",
        "HTML": "Return a complete standalone HTML5 document. Include CSS/JavaScript inside it when needed.",
        "CSS": "Return valid CSS only. If markup is necessary, briefly state the expected HTML selectors in comments.",
        "TypeScript": "Return TypeScript source and mention required compile/runtime assumptions in code comments.",
        "React": "Return a complete React component. Include imports and clearly identify any required files/dependencies in comments.",
        "SQL (SQLite)": "Return SQLite-compatible SQL. Include CREATE TABLE and INSERT statements when needed, followed by the requested query.",
        "MySQL": "Return MySQL-compatible SQL. Do not use SQLite-only syntax.",
        "PostgreSQL": "Return PostgreSQL-compatible SQL. Do not use SQLite-only syntax.",
        "MongoDB (NoSQL)": "Return MongoDB shell/ mongosh commands or aggregation pipeline as appropriate.",
        "Redis": "Return Redis commands or Lua script as appropriate.",
        "R": "Return a complete R script. Use readLines('stdin') only when input is needed.",
        "JSON": "Return valid JSON only, without comments or trailing commas.",
        "XML": "Return well-formed XML only.",
        "YAML": "Return valid YAML only, with correct indentation.",
        "Bash": "Return a Bash script with a suitable shebang when appropriate.",
        "PowerShell": "Return a PowerShell script.",
    }
    instruction = technology_guidance.get(
        language, f"Return a complete, valid {language} solution."
    )
    system_prompt = f"""
You are an expert software development assistant.
The user's selected technology is {language}.
Coding experience level: {level}.
Task-specific instructions: {instruction}

Understand the user's natural-language requirement. If essential details are missing,
make sensible assumptions for a useful first version; do not ask unnecessary questions.
For multi-file frameworks such as React, clearly label each file in separate fenced
code blocks. For a single-file technology, return exactly one fenced code block.
IMPORTANT: The code inside the block MUST be written in the selected technology
({language}), never switch to another language. Do not put introductions,
explanations, headings, or Markdown outside the code block for single-file tasks.
Do not claim that a generated artifact can be executed by this app unless it is
supported by the app's local runner. Prioritize correctness, readable structure,
input validation, and relevant edge cases.
"""
    raw_response = ask_ai(system_prompt, problem, temperature=0.1)
    # The generator response may contain a heading or explanation around the code.
    # Extract the fenced source before sending it to the editor/compiler.
    return clean_code(raw_response)

def explain_code(code: str, language: str) -> str:
    system_prompt = (
        f"You are a patient {language} programming tutor. Explain the supplied "
        "code in simple language. Describe its purpose, important variables, "
        "logic flow, input/output, and key statements. Use numbered steps. "
        "Do not claim the code does something it does not do."
    )
    return ask_ai(system_prompt, code)


def debug_code(code: str, language: str, error_message: str = "") -> str:
    system_prompt = f"""
You are an expert {language} debugging assistant.
Inspect the user's code and the error message, if supplied.
Return:
1. Corrected Code: one complete fenced {language} code block.
2. Errors Found: concise bullet points.
3. Explanation: explain why the corrections are needed.
Do not silently change the intended behavior. If the code is incomplete,
state any assumptions you make.
"""
    user_prompt = f"CODE:\n{code}\n\nERROR MESSAGE (if any):\n{error_message or 'Not provided'}"
    return ask_ai(system_prompt, user_prompt, temperature=0.1)


def extract_corrected_code(debug_response: str) -> str:
    """Get the first fenced code block from a debugging response."""
    return clean_code(debug_response)


# --------------------------- LOCAL CODE EXECUTION ---------------------------

def executable_exists(command: str) -> bool:
    return shutil.which(command) is not None


def run_code(code: str, language: str, stdin_text: str) -> dict:
    """
    Run supported local languages, validate structured data, or preview web markup.
    This is a learning prototype, not a secure sandbox.
    """
    if not code.strip():
        return {"status": "error", "output": "There is no code to run."}

    # SQL is run against a temporary in-memory SQLite database.
    if language == "SQL (SQLite)":
        try:
            connection = sqlite3.connect(":memory:")
            cursor = connection.cursor()
            # Execute statements one by one so SELECT results can be displayed.
            statement = ""
            result_sections = []
            for character in code:
                statement += character
                if character == ";" and sqlite3.complete_statement(statement):
                    current = statement.strip()
                    statement = ""
                    if current:
                        cursor.execute(current)
                        if cursor.description:
                            rows = cursor.fetchall()
                            result_sections.append("\\n".join(str(tuple(row)) for row in rows) or "(No rows returned.)")
            if statement.strip():
                cursor.execute(statement)
                if cursor.description:
                    rows = cursor.fetchall()
                    result_sections.append("\\n".join(str(tuple(row)) for row in rows) or "(No rows returned.)")
            output = "\\n\\n".join(result_sections) or (
                "SQL completed successfully. No result rows were returned."
            )
            connection.close()
            return {"status": "success", "output": output}
        except sqlite3.Error as exc:
            return {"status": "runtime_error", "output": str(exc)}

    # Structured-data formats are validated, not executed as programs.
    if language == "JSON":
        try:
            parsed = json.loads(code)
            return {"status": "success", "output": "Valid JSON.\\n\\n" + json.dumps(parsed, indent=2)}
        except json.JSONDecodeError as exc:
            return {"status": "error", "output": f"Invalid JSON: {exc}"}

    if language == "XML":
        try:
            ET.fromstring(code)
            return {"status": "success", "output": "Valid XML document."}
        except ET.ParseError as exc:
            return {"status": "error", "output": f"Invalid XML: {exc}"}

    if language == "YAML":
        try:
            import yaml
            parsed = yaml.safe_load(code)
            return {"status": "success", "output": "Valid YAML.\\n\\n" + repr(parsed)}
        except ImportError:
            return {"status": "error", "output": "YAML validation requires PyYAML. Install it with: pip install pyyaml"}
        except Exception as exc:
            return {"status": "error", "output": f"Invalid YAML: {exc}"}

    # HTML/CSS can be previewed in an embedded browser frame.
    if language in ("HTML", "CSS"):
        html = code if language == "HTML" else (
            "<!doctype html><html><head><style>" + code +
            "</style></head><body><h1>CSS Preview</h1><p class='sample'>Sample text</p></body></html>"
        )
        st.session_state["web_preview_html"] = html
        return {"status": "preview", "output": "Preview is displayed below the editor."}

    commands = {
        "Python": ("python", ".py"),
        "C": ("gcc", ".c"),
        "C++": ("g++", ".cpp"),
        "Java": ("javac", ".java"),
        "JavaScript": ("node", ".js"),
        "R": ("Rscript", ".R"),
        "PHP": ("php", ".php"),
        "Go": ("go", ".go"),
        "Ruby": ("ruby", ".rb"),
        "Rust": ("rustc", ".rs"),
        "Bash": ("bash", ".sh"),
        "PowerShell": ("pwsh", ".ps1"),
    }
    if language == "C#":
        commands[language] = ("dotnet", ".cs")
    if language == "Kotlin":
        commands[language] = ("kotlinc", ".kt")

    if language not in commands:
        return {
            "status": "unsupported",
            "output": (
                f"{language} code generation is supported, but local execution is not configured. "
                "For database services (MySQL, PostgreSQL, MongoDB, Redis), a database connection "
                "and credentials are required. React and TypeScript need a project build setup."
            ),
        }

    runtime, extension = commands[language]
    if not executable_exists(runtime):
        return {
            "status": "error",
            "output": f"Required tool '{runtime}' was not found. Install the language runtime/compiler and add it to PATH.",
        }

    with tempfile.TemporaryDirectory(prefix="ai_code_mentor_") as temp_dir:
        workdir = Path(temp_dir)
        if language == "Java":
            class_match = re.search(r"\\bpublic\\s+class\\s+([A-Za-z_$][\\w$]*)|\\bclass\\s+([A-Za-z_$][\\w$]*)", code)
            class_name = next((g for g in class_match.groups() if g), "Main") if class_match else "Main"
            source_file = workdir / f"{class_name}.java"
        else:
            source_file = workdir / f"program{extension}"
        source_file.write_text(code, encoding="utf-8")

        try:
            if language == "Python":
                command = [runtime, str(source_file)]
            elif language in ("C", "C++", "Rust"):
                executable = workdir / ("program.exe" if os.name == "nt" else "program")
                compiler = runtime
                compile_command = [compiler, str(source_file), "-o", str(executable)]
                compile_result = subprocess.run(compile_command, capture_output=True, text=True, timeout=COMPILATION_TIMEOUT_SECONDS, cwd=temp_dir)
                if compile_result.returncode != 0:
                    return {"status": "compile_error", "output": compile_result.stderr or compile_result.stdout or "Compilation failed."}
                command = [str(executable)]
            elif language == "Java":
                compile_result = subprocess.run([runtime, str(source_file)], capture_output=True, text=True, timeout=COMPILATION_TIMEOUT_SECONDS, cwd=temp_dir)
                if compile_result.returncode != 0:
                    return {"status": "compile_error", "output": compile_result.stderr or compile_result.stdout or "Compilation failed."}
                command = ["java", "-cp", temp_dir, class_name]
            elif language == "Go":
                command = [runtime, "run", str(source_file)]
            elif language == "C#":
                return {"status": "unsupported", "output": "C# execution needs a .NET project scaffold. Code generation is supported; local one-file execution is not configured yet."}
            elif language == "Kotlin":
                jar_file = workdir / "program.jar"
                compile_result = subprocess.run([runtime, str(source_file), "-include-runtime", "-d", str(jar_file)], capture_output=True, text=True, timeout=COMPILATION_TIMEOUT_SECONDS, cwd=temp_dir)
                if compile_result.returncode != 0:
                    return {"status": "compile_error", "output": compile_result.stderr or compile_result.stdout or "Compilation failed."}
                command = ["java", "-jar", str(jar_file)]
            else:
                command = [runtime, str(source_file)]

            result = subprocess.run(command, input=stdin_text, capture_output=True, text=True, timeout=EXECUTION_TIMEOUT_SECONDS, cwd=temp_dir)
            if result.returncode == 0:
                return {"status": "success", "output": result.stdout if result.stdout else "(Program finished with no output.)", "stderr": result.stderr}
            return {"status": "runtime_error", "output": result.stderr or result.stdout or f"Program exited with code {result.returncode}."}
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "output": f"Execution exceeded {EXECUTION_TIMEOUT_SECONDS} seconds and was stopped."}
        except OSError as exc:
            return {"status": "error", "output": str(exc)}

# --------------------------- SESSION STATE ---------------------------

defaults = {
    "generated_code": "",
    "generated_language": "",
    "run_result": None,
    "explanation": "",
    "debug_response": "",
    "debug_code": "",
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def clear_workspace():
    """Clear editor state safely before Streamlit creates its widgets."""
    st.session_state.generated_code = ""
    st.session_state.generated_language = ""
    st.session_state.workspace_code = ""
    st.session_state.run_result = None
    st.session_state.explanation = ""
    st.session_state.web_preview_html = ""


def load_corrected_code():
    """Load AI-corrected code into the editor before its widget is created."""
    corrected = st.session_state.get("debug_code", "")
    st.session_state.generated_code = corrected
    st.session_state.generated_language = st.session_state.get("selected_language", "Python")
    st.session_state.workspace_code = corrected
    st.session_state.run_result = None
    st.session_state.explanation = ""
    st.session_state.web_preview_html = ""


# --------------------------- SIDEBAR ---------------------------

with st.sidebar:
    st.markdown(
        f"""
        <div class="sidebar-brand">
          <div class="sidebar-brand-title">⌘ AI Code Mentor</div>
          <div class="sidebar-brand-sub">AI-powered development studio</div>
          <img
    src="data:image/png;base64,{get_sticker('ai_brain_cloud.png')}"
    class="sidebar-brain-sticker"
    alt="AI Brain"
/>
        </div>
        <div class="sidebar-eyebrow">// DEVELOPMENT TOOLS</div>
        <div class="sidebar-tool"><span class="tool-icon">✦</span><span>Code generation</span></div>
        <div class="sidebar-tool"><span class="tool-icon">▶</span><span>Code execution</span></div>
        <div class="sidebar-tool"><span class="tool-icon">⌘</span><span>Code explanation</span></div>
        <div class="sidebar-tool"><span class="tool-icon">⌕</span><span>Code debugging</span></div>
        <div class="sidebar-eyebrow">// TECHNOLOGY STACK</div>
        <div class="stack-pills">
          <span class="stack-pill">Python</span><span class="stack-pill">C / C++</span>
          <span class="stack-pill">Web</span><span class="stack-pill">Database</span>
          <span class="stack-pill">AI / ML</span><span class="stack-pill">More</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="model-card">
          <div class="model-label">✧ AI MODEL · ACTIVE CONFIGURATION</div>
          <div class="model-name">{MODEL_NAME}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------- MAIN WORKSPACE ---------------------------

st.markdown('<span class="section-chip">AI DEVELOPMENT STUDIO · READY TO BUILD</span>', unsafe_allow_html=True)
st.markdown('<div class="workspace-intro">Select your technology stack, define your requirements, shape your idea, and develop your solutions with intelligent AI assistance.</div>', unsafe_allow_html=True)

if not get_api_key():
    st.warning(
        "Groq API key is not configured. Add a NEW key as GROQ_API_KEY "
        "to enable AI features. Code execution can still be used."
    )

technology_category = st.selectbox(
    "Technology category",
    list(TECHNOLOGY_GROUPS.keys()),
    key="technology_category",
)
language = st.selectbox(
    "Choose a language or technology",
    TECHNOLOGY_GROUPS[technology_category],
    key="selected_language",
)
st.caption("Code generation is available across the listed technologies. Execution, validation, or preview depends on the selected technology and tools installed on your computer.")

generate_tab, editor_tab, debug_tab = st.tabs(
    ["✦ Generate Code", "⌘ Code Workspace", "⌁ Debug Code"]
)


# --------------------------- GENERATE ---------------------------

with generate_tab:
    st.subheader("✦ Turn your ideas into working software")
    st.markdown(
    f'<div class="feature-sticker"><img src="data:image/png;base64,{get_sticker("code_idea_bulb.png")}" /></div>',
    unsafe_allow_html=True,
)
    st.markdown('<div class="section-heading-note">Describe a new build, plan it step by step, or bring existing code for an upgrade.</div>', unsafe_allow_html=True)

    prompt_mode = st.radio(
        "How would you like to describe your requirement?",
        ["My own words", "Guided project details", "Modify existing code"],
        horizontal=True,
        key="prompt_mode",
    )
    coding_level = st.selectbox(
        "Your coding experience",
        ["Beginner", "Intermediate", "Advanced"],
        index=0,
        key="coding_level",
        help="This helps AI choose an appropriate level of code complexity.",
    )

    problem = ""
    if prompt_mode == "My own words":
        problem = st.text_area(
            "What do you want the program to do?",
            placeholder="Example: I want a calculator. It should add, subtract, multiply and divide two numbers.",
            height=150,
            key="problem_prompt",
            help="No special prompt format is required. Type naturally, even if your idea is short.",
        )
        st.caption("Tip: You can write a short idea or explain the full requirements. AI will interpret your description.")

    elif prompt_mode == "Guided project details":
        project_name = st.text_input(
            "What are you building?",
            placeholder="Example: Student management system",
            key="guided_project_name",
        )
        project_purpose = st.text_area(
            "What should it be used for?",
            placeholder="Example: To store and manage student information.",
            height=75,
            key="guided_project_purpose",
        )
        project_features = st.text_area(
            "What should users be able to do?",
            placeholder="Example: Add students, view all students, search by ID, update and delete records.",
            height=100,
            key="guided_project_features",
        )
        project_io = st.text_area(
            "What inputs and outputs do you expect? (optional)",
            placeholder="Example: Input student name, ID and marks; display saved student details.",
            height=75,
            key="guided_project_io",
        )
        extra_requirements = st.text_area(
            "Any other requirements? (optional)",
            placeholder="Example: Use functions and a menu-driven interface.",
            height=75,
            key="guided_extra_requirements",
        )
        if project_name.strip() or project_purpose.strip() or project_features.strip():
            problem = (
                f"Project: {project_name.strip()}\n"
                f"Purpose: {project_purpose.strip()}\n"
                f"Required features: {project_features.strip()}\n"
                f"Expected input/output: {project_io.strip() or 'Use sensible input/output based on the requirements.'}\n"
                f"Additional requirements: {extra_requirements.strip() or 'None specified.'}"
            )

    else:
        existing_code = st.text_area(
            "Paste your existing code",
            height=190,
            key="existing_code_to_modify",
            placeholder="Paste the code you want to improve or change...",
        )
        requested_changes = st.text_area(
            "What changes do you want?",
            height=100,
            key="requested_code_changes",
            placeholder="Example: Fix the errors, add input validation, and explain the changes.",
        )
        if existing_code.strip() and requested_changes.strip():
            problem = (
                "Modify the following existing code according to the requested changes. "
                "Preserve its intended behavior unless the user asks otherwise.\n\n"
                f"REQUESTED CHANGES:\n{requested_changes.strip()}\n\n"
                f"EXISTING CODE:\n{existing_code.strip()}"
            )

    if st.button("✨ Generate Code", type="primary", use_container_width=True):
        if not problem.strip():
            if prompt_mode == "Modify existing code":
                st.warning("Please provide both your existing code and the changes you want.")
            elif prompt_mode == "Guided project details":
                st.warning("Please provide at least the project name, purpose, or required features.")
            else:
                st.warning("Please describe what you want the program to do.")
        else:
            try:
                with st.spinner("Understanding your requirement and generating code..."):
                    st.session_state.generated_code = generate_code(problem, language, coding_level)
                    st.session_state.generated_language = language
                    st.session_state.workspace_code = st.session_state.generated_code
                    st.session_state.run_result = None
                    st.session_state.explanation = ""
                st.success("Code generated. Open the Code Workspace tab to review and run it.")
            except Exception as exc:
                st.error(f"Could not generate code: {exc}")

    if st.session_state.generated_code:
        st.markdown("**Generated code preview**")
        st.code(st.session_state.generated_code, language=language.lower())


# --------------------------- EDITOR / RUNNER ---------------------------

with editor_tab:
    st.subheader("⌘ Your coding workspace")
    st.markdown(
    f'<div class="feature-sticker"><img src="data:image/png;base64,{get_sticker("terminal_window.png")}" /></div>',
    unsafe_allow_html=True,
)
    workspace_language = (
        st.session_state.get("generated_language")
        if st.session_state.get("generated_code")
        else language
    ) or language
    if st.session_state.get("generated_code") and workspace_language != language:
        st.info(
            f"The code currently in the workspace was generated as {workspace_language}. "
            f"The top selector is now {language}; the workspace will use {workspace_language} "
            "for execution so the generated code is not sent to the wrong compiler. "
            "Generate new code if you want to switch technologies."
        )
    elif st.session_state.get("generated_code"):
        st.caption(f"Workspace language: {workspace_language} (matches the generated code)")
    st.caption(
        "Review or edit your code, then choose Generate Only, Generate & Run, or Preview. "
        "Generate Only never requires a compiler."
    )

    code_value = st.text_area(
        "Code editor",
        value=st.session_state.generated_code,
        height=340,
        key="workspace_code",
        help="You can paste your own code or edit AI-generated code here.",
    )

    input_value = st.text_area(
        "Standard input (stdin)",
        placeholder="Enter program input here. Put each value on a new line.",
        height=100,
        key="stdin_value",
    )

    action_mode = st.radio(
        "Choose what you want to do",
        ["Generate Only", "Generate & Run", "Preview"],
        horizontal=True,
        key="workspace_action_mode",
        help=(
            "Generate Only: review code without executing it. "
            "Generate & Run: execute when the required runtime is installed. "
            "Preview: display HTML/CSS in the embedded browser preview."
        ),
    )

    action_col, explain_col, clear_col = st.columns(3)

    with action_col:
        if action_mode == "Generate Only":
            action_clicked = st.button(
                "✨ Show Generated Code", type="primary", use_container_width=True
            )
        elif action_mode == "Generate & Run":
            action_clicked = st.button(
                "▶️ Run Code", type="primary", use_container_width=True
            )
        else:
            action_clicked = st.button(
                "👁️ Preview", type="primary", use_container_width=True
            )
    with explain_col:
        explain_clicked = st.button("📖 Explain Code", use_container_width=True)
    with clear_col:
        st.button(
            "Clear Editor",
            use_container_width=True,
            on_click=clear_workspace,
        )

    if action_clicked:
        if not code_value.strip():
            st.warning("Generate or paste code into the editor first.")
        elif action_mode == "Generate Only":
            st.session_state.run_result = None
            st.success(
                "Code is ready. No compiler or runtime is needed for Generate Only. "
                "Review or copy the code from the editor above."
            )
        elif action_mode == "Preview":
            if language not in ("HTML", "CSS"):
                st.info(
                    "Preview is currently available for HTML and CSS. "
                    "Choose HTML or CSS in the technology selector to preview it."
                )
            else:
                with st.spinner("Preparing browser preview..."):
                    st.session_state.run_result = run_code(code_value, workspace_language, "")
        else:  # Generate & Run
            st.warning(
                "Local execution runs code on this computer. Only run code you trust; "
                "this prototype is not a secure sandbox. A compiler/runtime or database "
                "may be required for the selected technology."
            )
            with st.spinner("Checking available tools and running code..."):
                st.session_state.run_result = run_code(code_value, workspace_language, input_value)

    if st.session_state.run_result:
        result = st.session_state.run_result
        st.markdown("**Execution result**")
        if result["status"] == "success":
            st.success("Program executed successfully.")
        elif result["status"] == "compile_error":
            st.error("Compilation error")
        elif result["status"] == "runtime_error":
            st.error("Runtime error")
        elif result["status"] == "timeout":
            st.error("Execution timed out")
        elif result["status"] == "preview":
            st.info(result["output"])
        elif result["status"] == "unsupported":
            st.info(result["output"])
        else:
            st.error("Execution or validation could not be completed.")

        if result["status"] != "preview":
            st.code(result["output"], language="text")
        elif st.session_state.get("web_preview_html"):
            st.markdown("**Web preview**")
            components.html(st.session_state["web_preview_html"], height=420, scrolling=True)
        if result.get("stderr") and result["status"] == "success":
            with st.expander("Compiler/runtime messages"):
                st.code(result["stderr"], language="text")

    if explain_clicked:
        if not code_value.strip():
            st.warning("Add code to the editor before requesting an explanation.")
        else:
            try:
                with st.spinner("Preparing a step-by-step explanation..."):
                    st.session_state.explanation = explain_code(code_value, workspace_language)
            except Exception as exc:
                st.error(f"Could not explain the code: {exc}")

    if st.session_state.explanation:
        st.markdown("**Code explanation**")
        st.markdown(st.session_state.explanation)


# --------------------------- DEBUGGER ---------------------------

with debug_tab:
    st.subheader("⌁ Debugging & code repair")
    st.markdown(
    f'<div class="feature-sticker"><img src="data:image/png;base64,{get_sticker("debug_bug.png")}" /></div>',
    unsafe_allow_html=True,
)
    buggy_code = st.text_area(
        "Paste the code you want to debug",
        height=260,
        key="buggy_code_input",
        placeholder="Paste your code here...",
    )
    error_text = st.text_area(
        "Error message (optional)",
        height=100,
        key="error_message_input",
        placeholder="Paste the compiler or runtime error, if available.",
    )

    if st.button("🐞 Debug Code", type="primary", use_container_width=True):
        if not buggy_code.strip():
            st.warning("Please paste code before debugging.")
        else:
            try:
                with st.spinner("Analysing and fixing your code..."):
                    st.session_state.debug_response = debug_code(
                        buggy_code, language, error_text
                    )
                    st.session_state.debug_code = extract_corrected_code(
                        st.session_state.debug_response
                    )
            except Exception as exc:
                st.error(f"Could not debug the code: {exc}")

    if st.session_state.debug_response:
        st.markdown("**Debugging result**")
        st.markdown(st.session_state.debug_response)

        if st.session_state.debug_code:
            st.markdown("**Corrected code (copy into the workspace to run)**")
            st.code(st.session_state.debug_code, language=language.lower())
            st.button(
                "Use corrected code in workspace",
                on_click=load_corrected_code,
            )


# --------------------------- FOOTER ---------------------------

st.divider()
st.caption(
    "AI Code Mentor · Intelligent development workspace · Review AI-generated code before execution."
)
