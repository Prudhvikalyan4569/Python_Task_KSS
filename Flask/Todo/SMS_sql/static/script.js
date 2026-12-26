const fields = ['name', 'age', 'course', 'marks'];
const byId = id => document.getElementById(id);
let editingId = null;

async function api(url, method = 'GET', body) {
    const response = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: body && JSON.stringify(body)
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Request failed');
    return data;
}

async function run(action) {
    byId('statusMessage').textContent = '';
    try { await action(); }
    catch (e) { byId('statusMessage').textContent = e.message; }
}

function resetForm() {
    editingId = null;
    byId('studentForm').reset();
    byId('saveButton').textContent = 'Add student';
    byId('cancelButton').hidden = true;
}

function button(label, className, onClick) {
    const b = document.createElement('button');
    b.className = 'icon-btn ' + className;
    b.textContent = label;
    b.onclick = onClick;
    return b;
}

async function loadStudents() {
    const students = await api('/students');
    const list = byId('studentList');
    list.replaceChildren();
    if (!students.length) list.textContent = 'No students yet. Add the first one above.';
    for (const s of students) {
        const item = document.createElement('li');
        item.className = 'task-item';
        const info = document.createElement('span');
        info.className = 'task-text';
        info.textContent = `${s.id}. ${s.name}`;
        const detail = document.createElement('small');
        detail.textContent = `Age ${s.age}, ${s.course}, marks ${s.marks}`;
        info.append(detail);
        item.append(info,
            button('Edit', 'edit-btn', () => {
                editingId = s.id;
                fields.forEach(f => byId(f).value = s[f]);
                byId('saveButton').textContent = 'Save changes';
                byId('cancelButton').hidden = false;
                byId('name').focus();
            }),
            button('Delete', 'delete-btn', () => {
                if (!confirm(`Delete ${s.name}?`)) return;
                run(async () => {
                    await api(`/students/${s.id}`, 'DELETE');
                    if (editingId === s.id) resetForm();
                    await loadStudents();
                });
            }));
        list.append(item);
    }
}

byId('studentForm').onsubmit = event => {
    event.preventDefault();
    const student = Object.fromEntries(fields.map(f => [f, byId(f).value]));
    run(async () => {
        const url = editingId === null ? '/students' : `/students/${editingId}`;
        await api(url, editingId === null ? 'POST' : 'PUT', student);
        resetForm();
        await loadStudents();
    });
};
byId('cancelButton').onclick = resetForm;
run(loadStudents);
