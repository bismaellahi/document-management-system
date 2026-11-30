import json
import os
import tkinter as tk
from datetime import date
from tkinter import ttk, messagebox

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

    def search(self, mode, value):
        value = value.strip().lower()
        results = []
        for doc in self.documents:
            if mode == "Title" and value in doc.title.lower():
                results.append(doc)
            elif mode == "ID" and value == str(doc.doc_id):
                results.append(doc)
            elif mode == "Category" and value == doc.category.lower():
                results.append(doc)
        return results

    def update_document(self, doc_id, title, category, description):
        document = self.find_by_id(doc_id)
        if document is None:
            return False
        document.title = title
        document.category = category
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


class DocumentApp:
    def __init__(self, root):
        self.root = root
        self.manager = DocumentManager()
        self.selected_id = None

        self.root.title("Document Management System")
        self.root.geometry("900x600")
        self.root.minsize(800, 520)

        self.title_var = tk.StringVar()
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        self.search_mode_var = tk.StringVar(value="Title")
        self.search_value_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready")

        self.build_header()
        self.build_search_bar()
        self.build_table()
        self.build_form()
        self.build_status_bar()
        self.refresh_table(self.manager.documents)

    def build_header(self):
        header = tk.Frame(self.root, bg="#1f3a5f")
        header.pack(fill="x")
        tk.Label(
            header,
            text="Document Management System",
            font=("Segoe UI", 16, "bold"),
            bg="#1f3a5f",
            fg="white",
            pady=10,
        ).pack()

    def build_search_bar(self):
        frame = ttk.Frame(self.root, padding=(10, 10, 10, 0))
        frame.pack(fill="x")

        ttk.Label(frame, text="Search by:").pack(side="left")
        ttk.Combobox(
            frame,
            textvariable=self.search_mode_var,
            values=["Title", "ID", "Category"],
            state="readonly",
            width=10,
        ).pack(side="left", padx=5)

        entry = ttk.Entry(frame, textvariable=self.search_value_var, width=30)
        entry.pack(side="left", padx=5)
        entry.bind("<Return>", lambda event: self.search_documents())

        ttk.Button(frame, text="Search", command=self.search_documents).pack(side="left", padx=5)
        ttk.Button(frame, text="Show All", command=self.show_all).pack(side="left", padx=5)

    def build_table(self):
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill="both", expand=True)

        columns = ("id", "title", "category", "description", "date")
        self.table = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
        headings = {
            "id": ("ID", 50),
            "title": ("Title", 200),
            "category": ("Category", 100),
            "description": ("Description", 340),
            "date": ("Date", 100),
        }
        for column, (text, width) in headings.items():
            self.table.heading(column, text=text)
            self.table.column(column, width=width, anchor="w")
        self.table.column("id", anchor="center")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.table.bind("<<TreeviewSelect>>", self.on_row_selected)

    def build_form(self):
        frame = ttk.LabelFrame(self.root, text="Document Details", padding=10)
        frame.pack(fill="x", padx=10, pady=(0, 5))

        ttk.Label(frame, text="Title:").grid(row=0, column=0, sticky="w", pady=3)
        ttk.Entry(frame, textvariable=self.title_var, width=40).grid(row=0, column=1, sticky="w", padx=5)

        ttk.Label(frame, text="Category:").grid(row=0, column=2, sticky="w", padx=(20, 0))
        ttk.Combobox(
            frame,
            textvariable=self.category_var,
            values=CATEGORIES,
            state="readonly",
            width=15,
        ).grid(row=0, column=3, sticky="w", padx=5)

        ttk.Label(frame, text="Description:").grid(row=1, column=0, sticky="nw", pady=3)
        self.description_box = tk.Text(frame, height=3, width=60)
        self.description_box.grid(row=1, column=1, columnspan=3, sticky="w", padx=5, pady=3)

        buttons = ttk.Frame(frame)
        buttons.grid(row=2, column=0, columnspan=4, pady=(8, 0), sticky="w")
        ttk.Button(buttons, text="Add", command=self.add_document).pack(side="left", padx=3)
        ttk.Button(buttons, text="Update", command=self.update_document).pack(side="left", padx=3)
        ttk.Button(buttons, text="Delete", command=self.delete_document).pack(side="left", padx=3)
        ttk.Button(buttons, text="Clear", command=self.clear_form).pack(side="left", padx=3)

    def build_status_bar(self):
        ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief="sunken",
            anchor="w",
            padding=(8, 3),
        ).pack(fill="x", side="bottom")

    def refresh_table(self, documents):
        for row in self.table.get_children():
            self.table.delete(row)
        for doc in documents:
            self.table.insert(
                "",
                "end",
                iid=str(doc.doc_id),
                values=(doc.doc_id, doc.title, doc.category, doc.description, doc.doc_date),
            )
        self.status_var.set(f"Showing {len(documents)} document(s)")

    def read_form(self):
        title = self.title_var.get().strip()
        category = self.category_var.get()
        description = self.description_box.get("1.0", "end").strip()
        if not title or not description:
            messagebox.showwarning("Missing information", "Title and description cannot be empty.")
            return None
        return title, category, description

    def clear_form(self):
        self.selected_id = None
        self.title_var.set("")
        self.category_var.set(CATEGORIES[0])
        self.description_box.delete("1.0", "end")
        for item in self.table.selection():
            self.table.selection_remove(item)

    def on_row_selected(self, event):
        selection = self.table.selection()
        if not selection:
            return
        document = self.manager.find_by_id(int(selection[0]))
        if document is None:
            return
        self.selected_id = document.doc_id
        self.title_var.set(document.title)
        self.category_var.set(document.category)
        self.description_box.delete("1.0", "end")
        self.description_box.insert("1.0", document.description)

    def add_document(self):
        data = self.read_form()
        if data is None:
            return
        document = self.manager.add_document(*data)
        self.refresh_table(self.manager.documents)
        self.clear_form()
        self.status_var.set(f"Document added with ID {document.doc_id}")

    def update_document(self):
        if self.selected_id is None:
            messagebox.showinfo("No selection", "Select a document from the table first.")
            return
        data = self.read_form()
        if data is None:
            return
        self.manager.update_document(self.selected_id, *data)
        self.refresh_table(self.manager.documents)
        self.clear_form()
        self.status_var.set("Document updated successfully")

    def delete_document(self):
        if self.selected_id is None:
            messagebox.showinfo("No selection", "Select a document from the table first.")
            return
        if not messagebox.askyesno("Confirm delete", "Are you sure you want to delete this document?"):
            return
        self.manager.delete_document(self.selected_id)
        self.refresh_table(self.manager.documents)
        self.clear_form()
        self.status_var.set("Document deleted successfully")

    def search_documents(self):
        value = self.search_value_var.get()
        if not value.strip():
            messagebox.showinfo("Search", "Enter something to search for.")
            return
        results = self.manager.search(self.search_mode_var.get(), value)
        self.refresh_table(results)
        if not results:
            self.status_var.set("No matching documents found")

    def show_all(self):
        self.search_value_var.set("")
        self.refresh_table(self.manager.documents)


def main():
    root = tk.Tk()
    DocumentApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
