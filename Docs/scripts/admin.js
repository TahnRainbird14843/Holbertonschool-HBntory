const usersTable = document.getElementById("users-table");
const branchSelect = document.getElementById("branch");
const createUserForm = document.getElementById("create-user-form");
const adminMessage = document.getElementById("admin-message");
const searchInput = document.getElementById("search-user");

let users = [];
let branches = [];

// Display a status message (errors are styled differently)
function showMessage(message, isError = false) {
    if (!adminMessage) {
        console.error(message);
        return;
    }

    adminMessage.textContent = message;
    adminMessage.classList.toggle("is-error", isError);
}

// API request helper
async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        credentials: "same-origin",
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }
    });

    // The session expired or the user is no longer an active admin.
    if (response.status === 401) {
        window.location.href = "/";
        throw new Error("Please log in again.");
    }

    let data = {};
    try {
        data = await response.json();
    } catch (error) {
        // Non-JSON body: fall through to the generic error below.
    }

    if (!response.ok) {
        throw new Error(data.error || "Something went wrong");
    }

    return data;
}

// Load branches
async function loadBranches() {
    try {
        branches = await apiRequest("/api/admin/branches");

        branchSelect.innerHTML = '<option value="">Unassigned</option>';

        branches.forEach(branch => {
            const option = document.createElement("option");

            option.value = branch.id;
            option.textContent = branch.name;

            branchSelect.appendChild(option);
        });

    } catch (error) {
        showMessage(error.message, true);
    }
}

// Load users
async function loadUsers() {
    try {
        users = await apiRequest("/api/admin/users");

        applySearch();
        updateStatistics();

    } catch (error) {
        showMessage(error.message, true);
    }
}

// Update dashboard statistics
function updateStatistics() {
    const deleted = users.filter(user => user.is_deleted);

    document.getElementById("total-users").textContent = users.length;
    document.getElementById("active-users").textContent =
        users.length - deleted.length;
    document.getElementById("deleted-users").textContent = deleted.length;
}

// Build a button for the actions column
function actionButton(label, handler, extraClass = "") {
    const button = document.createElement("button");

    button.type = "button";
    button.textContent = label;
    button.className = extraClass;
    button.addEventListener("click", handler);

    return button;
}

// Display users
function displayUsers(userList) {
    usersTable.innerHTML = "";

    if (userList.length === 0) {
        usersTable.innerHTML =
            '<tr><td colspan="5">No users found.</td></tr>';
        return;
    }

    userList.forEach(user => {
        const row = document.createElement("tr");

        const status = user.is_deleted ? "Deactivated" : "Active";
        const statusClass = user.is_deleted
            ? "status-deleted"
            : "status-active";

        row.innerHTML = `
            <td></td>
            <td></td>
            <td></td>
            <td class="${statusClass}"></td>
            <td class="user-actions"></td>
        `;

        // textContent keeps usernames and branch names from being parsed as HTML
        row.children[0].textContent = user.id;
        row.children[1].textContent = user.username;
        row.children[2].textContent = user.branch;
        row.children[3].textContent = status;

        // Only active common users can be edited
        if (!user.is_deleted && user.role === "user") {
            row.children[4].append(
                actionButton("Change branch", () => changeBranch(user.id)),
                actionButton("Change password", () => changePassword(user.id)),
                actionButton("Deactivate", () => deactivateUser(user.id), "danger")
            );
        }

        usersTable.appendChild(row);
    });
}

// Filter the list by the search box
function applySearch() {
    const searchTerm = searchInput.value.trim().toLowerCase();

    displayUsers(users.filter(user =>
        user.username.toLowerCase().includes(searchTerm)
    ));
}

searchInput.addEventListener("input", applySearch);

// Create common user
createUserForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;
    const branchId = branchSelect.value;

    try {
        await apiRequest("/api/admin/users", {
            method: "POST",
            body: JSON.stringify({
                username: username,
                password: password,
                branch_id: branchId ? Number(branchId) : null
            })
        });

        showMessage("User created successfully.");
        createUserForm.reset();
        await loadUsers();

    } catch (error) {
        showMessage(error.message, true);
    }
});

// Change branch
async function changeBranch(userId) {
    const user = users.find(user => user.id === userId);

    if (!user) {
        showMessage("User not found.", true);
        return;
    }

    const branchOptions = [
        "0: Unassigned",
        ...branches.map(branch => `${branch.id}: ${branch.name}`)
    ].join("\n");

    const input = prompt(
        `Select a branch ID:\n${branchOptions}`,
        user.branch_id ?? "0"
    );

    if (input === null) return;

    const selectedId = input.trim() === "" || input.trim() === "0"
        ? null
        : Number(input);

    if (
        selectedId !== null &&
        (!Number.isInteger(selectedId) ||
         !branches.some(branch => branch.id === selectedId))
    ) {
        showMessage("Invalid branch ID.", true);
        return;
    }

    try {
        await apiRequest(`/api/admin/users/${userId}/branch`, {
            method: "PUT",
            body: JSON.stringify({
                branch_id: selectedId
            })
        });

        showMessage("Branch updated successfully.");
        await loadUsers();

    } catch (error) {
        showMessage(error.message, true);
    }
}

// Change password
async function changePassword(userId) {
    const password = prompt(
        "Enter the new password (at least 8 characters):"
    );

    if (password === null) return;

    if (password.length < 8) {
        showMessage("Password must be at least 8 characters.", true);
        return;
    }

    const confirmPassword = prompt("Confirm the new password:");

    if (confirmPassword === null) return;

    if (password !== confirmPassword) {
        showMessage("Passwords do not match.", true);
        return;
    }

    try {
        await apiRequest(`/api/admin/users/${userId}/password`, {
            method: "PUT",
            body: JSON.stringify({ password })
        });

        showMessage("Password updated successfully.");

    } catch (error) {
        showMessage(error.message, true);
    }
}

// Soft-delete user
async function deactivateUser(userId) {
    const confirmed = confirm(
        "Deactivate this user? They will no longer be able to log in. " +
        "Stock records are not affected."
    );

    if (!confirmed) return;

    try {
        await apiRequest(`/api/admin/users/${userId}`, {
            method: "DELETE"
        });

        showMessage("User deactivated successfully.");
        await loadUsers();

    } catch (error) {
        showMessage(error.message, true);
    }
}

// Start dashboard
async function initialiseAdmin() {
    await loadBranches();
    await loadUsers();
}

initialiseAdmin();