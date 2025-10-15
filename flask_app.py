#!/usr/bin/env python3
"""
Flask-based web interface for filtering and searching candidates from resumes database.
This avoids the Python 3.14 compatibility issues with Gradio.
"""

from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
from typing import List, Dict, Any
from database import ResumeDatabase
import tempfile
import os
import json


class FlaskCandidateFilter:
    def __init__(self, db_path: str = "resumes.db", demo_mode: bool = True):
        self.db = ResumeDatabase(db_path)
        self.demo_mode = demo_mode

    def get_all_candidates(self) -> List[Dict[str, Any]]:
        """Get all candidates from database"""
        return self.db.get_all_resumes()

    def filter_candidates(
        self,
        keyword: str = "",
        skills_filter: str = "",
        experience_filter: str = "",
        education_filter: str = "",
        status_filter: str = "all",
        name_filter: str = "",
        email_filter: str = "",
    ) -> List[Dict[str, Any]]:
        """Filter candidates based on various criteria"""
        candidates = self.get_all_candidates()

        # Filter by status
        if status_filter != "all":
            candidates = [c for c in candidates if c.get("status") == status_filter]

        # Filter by keyword (searches across all text fields)
        if keyword:
            keyword_lower = keyword.lower()
            filtered_candidates = []
            for candidate in candidates:
                searchable_fields = [
                    candidate.get("name", ""),
                    candidate.get("email", ""),
                    candidate.get("skills", ""),
                    candidate.get("experience", ""),
                    candidate.get("education", ""),
                    candidate.get("raw_text", ""),
                ]
                if any(
                    keyword_lower in str(field).lower() for field in searchable_fields
                ):
                    filtered_candidates.append(candidate)
            candidates = filtered_candidates

        # Filter by specific fields
        if skills_filter:
            candidates = [
                c
                for c in candidates
                if skills_filter.lower() in str(c.get("skills", "")).lower()
            ]

        if experience_filter:
            candidates = [
                c
                for c in candidates
                if experience_filter.lower() in str(c.get("experience", "")).lower()
            ]

        if education_filter:
            candidates = [
                c
                for c in candidates
                if education_filter.lower() in str(c.get("education", "")).lower()
            ]

        if name_filter:
            candidates = [
                c
                for c in candidates
                if name_filter.lower() in str(c.get("name", "")).lower()
            ]

        if email_filter:
            candidates = [
                c
                for c in candidates
                if email_filter.lower() in str(c.get("email", "")).lower()
            ]

        return candidates

    def mask_sensitive_data(self, candidate: Dict[str, Any]) -> Dict[str, Any]:
        """Mask sensitive information in demo mode"""
        if not self.demo_mode:
            return candidate

        masked_candidate = candidate.copy()

        # Mask email - show first 2 characters and domain
        if masked_candidate.get("email"):
            email = masked_candidate["email"]
            if "@" in email:
                local, domain = email.split("@", 1)
                if len(local) > 2:
                    masked_local = local[:2] + "*" * (len(local) - 2)
                else:
                    masked_local = local[0] + "*" if len(local) > 1 else local
                masked_candidate["email"] = f"{masked_local}@{domain}"
            else:
                masked_candidate["email"] = (
                    email[:2] + "*" * (len(email) - 2) if len(email) > 2 else email
                )

        # Mask phone - show first 3 and last 3 digits
        if masked_candidate.get("phone"):
            phone = masked_candidate["phone"]
            # Remove all non-digits
            digits = "".join(filter(str.isdigit, phone))
            if len(digits) >= 6:
                masked_phone = digits[:3] + "*" * (len(digits) - 6) + digits[-3:]
                # Try to preserve original format
                if "-" in phone:
                    masked_candidate["phone"] = phone.replace(digits, masked_phone)
                elif " " in phone:
                    masked_candidate["phone"] = phone.replace(digits, masked_phone)
                else:
                    masked_candidate["phone"] = masked_phone
            else:
                masked_candidate["phone"] = (
                    phone[:2] + "*" * (len(phone) - 2) if len(phone) > 2 else phone
                )

        # Mask name - show first name and last initial
        if masked_candidate.get("name"):
            name = masked_candidate["name"]
            name_parts = name.split()
            if len(name_parts) >= 2:
                first_name = name_parts[0]
                last_name = name_parts[-1]
                masked_name = f"{first_name} {last_name[0]}."
                if len(name_parts) > 2:
                    # Handle middle names
                    middle_names = " ".join(name_parts[1:-1])
                    masked_middle = " ".join(
                        [part[0] + "." for part in middle_names.split()]
                    )
                    masked_name = f"{first_name} {masked_middle} {last_name[0]}."
                masked_candidate["name"] = masked_name
            else:
                # Single name - show first 3 characters
                if len(name) > 3:
                    masked_candidate["name"] = name[:3] + "*" * (len(name) - 3)

        return masked_candidate

    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        return self.db.get_stats()

    def export_filtered_results(self, candidates: List[Dict[str, Any]]) -> str:
        """Export filtered results to CSV format"""
        if not candidates:
            return "No candidates to export."

        # Create DataFrame
        df_data = []
        for candidate in candidates:
            df_data.append(
                {
                    "ID": candidate.get("id"),
                    "Name": candidate.get("name", ""),
                    "Email": candidate.get("email", ""),
                    "Phone": candidate.get("phone", ""),
                    "Skills": candidate.get("skills", ""),
                    "Experience": candidate.get("experience", ""),
                    "Education": candidate.get("education", ""),
                    "Status": candidate.get("status", ""),
                    "Processed Date": candidate.get("processed_date", ""),
                    "Filename": candidate.get("filename", ""),
                }
            )

        df = pd.DataFrame(df_data)
        csv_content = df.to_csv(index=False)
        return csv_content


