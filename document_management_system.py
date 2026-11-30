import json
import os
from datetime import date

CATEGORIES = ["Academic", "Personal", "Official", "Financial", "Other"]
DATA_FILE = "documents.json"


class Document:
    def __init__(self, doc_id, title, category, description, doc_date=None):
        self.doc_id = doc_id
        self.title = title
        self.category = category
        self.description = description
        self.doc_date = doc_date if doc_date else str(date.today())

    def to_dict(self):
        return {
            "doc_id": self.doc_id,
            "title": self.title,
            "category": self.category,
            "description": self.description,
            "doc_date": self.doc_date,
        }

    @staticmethod
    def from_dict(data):
        return Document(
            data["doc_id"],
            data["title"],
            data["category"],
            data["description"],
            data["doc_date"],
        )

    def display(self):
        print("-" * 50)
        print(f"ID          : {self.doc_id}")
        print(f"Title       : {self.title}")
        print(f"Category    : {self.category}")
        print(f"Description : {self.description}")
        print(f"Date        : {self.doc_date}")
        print("-" * 50)


class DocumentManager:
    def __init__(self, filename=DATA_FILE):
        self.filename = filename
        self.documents = []
        self.load_from_file()

    def load_from_file(self):
        if not os.path.exists(self.filename):
            return
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                records = json.load(file)
            self.documents = [Document.from_dict(record) for record in records]
        except (json.JSONDecodeError, KeyError):
            print("Warning: the data file is damaged. Starting with an empty list.")
            self.documents = []

    def save_to_file(self):
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump([doc.to_dict() for doc in self.documents], file, indent=4)

    def generate_id(self):
        if not self.documents:
            return 1
        return max(doc.doc_id for doc in self.documents) + 1

    def find_by_id(self, doc_id):
        for doc in self.documents:
            if doc.doc_id == doc_id:
                return doc
        return None

    def add_document(self, title, category, description):
        document = Document(self.generate_id(), title, category, description)
        self.documents.append(document)
        self.save_to_file()
        return document

    def view_all(self):
        if not self.documents:
            print("No documents found.")
            return
        for doc in self.documents:
            doc.display()
        print(f"Total documents: {len(self.documents)}")

    def search_by_title(self, keyword):
        keyword = keyword.lower()
        return [doc for doc in self.documents if keyword in doc.title.lower()]

    def search_by_category(self, category):
        return [doc for doc in self.documents if doc.category == category]

    def update_document(self, doc_id, title=None, category=None, description=None):
        document = self.find_by_id(doc_id)
        if document is None:
            return False
        if title:
            document.title = title
        if category:
            document.category = category
        if description:
            document.description = description
        self.save_to_file()
        return True

    def delete_document(self, doc_id):
        document = self.find_by_id(doc_id)
        if document is None:
            return False
        self.documents.remove(document)
        self.save_to_file()
        return True


def read_text(prompt, allow_empty=False):
    while True:
        value = input(prompt).strip()
        if value or allow_empty:
            return value
        print("This field cannot be empty. Please try again.")


def read_number(prompt):
    while True:
        value = input(prompt).strip()
        if value.isdigit():
            return int(value)
        print("Please enter a valid number.")


def choose_category(allow_empty=False):
    print("Categories:")
    for index, name in enumerate(CATEGORIES, start=1):
        print(f"  {index}. {name}")
    while True:
        choice = input("Choose a category number: ").strip()
        if allow_empty and choice == "":
            return None
        if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):
            return CATEGORIES[int(choice) - 1]
        print("Invalid choice. Please try again.")


def show_results(results):
    if not results:
        print("No matching documents found.")
        return
    for doc in results:
        doc.display()
    print(f"Matches found: {len(results)}")


def add_menu(manager):
    print("\n--- Add New Document ---")
    title = read_text("Title: ")
    category = choose_category()
    description = read_text("Description: ")
    document = manager.add_document(title, category, description)
    print(f"Document added successfully with ID {document.doc_id}.")


def search_menu(manager):
    print("\n--- Search Documents ---")
    print("1. Search by ID")
    print("2. Search by title")
    print("3. Search by category")
    choice = input("Enter your choice: ").strip()
    if choice == "1":
        doc_id = read_number("Enter document ID: ")
        document = manager.find_by_id(doc_id)
        show_results([document] if document else [])
    elif choice == "2":
        keyword = read_text("Enter title or keyword: ")
        show_results(manager.search_by_title(keyword))
    elif choice == "3":
        category = choose_category()
        show_results(manager.search_by_category(category))
    else:
        print("Invalid choice.")


def update_menu(manager):
    print("\n--- Update Document ---")
    doc_id = read_number("Enter document ID to update: ")
    document = manager.find_by_id(doc_id)
    if document is None:
        print("Document not found.")
        return
    document.display()
    print("Leave a field empty to keep its current value.")
    title = read_text("New title: ", allow_empty=True)
    print("New category (press Enter to skip):")
    category = choose_category(allow_empty=True)
    description = read_text("New description: ", allow_empty=True)
    manager.update_document(doc_id, title, category, description)
    print("Document updated successfully.")


def delete_menu(manager):
    print("\n--- Delete Document ---")
    doc_id = read_number("Enter document ID to delete: ")
    document = manager.find_by_id(doc_id)
    if document is None:
        print("Document not found.")
        return
    document.display()
    confirm = input("Are you sure you want to delete this document? (y/n): ").strip().lower()
    if confirm == "y":
        manager.delete_document(doc_id)
        print("Document deleted successfully.")
    else:
        print("Deletion cancelled.")


def main():
    manager = DocumentManager()
    while True:
        print("\n" + "=" * 50)
        print("        DOCUMENT MANAGEMENT SYSTEM")
        print("=" * 50)
        print("1. Add Document")
        print("2. View All Documents")
        print("3. Search Documents")
        print("4. Update Document")
        print("5. Delete Document")
        print("6. View Documents by Category")
        print("0. Exit")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_menu(manager)
        elif choice == "2":
            print("\n--- All Documents ---")
            manager.view_all()
        elif choice == "3":
            search_menu(manager)
        elif choice == "4":
            update_menu(manager)
        elif choice == "5":
            delete_menu(manager)
        elif choice == "6":
            print("\n--- View by Category ---")
            category = choose_category()
            show_results(manager.search_by_category(category))
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
