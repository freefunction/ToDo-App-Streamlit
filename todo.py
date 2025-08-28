import streamlit as st
import datetime
import json

st.set_page_config(page_title="Todo App", page_icon="✅", layout="wide")

class Todo:
    def __init__(self, title, category, deadline, priority, completed=False):
        self.title = title
        self.category = category
        self.deadline = deadline
        self.priority = priority
        self.completed = completed

    def to_dict(self):
        deadline_iso = None
        if isinstance(self.deadline, (datetime.date, datetime.datetime)):
            deadline_iso = self.deadline.isoformat()
        return {
            "title": self.title,
            "category": self.category,
            "deadline": deadline_iso,
            "priority": self.priority,
            "completed": self.completed
        }

    @staticmethod
    def from_dict(data):
        deadline = None
        if data.get("deadline"):
            try:
                deadline = datetime.date.fromisoformat(data["deadline"])
            except (TypeError, ValueError):
                deadline = None
        return Todo(
            data.get("title", ""),
            data.get("category", ""),
            deadline,
            data.get("priority", "Low"),
            data.get("completed", False)
        )

def save_todos(todos):
    todo_list = []
    for todo in todos:
        todo_list.append(todo.to_dict())
    with open("todos.json", "w") as f:
        json.dump(todo_list, f, indent=4)

def load_todos():
    try:
        with open("todos.json", "r") as f:
            data = json.load(f)
            return [Todo.from_dict(item) for item in data]
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def main():
    st.title("✅ Todo App")

    if 'todos' not in st.session_state:
        st.session_state.todos = load_todos()

    # Sidebar for filtering, sorting, search, and theme
    st.sidebar.header("Options")
    dark_mode = st.sidebar.checkbox("Dark Mode", value=False)
    if dark_mode:
        with open("style.css") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

    st.sidebar.header("Filter, Sort, and Search")
    search_query = st.sidebar.text_input("Search by title or category")
    filter_category = st.sidebar.multiselect("Filter by category", list(set([todo.category for todo in st.session_state.todos if todo.category])))
    filter_status = st.sidebar.radio("Filter by status", ["All", "Completed", "Incomplete"], index=0)
    sort_by = st.sidebar.selectbox("Sort by", ["Deadline", "Priority"])
    sort_order = st.sidebar.radio("Sort order", ["Ascending", "Descending"], index=0)

    with st.expander("Add a new todo", expanded=True):
        new_todo = st.text_input("Title:")
        category = st.text_input("Category:")
        deadline = st.date_input("Deadline:", datetime.date.today())
        priority = st.selectbox("Priority:", ["Low", "Medium", "High"])

        if st.button("Add Todo"):
            if new_todo:
                st.session_state.todos.append(Todo(new_todo, category, deadline, priority))
                save_todos(st.session_state.todos)
                st.success("Todo added successfully.")
                st.rerun()
            else:
                st.warning("Please enter a todo title.")

    # Search and filtering logic
    filtered_todos = st.session_state.todos
    if search_query:
        filtered_todos = [todo for todo in filtered_todos if search_query.lower() in todo.title.lower() or search_query.lower() in todo.category.lower()]
    if filter_category:
        filtered_todos = [todo for todo in filtered_todos if todo.category in filter_category]
    if filter_status == "Completed":
        filtered_todos = [todo for todo in filtered_todos if todo.completed]
    elif filter_status == "Incomplete":
        filtered_todos = [todo for todo in filtered_todos if not todo.completed]

    # Sorting logic
    reverse = (sort_order == "Descending")
    if sort_by == "Deadline":
        filtered_todos = sorted(filtered_todos, key=lambda x: x.deadline if x.deadline else datetime.date.max, reverse=reverse)
    elif sort_by == "Priority":
        priority_map_sort = {"Low": 0, "Medium": 1, "High": 2}
        filtered_todos = sorted(filtered_todos, key=lambda x: priority_map_sort.get(x.priority, 0), reverse=reverse)

    st.header("All Todos")

    if not filtered_todos:
        st.info("No todos match the current filters.")
    else:
        priority_map = {"Low": "✅", "Medium": "⚠️", "High": "🚩"}
        for i, todo in enumerate(filtered_todos):
            col1, col2, col3, col4, col5, col6, col7 = st.columns([0.5, 2, 1, 1, 1, 0.5, 0.5])
            with col1:
                checkbox = st.checkbox("", value=todo.completed, key=f"todo_{i}")
                if checkbox != todo.completed:
                    # Find the original index of the todo
                    original_index = st.session_state.todos.index(todo)
                    st.session_state.todos[original_index].completed = checkbox
                    save_todos(st.session_state.todos)
                    st.rerun()
            with col2:
                st.write(todo.title)
            with col3:
                st.write(todo.category)
            with col4:
                if todo.deadline:
                    st.write(todo.deadline.strftime("%Y-%m-%d"))
                else:
                    st.write("No deadline")
            with col5:
                st.write(f"{priority_map.get(todo.priority, '')} {todo.priority}")
            with col6:
                if st.button("✏️", key=f"edit_{i}"):
                    original_index = st.session_state.todos.index(todo)
                    st.session_state.edit_index = original_index
            with col7:
                if st.button("🗑️", key=f"delete_{i}"):
                    original_index = st.session_state.todos.index(todo)
                    if 'edit_index' in st.session_state and st.session_state.edit_index == original_index:
                        st.session_state.edit_index = None
                    del st.session_state.todos[original_index]
                    save_todos(st.session_state.todos)
                    st.rerun()

    if 'edit_index' in st.session_state and st.session_state.edit_index is not None:
        i = st.session_state.edit_index
        if i < len(st.session_state.todos):
            todo = st.session_state.todos[i]
            with st.expander("Edit Todo", expanded=True):
                new_title = st.text_input("Title", value=todo.title, key=f"edit_title_{i}")
                new_category = st.text_input("Category", value=todo.category, key=f"edit_category_{i}")
                new_deadline = st.date_input("Deadline", value=todo.deadline if todo.deadline else datetime.date.today(), key=f"edit_deadline_{i}")
                new_priority = st.selectbox("Priority", ["Low", "Medium", "High"], index=["Low", "Medium", "High"].index(todo.priority), key=f"edit_priority_{i}")

                if st.button("Save", key=f"save_{i}"):
                    st.session_state.todos[i] = Todo(new_title, new_category, new_deadline, new_priority)
                    save_todos(st.session_state.todos)
                    st.session_state.edit_index = None
                    st.rerun()
        else:
            st.session_state.edit_index = None

if __name__ == "__main__":
    main()