# Initialize Flask app
app = Flask(__name__)

# Import configuration
try:
    from config import DEMO_MODE, DATABASE_PATH, HOST, PORT, DEBUG
except ImportError:
    # Fallback configuration
    DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() in ("true", "1", "yes", "on")
    DATABASE_PATH = os.getenv("DATABASE_PATH", "resumes.db")
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", "7860"))
    DEBUG = os.getenv("DEBUG", "false").lower() in ("true", "1", "yes", "on")

# Initialize filter app
filter_app = FlaskCandidateFilter(db_path=DATABASE_PATH, demo_mode=DEMO_MODE)


@app.route("/")
def index():
    """Main page"""
    return render_template("index.html")


@app.route("/api/search", methods=["POST"])
def search_candidates():
    """API endpoint for searching candidates"""
    data = request.get_json()

    candidates = filter_app.filter_candidates(
        keyword=data.get("keyword", ""),
        skills_filter=data.get("skills_filter", ""),
        experience_filter=data.get("experience_filter", ""),
        education_filter=data.get("education_filter", ""),
        status_filter=data.get("status_filter", "all"),
        name_filter=data.get("name_filter", ""),
        email_filter=data.get("email_filter", ""),
    )

    # Apply masking in demo mode
    masked_candidates = [
        filter_app.mask_sensitive_data(candidate) for candidate in candidates
    ]

    return jsonify(
        {
            "success": True,
            "candidates": masked_candidates,
            "count": len(masked_candidates),
        }
    )


@app.route("/api/stats")
def get_stats():
    """API endpoint for database statistics"""
    stats = filter_app.get_database_stats()
    return jsonify({"success": True, "stats": stats})


@app.route("/api/demo-mode", methods=["GET", "POST"])
def demo_mode():
    """API endpoint for demo mode toggle"""
    if request.method == "GET":
        return jsonify({"success": True, "demo_mode": filter_app.demo_mode})
    elif request.method == "POST":
        data = request.get_json()
        filter_app.demo_mode = data.get("demo_mode", True)
        return jsonify({"success": True, "demo_mode": filter_app.demo_mode})


@app.route("/api/export", methods=["POST"])
def export_candidates():
    """API endpoint for exporting candidates"""
    data = request.get_json()

    candidates = filter_app.filter_candidates(
        keyword=data.get("keyword", ""),
        skills_filter=data.get("skills_filter", ""),
        experience_filter=data.get("experience_filter", ""),
        education_filter=data.get("education_filter", ""),
        status_filter=data.get("status_filter", "all"),
        name_filter=data.get("name_filter", ""),
        email_filter=data.get("email_filter", ""),
    )

    # Apply masking in demo mode for export
    masked_candidates = [
        filter_app.mask_sensitive_data(candidate) for candidate in candidates
    ]
    csv_content = filter_app.export_filtered_results(masked_candidates)

    # Save to temporary file
    temp_file = tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False)
    temp_file.write(csv_content)
    temp_file.close()

    return send_file(
        temp_file.name, as_attachment=True, download_name="filtered_candidates.csv"
    )


