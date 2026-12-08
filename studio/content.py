"""Everything the profile says. Edit this file, run `python studio/build.py`, and the plates follow.

Inline markup: *text* marks emphasis (rendered in the ink colour / medium weight).
"""

PROFILE = {
    "user": "kurt",
    "handle": "krtdotcode",
    "name": "Kurt Joshua Cayaga",
    "wordmark": "krt.code",          # lowercase pixel glyphs: k r t . c o d e
    "where": "cabuyao, laguna · ph",
    "facts": [                        # whoami key/value rows
        ("education", "BS Computer Science · University of Cabuyao"),
        ("work", "Full-Stack & AI Engineer Intern @ DEVCON PH"),
        ("community", "VP for Campus @ DEVCON Laguna"),
        ("location", "Cabuyao, Laguna, Philippines"),
        ("status", "open to collaborations"),
    ],
    "about": ("Aspiring *AI/ML engineer* with a strong foundation in computer science. I build *intelligent systems* "
              "— applying machine learning to real-world problems and shipping them as full-stack products. "
              "Committed to continuous learning in emerging AI technologies, and always open to collaborations, "
              "discussions and new opportunities."),
}

LINKS = [  # keycap buttons under the hero, in order; the first one is the primary (accent) key
    {"id": "email", "label": "Email", "href": "mailto:kcayaga@devcon.ph", "alt": "Email Kurt (kcayaga@devcon.ph)"},
    {"id": "linkedin", "label": "LinkedIn", "href": "https://www.linkedin.com/in/kurtjoshuacayaga/", "alt": "Kurt on LinkedIn"},
    {"id": "facebook", "label": "Facebook", "href": "https://www.facebook.com/kjpc.16", "alt": "Kurt on Facebook"},
    {"id": "instagram", "label": "Instagram", "href": "https://www.instagram.com/krt.code/", "alt": "Kurt on Instagram (@krt.code)"},
]
QR_URL = "https://linkedin.com/in/kurtjoshuacayaga"

# Experience, grouped by organisation: one logo tile per org, roles stacked on a rail.
EXPERIENCE = [
    {
        "org": "DEVCON Philippines", "logo": "devcon",
        "roles": [
            {"title": "Full-Stack & AI Engineer Intern",
             "desc": "Building AI-powered features and full-stack systems for DEVCON's community platforms — integrating "
                     "large language models such as Claude, orchestrating autonomous, tool-using workflows with Hermes "
                     "Agent, and shipping them in TypeScript on Supabase, AWS and Vercel.",
             "tags": ["Claude", "Hermes Agent", "AWS", "Supabase", "TypeScript", "Vercel", "and more"], "label": "Stack"},
            {"title": "Core Contributor", "at": "DEVCON+", "mark": "devconplus",
             "desc": "Core contributor to DEVCON+, the member platform of DEVCON Philippines — refining UI/UX, shipping "
                     "new features, resolving bugs, and maintaining production infrastructure on AWS EC2 and Supabase."},
        ],
    },
    {
        "org": "DEVCON Laguna", "logo": "laguna",
        "roles": [
            {"title": "VP for Campus", "at": "DEVCON Laguna",
             "desc": "Leads the Campus DEVCON Laguna Ambassadorship Program — appointing student representatives from "
                     "universities and colleges across Laguna to serve as the official bridge between DEVCON Laguna "
                     "and their institutions.",
             "tags": ["UPHSL – Biñan", "PUP Sta. Rosa", "PUP San Pedro", "OLFU Laguna", "BatStateU – Mabini"],
             "label": "Campus ambassadors"},
        ],
    },
    {
        "org": "Kumpirma", "logo": "kumpirma",
        "roles": [
            {"title": "AI Developer · Lead Programmer", "at": "Kumpirma",
             "desc": "Leads AI development for our BS Computer Science thesis at the University of Cabuyao — curating "
                     "the training data (CEDAR, GPDS-150, SignVerOD and our own collected signatures), then training, "
                     "tuning and evaluating each model in the pipeline: YOLOv8 detection, Pix2Pix GAN denoising and a "
                     "multi-channel Siamese Capsule Network verifier. See 03\u00a0·\u00a0research.",
             "tags": ["FastAPI", "Next.js", "PostgreSQL", "PyTorch", "NumPy", "Solidity", "and more"], "label": "Stack"},
        ],
    },
]

