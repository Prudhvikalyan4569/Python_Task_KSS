import { animate, stagger, inView } from "https://cdn.jsdelivr.net/npm/motion@12.23.24/+esm";

const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const $ = (id) => document.getElementById(id);
const formFields = ["name", "age", "course", "email", "phone", "address"];
let editingId = null;
let cachedStudents = [];
let toastTimer;

const pageConfig = {
    "/": { id: "home", title: "Home", element: "homePage" },
    "/home": { id: "home", title: "Home", element: "homePage" },
    "/add-student": { id: "add-student", title: "Add Student", element: "addPage" },
    "/view-students": { id: "view-students", title: "View Students", element: "studentsPage" },
    "/dashboard": { id: "dashboard", title: "Dashboard", element: "dashboardPage" }
};

async function api(url, method = "GET", body) {
    const response = await fetch(url, {
        method,
        headers: { "Content-Type": "application/json" },
        body: body ? JSON.stringify(body) : undefined
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || data.message || "Something went wrong. Please try again.");
    return data;
}

function showToast(message) {
    const toast = $("toast");
    toast.textContent = message;
    toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove("show"), 2800);
}

function showMessage(elementId, message, isError = true) {
    const element = $(elementId);
    if (!element) return;
    element.textContent = message;
    element.style.color = isError ? "#c05f58" : "#579775";
}

function navigate(path) {
    if (!pageConfig[path]) path = "/";
    if (window.location.pathname !== path) history.pushState({}, "", path);
    renderPage();
    $("sidebar").classList.remove("open");
}

function renderPage() {
    const current = pageConfig[window.location.pathname] || pageConfig["/"];
    Object.values(pageConfig).forEach(page => {
        const element = $(page.element);
        if (element) element.hidden = true;
    });
    $(current.element).hidden = false;
    $("pageTitle").textContent = current.title;
    document.title = `${current.title} | Student Management System`;
    document.querySelectorAll(".nav-link").forEach(link => {
        link.classList.toggle("active", link.dataset.page === current.id);
    });

    if (current.id === "add-student" && editingId === null) resetForm();
    if (current.id === "view-students") loadStudents();
    if (current.id === "dashboard") loadDashboard();
    if (window.lucide) lucide.createIcons();
    animatePage(current.element);
}

function animatePage(pageId) {
    if (reduceMotion) return;
    const page = $(pageId);
    if (!page) return;
    animate(page, { opacity: [0, 1], y: [18, 0], scale: [0.99, 1] }, {
        duration: 0.48, ease: [0.22, 1, 0.36, 1]
    });
    const items = page.querySelectorAll('.page-heading, .panel, .stat-card, .home-hero');
    if (items.length) {
        animate([...items], { opacity: [0, 1], y: [22, 0] }, {
            duration: 0.55, delay: stagger(0.075), ease: [0.22, 1, 0.36, 1]
        });
    }
    const heroArt = page.querySelector('.hero-art');
    if (heroArt) {
        animate(heroArt, { y: [0, -9, 0], rotate: [0, -1.2, 0] }, {
            duration: 4.8, repeat: Infinity, ease: 'easeInOut'
        });
    }
}

async function fetchStudents() {
    cachedStudents = await api("/students");
    return cachedStudents;
}

function resetForm() {
    editingId = null;
    $("studentForm").reset();
    $("formHeading").textContent = "Add Student";
    // Lucide replaces <i> placeholders with <svg> elements. Rebuild the
    // button markup instead of querying an <i> that may no longer exist.
    $("saveButton").innerHTML = '<i data-lucide="user-plus"></i><span>Add Student</span>';
    $("cancelButton").hidden = true;
    showMessage("formMessage", "", false);
    if (window.lucide) lucide.createIcons();
}

function studentPayload() {
    const data = {};
    formFields.forEach(field => data[field] = $(field).value.trim());
    return data;
}

$("studentForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    const saveButton = $("saveButton");
    saveButton.disabled = true;
    try {
        const payload = studentPayload();
        const url = editingId === null ? "/students" : `/students/${editingId}`;
        await api(url, editingId === null ? "POST" : "PUT", payload);
        const message = editingId === null ? "Student added successfully." : "Student details updated.";
        resetForm();
        showToast(message);
        navigate("/view-students");
    } catch (error) {
        showMessage("formMessage", error.message);
    } finally {
        saveButton.disabled = false;
    }
});

$("cancelButton").addEventListener("click", resetForm);

async function loadStudents() {
    const tbody = $("studentTableBody");
    tbody.innerHTML = '<tr><td colspan="5" class="loading-cell">Loading students...</td></tr>';
    try {
        await fetchStudents();
        renderStudentRows(cachedStudents);
        $("studentCount").textContent = cachedStudents.length;
        showMessage("listMessage", "");
    } catch (error) {
        tbody.innerHTML = `<tr><td colspan="5" class="empty-cell">${escapeHtml(error.message)}</td></tr>`;
    }
}

function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
    })[char]);
}