if __name__ == "__main__":
    # Create templates directory if it doesn't exist
    os.makedirs("templates", exist_ok=True)

    # Create the HTML template
    html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HR Resume Filter</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 30px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: 600;
            color: #555;
        }
        input, select {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 14px;
        }
        .row {
            display: flex;
            gap: 15px;
        }
        .col {
            flex: 1;
        }
        button {
            background: #007bff;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin-right: 10px;
        }
        button:hover {
            background: #0056b3;
        }
        .secondary {
            background: #6c757d;
        }
        .secondary:hover {
            background: #545b62;
        }
        .results {
            margin-top: 30px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 5px;
            border-left: 4px solid #007bff;
        }
        .candidate {
            background: white;
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
            border: 1px solid #e9ecef;
        }
        .candidate h3 {
            margin: 0 0 10px 0;
            color: #333;
        }
        .candidate p {
            margin: 5px 0;
            color: #666;
        }
        .stats {
            background: #e7f3ff;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }
        .loading {
            text-align: center;
            color: #666;
        }
        .error {
            color: #dc3545;
            background: #f8d7da;
            padding: 10px;
            border-radius: 5px;
            margin: 10px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 HR Resume Filter</h1>
        <p style="text-align: center; color: #666; margin-bottom: 30px;">
            Filter and search through candidate resumes with various criteria.
        </p>

        <div style="text-align: center; margin-bottom: 20px;">
            <label style="display: inline-flex; align-items: center; gap: 8px; cursor: pointer;">
                <input type="checkbox" id="demoModeToggle" checked>
                <span>🔒 Demo Mode (masks sensitive information)</span>
            </label>
        </div>

        <form id="searchForm">
            <div class="form-group">
                <label for="keyword">🔍 Keyword Search</label>
                <input type="text" id="keyword" placeholder="Search across all fields...">
            </div>

            <div class="row">
                <div class="col">
                    <div class="form-group">
                        <label for="name">👤 Name Filter</label>
                        <input type="text" id="name" placeholder="Filter by candidate name...">
                    </div>
                </div>
                <div class="col">
                    <div class="form-group">
                        <label for="email">📧 Email Filter</label>
                        <input type="text" id="email" placeholder="Filter by email...">
                    </div>
                </div>
            </div>

            <div class="row">
                <div class="col">
                    <div class="form-group">
                        <label for="skills">🛠️ Skills Filter</label>
                        <input type="text" id="skills" placeholder="Filter by specific skills...">
                    </div>
                </div>
                <div class="col">
                    <div class="form-group">
                        <label for="status">📊 Status Filter</label>
                        <select id="status">
                            <option value="all">All Statuses</option>
                            <option value="success">Success</option>
                            <option value="error">Error</option>
                            <option value="pending">Pending</option>
                        </select>
                    </div>
                </div>
            </div>

            <div class="row">
                <div class="col">
                    <div class="form-group">
                        <label for="experience">💼 Experience Filter</label>
                        <input type="text" id="experience" placeholder="Filter by experience keywords...">
                    </div>
                </div>
                <div class="col">
                    <div class="form-group">
                        <label for="education">🎓 Education Filter</label>
                        <input type="text" id="education" placeholder="Filter by education keywords...">
                    </div>
                </div>
            </div>

            <div style="text-align: center; margin: 20px 0;">
                <button type="submit">🔍 Search Candidates</button>
                <button type="button" onclick="clearFilters()" class="secondary">🗑️ Clear Filters</button>
                <button type="button" onclick="getStats()">📈 Get Statistics</button>
                <button type="button" onclick="exportResults()">📤 Export CSV</button>
            </div>
        </form>

        <div id="results"></div>
    </div>

    <script>
        // Initialize demo mode
        let currentDemoMode = true;

        // Load demo mode status on page load
        fetch('/api/demo-mode')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                currentDemoMode = data.demo_mode;
                document.getElementById('demoModeToggle').checked = currentDemoMode;
            }
        });

        // Handle demo mode toggle
        document.getElementById('demoModeToggle').addEventListener('change', function() {
            const demoMode = this.checked;
            fetch('/api/demo-mode', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({demo_mode: demoMode})
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    currentDemoMode = data.demo_mode;
                    // Refresh results if there are any displayed
                    if (document.getElementById('results').innerHTML.trim() !== '') {
                        searchCandidates();
                    }
                }
            });
        });

        document.getElementById('searchForm').addEventListener('submit', function(e) {
            e.preventDefault();
            searchCandidates();
        });

        function searchCandidates() {
            const formData = {
                keyword: document.getElementById('keyword').value,
                name_filter: document.getElementById('name').value,
                email_filter: document.getElementById('email').value,
                skills_filter: document.getElementById('skills').value,
                experience_filter: document.getElementById('experience').value,
                education_filter: document.getElementById('education').value,
                status_filter: document.getElementById('status').value
            };

            document.getElementById('results').innerHTML = '<div class="loading">Searching candidates...</div>';

            fetch('/api/search', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    displayResults(data.candidates, data.count);
                } else {
                    document.getElementById('results').innerHTML = '<div class="error">Error searching candidates</div>';
                }
            })
            .catch(error => {
                document.getElementById('results').innerHTML = '<div class="error">Error: ' + error.message + '</div>';
            });
        }

        function displayResults(candidates, count) {
            let html = `<div class="results"><h3>Found ${count} candidate(s)</h3>`;

            if (candidates.length === 0) {
                html += '<p>No candidates found matching the criteria.</p>';
            } else {
                candidates.forEach((candidate, index) => {
                    html += `
                        <div class="candidate">
                            <h3>${index + 1}. ${candidate.name || 'N/A'}</h3>
                            <p><strong>📧 Email:</strong> ${candidate.email || 'N/A'}</p>
                            <p><strong>📞 Phone:</strong> ${candidate.phone || 'N/A'}</p>
                            <p><strong>📄 File:</strong> ${candidate.filename || 'N/A'}</p>
                            <p><strong>✅ Status:</strong> ${candidate.status || 'N/A'}</p>
                            ${candidate.skills ? `<p><strong>🛠️ Skills:</strong> ${candidate.skills.substring(0, 100)}${candidate.skills.length > 100 ? '...' : ''}</p>` : ''}
                            ${candidate.experience ? `<p><strong>💼 Experience:</strong> ${candidate.experience.substring(0, 150)}${candidate.experience.length > 150 ? '...' : ''}</p>` : ''}
                            ${candidate.education ? `<p><strong>🎓 Education:</strong> ${candidate.education.substring(0, 100)}${candidate.education.length > 100 ? '...' : ''}</p>` : ''}
                            <p><strong>📅 Processed:</strong> ${candidate.processed_date || 'N/A'}</p>
                        </div>
                    `;
                });
            }

            html += '</div>';
            document.getElementById('results').innerHTML = html;
        }

        function clearFilters() {
            document.getElementById('keyword').value = '';
            document.getElementById('name').value = '';
            document.getElementById('email').value = '';
            document.getElementById('skills').value = '';
            document.getElementById('experience').value = '';
            document.getElementById('education').value = '';
            document.getElementById('status').value = 'all';
            document.getElementById('results').innerHTML = '';
        }

        function getStats() {
            document.getElementById('results').innerHTML = '<div class="loading">Loading statistics...</div>';

            fetch('/api/stats')
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    let html = '<div class="stats"><h3>📊 Database Statistics</h3>';
                    for (const [key, value] of Object.entries(data.stats)) {
                        html += `<p><strong>${key.charAt(0).toUpperCase() + key.slice(1)}:</strong> ${value}</p>`;
                    }
                    html += '</div>';
                    document.getElementById('results').innerHTML = html;
                } else {
                    document.getElementById('results').innerHTML = '<div class="error">Error loading statistics</div>';
                }
            })
            .catch(error => {
                document.getElementById('results').innerHTML = '<div class="error">Error: ' + error.message + '</div>';
            });
        }

        function exportResults() {
            const formData = {
                keyword: document.getElementById('keyword').value,
                name_filter: document.getElementById('name').value,
                email_filter: document.getElementById('email').value,
                skills_filter: document.getElementById('skills').value,
                experience_filter: document.getElementById('experience').value,
                education_filter: document.getElementById('education').value,
                status_filter: document.getElementById('status').value
            };

            fetch('/api/export', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            })
            .then(response => {
                if (response.ok) {
                    return response.blob();
                }
                throw new Error('Export failed');
            })
            .then(blob => {
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'filtered_candidates.csv';
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
            })
            .catch(error => {
                alert('Export failed: ' + error.message);
            });
        }
    </script>
</body>
</html>"""

    # Write the template file
    with open("templates/index.html", "w") as f:
        f.write(html_template)

    print("🚀 Starting HR Resume Filter Flask App...")
    print("📊 Make sure your resumes.db file exists in the current directory")
    print(f"🌐 The app will be available at: http://localhost:{PORT}")
    print(
        f"🔒 Demo Mode: {'ON (sensitive data masked)' if DEMO_MODE else 'OFF (full data shown)'}"
    )
    print("🛑 Press Ctrl+C to stop the server")
    print("-" * 50)

    app.run(host=HOST, port=PORT, debug=DEBUG)