RESEARCH = {
    "program": "BS Computer Science",
    "kind": "thesis project",
    "lead": "Kumpirma:",
    "title": "An AI-Enhanced Blockchain Framework for Secure Signature Verification and Document Authentication",
    "role": "ai developer · lead programmer",
    "abstract": ("Verifies offline signatures — wet-ink scans or e-signatures — against the signer's own natural "
                 "variation, then makes the verdict provable. *YOLOv8* finds signatures on document pages, a "
                 "*Pix2Pix GAN* lifts the ink from stamps and scan noise, and a *multi-channel Siamese Capsule "
                 "Network* scores stroke geometry by Mahalanobis distance. Verified results are anchored to *IPFS* "
                 "and *Ethereum* and issued as QR-verifiable certificates."),
    "pipeline": [  # (glyph, name, verb); `active` marks the stage Kurt's models centre on
        ("doc", "Signed document", "input"),
        ("detect", "YOLOv8", "locate"),
        ("denoise", "Pix2Pix GAN", "denoise"),
        ("caps", "Siamese CapsNet", "verify"),
        ("chain", "IPFS + Ethereum", "anchor"),
        ("qr", "QR certificate", "prove"),
    ],
    "active": 3,
    "team": ["k. j. cayaga", "e. j. escuzar", "c. platon", "r. l. sevilla"],
}

# (date "YYYY-MM", placement or role, kind, event, organizer); newest first within each group.
# kind: "hi" = highlight (accent), "cp" = representation (muted), "" = regular
ACHIEVEMENTS = [
    ("hackathons", [
        ("2026-09", "Top Finalist", "hi", "Hack4AProgress 2026", "DOST CALABARZON · DICT Region IV-A"),
        ("2026-05", "8th of 70+", "", "SIKAPTala 2026 Hackathon", "DLSU — Dasmariñas"),
        ("2026-05", "Global Participant", "", "Web Data Unlocked Hackathon", "lablab.ai × Bright Data"),
    ]),
    ("competitive programming", [
        ("2026-02", "Champion", "hi", "ACSS × Lucky Me! Competitive\u00a0Programming", "Association of CS Students · PNC"),
        ("2025-12", "6th Place", "", "CodeChum National Programming Challenge\u00a02025", "CodeChum · Season 2"),
        ("2025-03", "PNC Representative", "cp", "National IT Skills Competition\u00a0—\u00a0Python", "ISITE"),
        ("2024-11", "PNC Representative", "cp", "13th IT Skills Olympics\u00a0—\u00a0Python", "University of Makati"),
        ("2024-03", "2nd Place", "", "ACSS Code Battle: Anti-Hackathon Programming Competition", "Association of CS Students · PNC"),
        ("2023-12", "1st Place", "", "CodeChum Computer Programming\u00a0(1CS-A)", "PNC · 1st year · 60+ students"),
        ("2023-09", "3rd Place", "", "FWDP 5th Community Day: Coding\u00a0Challenge", "Filipino Web Development Peers"),
    ]),
    ("speaking & mentoring", [
        ("2026-05", "Mentor", "", "SUI Code Camp 2026: Level\u00a0Up\u00a0Tech, Level\u00a0Up\u00a0You", "DEVCON Laguna × SUI"),
        ("2025-05", "Webinar Speaker", "", "Python Introduction with\u00a0Microcontrollers", "DEVCON Laguna"),
        ("2025-04", "Student Tutor", "", "ACSS Java Coding Camp 2025", "Association of CS Students · PNC"),
    ]),
]

STACK = [  # (pixel icon, name, role)
    ("python", "Python", "language"),
    ("numpy", "NumPy", "numerical computing"),
    ("pandas", "Pandas", "data wrangling"),
    ("scikitlearn", "scikit-learn", "classical ml"),
    ("tensorflow", "TensorFlow", "deep learning"),
    ("pytorch", "PyTorch", "deep learning"),
    ("jupyter", "Jupyter", "notebooks"),
    ("googlecolab", "Google Colab", "cloud gpu notebooks"),
]
STACK_META = "ai / machine learning"
