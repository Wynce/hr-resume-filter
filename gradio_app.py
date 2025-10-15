#!/usr/bin/env python3
"""
Gradio app for filtering and searching candidates from resumes database.
"""

import gradio as gr
import pandas as pd
from typing import List, Dict, Any, Optional
from database import ResumeDatabase
import json


class CandidateFilterApp:
    def __init__(self, db_path: str = "resumes.db"):
        self.db = ResumeDatabase(db_path)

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

    def format_candidate_display(self, candidates: List[Dict[str, Any]]) -> str:
        """Format candidates for display"""
        if not candidates:
            return "No candidates found matching the criteria."

        result = f"Found {len(candidates)} candidate(s):\n\n"

        for i, candidate in enumerate(candidates, 1):
            result += f"**{i}. {candidate.get('name', 'N/A')}**\n"
            result += f"   📧 Email: {candidate.get('email', 'N/A')}\n"
            result += f"   📞 Phone: {candidate.get('phone', 'N/A')}\n"
            result += f"   📄 File: {candidate.get('filename', 'N/A')}\n"
            result += f"   ✅ Status: {candidate.get('status', 'N/A')}\n"

            if candidate.get("skills"):
                skills_preview = (
                    candidate["skills"][:100] + "..."
                    if len(candidate["skills"]) > 100
                    else candidate["skills"]
                )
                result += f"   🛠️ Skills: {skills_preview}\n"

            if candidate.get("experience"):
                exp_preview = (
                    candidate["experience"][:150] + "..."
                    if len(candidate["experience"]) > 150
                    else candidate["experience"]
                )
                result += f"   💼 Experience: {exp_preview}\n"

            if candidate.get("education"):
                edu_preview = (
                    candidate["education"][:100] + "..."
                    if len(candidate["education"]) > 100
                    else candidate["education"]
                )
                result += f"   🎓 Education: {edu_preview}\n"

            result += f"   📅 Processed: {candidate.get('processed_date', 'N/A')}\n"
            result += "\n" + "─" * 80 + "\n\n"

        return result

    def get_candidate_details(self, candidate_id: int) -> str:
        """Get detailed information for a specific candidate"""
        candidate = self.db.get_resume(candidate_id)
        if not candidate:
            return "Candidate not found."

        details = f"**Detailed Information for {candidate.get('name', 'N/A')}**\n\n"
        details += f"**Basic Information:**\n"
        details += f"• Name: {candidate.get('name', 'N/A')}\n"
        details += f"• Email: {candidate.get('email', 'N/A')}\n"
        details += f"• Phone: {candidate.get('phone', 'N/A')}\n"
        details += f"• Status: {candidate.get('status', 'N/A')}\n"
        details += f"• Processed Date: {candidate.get('processed_date', 'N/A')}\n"
        details += f"• Filename: {candidate.get('filename', 'N/A')}\n\n"

        if candidate.get("skills"):
            details += f"**Skills:**\n{candidate['skills']}\n\n"

        if candidate.get("experience"):
            details += f"**Experience:**\n{candidate['experience']}\n\n"

        if candidate.get("education"):
            details += f"**Education:**\n{candidate['education']}\n\n"

        if candidate.get("error_message"):
            details += f"**Error Message:**\n{candidate['error_message']}\n\n"

        return details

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

    def get_database_stats(self) -> str:
        """Get database statistics"""
        stats = self.db.get_stats()

        result = "**Database Statistics:**\n\n"
        for key, value in stats.items():
            result += f"• {key.title()}: {value}\n"

        return result