function renderStudentRows(students) {
    const tbody = $("studentTableBody");
    tbody.replaceChildren();
    if (!students.length) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-cell">No students found. Add a student to get started.</td></tr>';
        return;
    }
    students.forEach(student => {
        const row = document.createElement("tr");
        const initials = (student.name || "S").trim().split(/\s+/).slice(0, 2).map(part => part[0]).join("").toUpperCase();
        row.innerHTML = `
            <td><div class="student-cell"><span class="student-avatar">${escapeHtml(initials)}</span>
                <div><div class="student-name">${escapeHtml(student.name)}</div>
                <div class="student-email">${escapeHtml(student.email || "No email added")}</div></div></div></td>
            <td>${escapeHtml(student.age)}</td>
            <td><span class="course-chip">${escapeHtml(student.course)}</span></td>
            <td>${escapeHtml(student.phone || "—")}</td>
            <td><div class="row-actions">
                <button class="icon-action edit-action" type="button" title="Edit student" aria-label="Edit ${escapeHtml(student.name)}" data-action="edit" data-id="${student.id}"><i data-lucide="pencil"></i></button>
                <button class="icon-action delete-action" type="button" title="Delete student" aria-label="Delete ${escapeHtml(student.name)}" data-action="delete" data-id="${student.id}"><i data-lucide="trash-2"></i></button>
            </div></td>`;
        tbody.appendChild(row);
    });
    if (window.lucide) lucide.createIcons();
}

$("studentTableBody").addEventListener("click", async (event) => {
    const button = event.target.closest("button[data-action]");
    if (!button) return;
    const student = cachedStudents.find(item => String(item.id) === button.dataset.id);
    if (!student) return;
    if (button.dataset.action === "edit") {
        editingId = student.id;
        formFields.forEach(field => $(field).value = student[field] ?? "");
        $("formHeading").textContent = "Edit Student";
        // Rebuild icon markup because lucide.createIcons() converts <i> to <svg>.
        $("saveButton").innerHTML = '<i data-lucide="save"></i><span>Save Changes</span>';
        $("cancelButton").hidden = false;
        navigate("/add-student");
        if (window.lucide) lucide.createIcons();
        $("name").focus();
        return;
    }
    if (button.dataset.action === "delete") {
        if (!window.confirm(`Are you sure you want to delete ${student.name}? This cannot be undone.`)) return;
        button.disabled = true;
        try {
            await api(`/students/${student.id}`, "DELETE");
            showToast("Student deleted successfully.");
            await loadStudents();
        } catch (error) {
            showMessage("listMessage", error.message);
            button.disabled = false;
        }
    }
});

$("searchInput").addEventListener("input", () => {
    const term = $("searchInput").value.trim().toLowerCase();
    const filtered = cachedStudents.filter(student =>
        [student.name, student.course, student.email, student.phone, student.address]
            .some(value => String(value || "").toLowerCase().includes(term))
    );
    renderStudentRows(filtered);
});

async function loadDashboard() {
    try {
        const students = await fetchStudents();
        const courses = new Set(students.map(student => (student.course || "").trim().toLowerCase()).filter(Boolean));
        $("totalStudents").textContent = students.length;
        $("totalCourses").textContent = courses.size;
        $("latestStudent").textContent = students.length ? students[0].name : "None yet";
        const recent = $("recentStudents");
        recent.replaceChildren();
        if (!students.length) {
            recent.innerHTML = '<div class="empty-state">No student records yet. Add your first student.</div>';
            return;
        }
        students.slice(0, 5).forEach(student => {
            const row = document.createElement("div");
            row.className = "recent-row";
            const initials = (student.name || "S").trim().split(/\s+/).slice(0, 2).map(part => part[0]).join("").toUpperCase();
            row.innerHTML = `<span class="student-avatar">${escapeHtml(initials)}</span>
                <div class="recent-meta"><strong>${escapeHtml(student.name)}</strong><small>${escapeHtml(student.course)} · Age ${escapeHtml(student.age)}</small></div>
                <span class="course-chip">Student #${student.id}</span>`;
            recent.appendChild(row);
        });
    } catch (error) {
        $("recentStudents").innerHTML = `<div class="empty-state">${escapeHtml(error.message)}</div>`;
    }
}

document.addEventListener("click", event => {
    const link = event.target.closest("a[href]");
    if (!link) return;
    const url = new URL(link.href, window.location.origin);
    if (url.origin === window.location.origin && pageConfig[url.pathname]) {
        event.preventDefault();
        navigate(url.pathname);
    }
});

$("menuToggle").addEventListener("click", () => $("sidebar").classList.toggle("open"));
window.addEventListener("popstate", renderPage);
$("todayLabel").textContent = new Intl.DateTimeFormat("en-IN", {
    day: "numeric", month: "short", year: "numeric"
}).format(new Date());

renderPage();
if (window.lucide) lucide.createIcons();

// Subtle hover/tap feedback powered by Motion (the Framer Motion animation engine).
if (!reduceMotion) {
    document.querySelectorAll('.nav-link, .btn, .logout-button, .icon-action').forEach((element) => {
        element.addEventListener('mouseenter', () => animate(element, { y: -2, scale: 1.015 }, { duration: 0.18 }));
        element.addEventListener('mouseleave', () => animate(element, { y: 0, scale: 1 }, { duration: 0.22 }));
    });
    inView('.stat-card, .panel', (element) => {
        animate(element, { opacity: [0.65, 1], y: [12, 0] }, { duration: 0.42, ease: 'easeOut' });
    }, { amount: 0.12 });
}
