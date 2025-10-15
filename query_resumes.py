#!/usr/bin/env python3
import argparse
import csv
import sys
from typing import List, Dict, Any
from tabulate import tabulate
from database import ResumeDatabase


class ResumeQuery:
    def __init__(self, db_path: str = "resumes.db"):
        self.db = ResumeDatabase(db_path)

    def list_all_resumes(self, limit: int = None) -> None:
        """Display all resumes in a formatted table"""
        resumes = self.db.get_all_resumes()

        if not resumes:
            print("No resumes found in database.")
            return

        if limit:
            resumes = resumes[:limit]

        # Prepare data for table display
        table_data = []
        for resume in resumes:
            table_data.append(
                [
                    resume["id"],
                    resume["filename"],
                    resume["name"] or "N/A",
                    resume["email"] or "N/A",
                    resume["phone"] or "N/A",
                    resume["status"],
                    resume["processed_date"],
                ]
            )

        headers = [
            "ID",
            "Filename",
            "Name",
            "Email",
            "Phone",
            "Status",
            "Processed Date",
        ]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))
        print(f"\nTotal resumes: {len(resumes)}")

    def search_resumes(self, keyword: str, field: str = None) -> None:
        """Search resumes by keyword"""
        results = self.db.search_resumes(keyword, field)

        if not results:
            print(f"No resumes found matching '{keyword}'")
            return

        print(f"Found {len(results)} resume(s) matching '{keyword}':")
        print("-" * 80)

        for resume in results:
            print(f"\nID: {resume['id']}")
            print(f"Filename: {resume['filename']}")
            print(f"Name: {resume['name'] or 'N/A'}")
            print(f"Email: {resume['email'] or 'N/A'}")
            print(f"Phone: {resume['phone'] or 'N/A'}")
            print(f"Status: {resume['status']}")

            if resume["skills"]:
                print(f"Skills: {resume['skills']}")

            if resume["experience"]:
                print(f"Experience: {resume['experience'][:200]}...")

            if resume["education"]:
                print(f"Education: {resume['education'][:200]}...")

            print("-" * 80)

    def filter_by_status(self, status: str) -> None:
        """Filter resumes by status"""
        results = self.db.get_resumes_by_status(status)

        if not results:
            print(f"No resumes found with status '{status}'")
            return

        print(f"Resumes with status '{status}':")
        print("-" * 50)

        for resume in results:
            print(
                f"ID: {resume['id']} | {resume['filename']} | {resume['name'] or 'N/A'}"
            )
            if resume["error_message"]:
                print(f"  Error: {resume['error_message']}")

    def show_resume_details(self, resume_id: int) -> None:
        """Show detailed information for a specific resume"""
        resume = self.db.get_resume(resume_id)

        if not resume:
            print(f"Resume with ID {resume_id} not found.")
            return

        print(f"\nDetailed Resume Information (ID: {resume_id})")
        print("=" * 60)
        print(f"Filename: {resume['filename']}")
        print(f"Name: {resume['name'] or 'N/A'}")
        print(f"Email: {resume['email'] or 'N/A'}")
        print(f"Phone: {resume['phone'] or 'N/A'}")
        print(f"Status: {resume['status']}")
        print(f"Processed Date: {resume['processed_date']}")

        if resume["error_message"]:
            print(f"Error Message: {resume['error_message']}")

        if resume["skills"]:
            print(f"\nSkills: {resume['skills']}")

        if resume["experience"]:
            print(f"\nExperience:\n{resume['experience']}")

        if resume["education"]:
            print(f"\nEducation:\n{resume['education']}")

        if resume["raw_text"]:
            print(f"\nRaw Text (first 500 characters):\n{resume['raw_text'][:500]}...")

    def export_to_csv(self, output_file: str = "resumes_export.csv") -> None:
        """Export all resumes to CSV file"""
        resumes = self.db.get_all_resumes()

        if not resumes:
            print("No resumes to export.")
            return

        with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
            fieldnames = [
                "id",
                "filename",
                "name",
                "email",
                "phone",
                "skills",
                "experience",
                "education",
                "status",
                "processed_date",
                "error_message",
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()
            for resume in resumes:
                # Clean up the data for CSV
                csv_row = {field: resume.get(field, "") for field in fieldnames}
                writer.writerow(csv_row)

        print(f"Exported {len(resumes)} resumes to {output_file}")

    def show_stats(self) -> None:
        """Show database statistics"""
        stats = self.db.get_stats()

        print("\nDatabase Statistics:")
        print("=" * 30)
        for status, count in stats.items():
            print(f"{status.title()}: {count}")

    def interactive_mode(self) -> None:
        """Interactive command-line interface"""
        print("\nResume Query Tool - Interactive Mode")
        print("=" * 40)

        while True:
            print("\nAvailable commands:")
            print("1. list - List all resumes")
            print("2. search <keyword> [field] - Search resumes")
            print("3. filter <status> - Filter by status")
            print("4. details <id> - Show resume details")
            print("5. export [filename] - Export to CSV")
            print("6. stats - Show statistics")
            print("7. quit - Exit")

            try:
                command = input("\nEnter command: ").strip().split()

                if not command:
                    continue

                cmd = command[0].lower()

                if cmd == "quit" or cmd == "exit":
                    break
                elif cmd == "list":
                    limit = int(command[1]) if len(command) > 1 else None
                    self.list_all_resumes(limit)
                elif cmd == "search":
                    if len(command) < 2:
                        print("Usage: search <keyword> [field]")
                        continue
                    keyword = command[1]
                    field = command[2] if len(command) > 2 else None
                    self.search_resumes(keyword, field)
                elif cmd == "filter":
                    if len(command) < 2:
                        print("Usage: filter <status>")
                        continue
                    self.filter_by_status(command[1])
                elif cmd == "details":
                    if len(command) < 2:
                        print("Usage: details <id>")
                        continue
                    try:
                        resume_id = int(command[1])
                        self.show_resume_details(resume_id)
                    except ValueError:
                        print("Invalid resume ID")
                elif cmd == "export":
                    filename = command[1] if len(command) > 1 else "resumes_export.csv"
                    self.export_to_csv(filename)
                elif cmd == "stats":
                    self.show_stats()
                else:
                    print("Unknown command. Type 'quit' to exit.")

            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                print(f"Error: {e}")


def main():
    parser = argparse.ArgumentParser(description="Query and manage resume database")
    parser.add_argument("--db", default="resumes.db", help="Database file path")
    parser.add_argument(
        "--interactive", "-i", action="store_true", help="Start interactive mode"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # List command
    list_parser = subparsers.add_parser("list", help="List all resumes")
    list_parser.add_argument("--limit", type=int, help="Limit number of results")

    # Search command
    search_parser = subparsers.add_parser("search", help="Search resumes")
    search_parser.add_argument("keyword", help="Search keyword")
    search_parser.add_argument("--field", help="Search in specific field")

    # Filter command
    filter_parser = subparsers.add_parser("filter", help="Filter by status")
    filter_parser.add_argument("status", help="Status to filter by")

    # Details command
    details_parser = subparsers.add_parser("details", help="Show resume details")
    details_parser.add_argument("id", type=int, help="Resume ID")

    # Export command
    export_parser = subparsers.add_parser("export", help="Export to CSV")
    export_parser.add_argument(
        "--output", default="resumes_export.csv", help="Output filename"
    )

    # Stats command
    subparsers.add_parser("stats", help="Show statistics")

    args = parser.parse_args()

    query = ResumeQuery(args.db)

    if args.interactive or not args.command:
        query.interactive_mode()
    elif args.command == "list":
        query.list_all_resumes(args.limit)
    elif args.command == "search":
        query.search_resumes(args.keyword, args.field)
    elif args.command == "filter":
        query.filter_by_status(args.status)
    elif args.command == "details":
        query.show_resume_details(args.id)
    elif args.command == "export":
        query.export_to_csv(args.output)
    elif args.command == "stats":
        query.show_stats()


if __name__ == "__main__":
    main()