def create_gradio_interface():
    """Create the Gradio interface"""
    app = CandidateFilterApp()

    with gr.Blocks(title="HR Resume Filter", theme=gr.themes.Soft()) as interface:
        gr.Markdown("# 🔍 HR Resume Filter")
        gr.Markdown(
            "Filter and search through candidate resumes with various criteria."
        )

        with gr.Tab("🔎 Search & Filter"):
            with gr.Row():
                with gr.Column(scale=2):
                    keyword_search = gr.Textbox(
                        label="🔍 Keyword Search",
                        placeholder="Search across all fields (name, email, skills, experience, education)...",
                        info="Leave empty to search all candidates",
                    )

                    with gr.Row():
                        name_filter = gr.Textbox(
                            label="👤 Name Filter",
                            placeholder="Filter by candidate name...",
                        )
                        email_filter = gr.Textbox(
                            label="📧 Email Filter", placeholder="Filter by email..."
                        )

                    with gr.Row():
                        skills_filter = gr.Textbox(
                            label="🛠️ Skills Filter",
                            placeholder="Filter by specific skills...",
                        )
                        status_filter = gr.Dropdown(
                            choices=["all", "success", "error", "pending"],
                            value="all",
                            label="📊 Status Filter",
                        )

                    with gr.Row():
                        experience_filter = gr.Textbox(
                            label="💼 Experience Filter",
                            placeholder="Filter by experience keywords...",
                        )
                        education_filter = gr.Textbox(
                            label="🎓 Education Filter",
                            placeholder="Filter by education keywords...",
                        )

                    search_btn = gr.Button(
                        "🔍 Search Candidates", variant="primary", size="lg"
                    )
                    clear_btn = gr.Button("🗑️ Clear Filters", variant="secondary")

            with gr.Column(scale=1):
                results_display = gr.Markdown(
                    value="Enter search criteria and click 'Search Candidates' to see results.",
                    label="Search Results",
                )

        with gr.Tab("📊 Database Statistics"):
            stats_btn = gr.Button("📈 Get Statistics", variant="primary")
            stats_display = gr.Markdown(label="Database Statistics")

        with gr.Tab("📋 Export Results"):
            export_btn = gr.Button("📤 Export to CSV", variant="primary")
            export_display = gr.File(label="Download CSV")

        # Event handlers
        def search_candidates(
            keyword, skills, experience, education, status, name, email
        ):
            candidates = app.filter_candidates(
                keyword=keyword,
                skills_filter=skills,
                experience_filter=experience,
                education_filter=education,
                status_filter=status,
                name_filter=name,
                email_filter=email,
            )
            return app.format_candidate_display(candidates)

        def get_stats():
            return app.get_database_stats()

        def export_results(keyword, skills, experience, education, status, name, email):
            candidates = app.filter_candidates(
                keyword=keyword,
                skills_filter=skills,
                experience_filter=experience,
                education_filter=education,
                status_filter=status,
                name_filter=name,
                email_filter=email,
            )
            csv_content = app.export_filtered_results(candidates)

            # Save to temporary file
            import tempfile
            import os

            temp_file = tempfile.NamedTemporaryFile(
                mode="w", suffix=".csv", delete=False
            )
            temp_file.write(csv_content)
            temp_file.close()

            return temp_file.name

        def clear_filters():
            return "", "", "", "", "all", "", ""

        # Connect events
        search_btn.click(
            fn=search_candidates,
            inputs=[
                keyword_search,
                skills_filter,
                experience_filter,
                education_filter,
                status_filter,
                name_filter,
                email_filter,
            ],
            outputs=results_display,
        )

        clear_btn.click(
            fn=clear_filters,
            outputs=[
                keyword_search,
                skills_filter,
                experience_filter,
                education_filter,
                status_filter,
                name_filter,
                email_filter,
            ],
        )

        stats_btn.click(fn=get_stats, outputs=stats_display)

        export_btn.click(
            fn=export_results,
            inputs=[
                keyword_search,
                skills_filter,
                experience_filter,
                education_filter,
                status_filter,
                name_filter,
                email_filter,
            ],
            outputs=export_display,
        )

    return interface


if __name__ == "__main__":
    # Create and launch the interface
    interface = create_gradio_interface()
    interface.launch(
        server_name="0.0.0.0", server_port=7860, share=False, show_error=True
    )
