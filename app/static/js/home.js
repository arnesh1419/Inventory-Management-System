// get elements
const showAddBtn = document.getElementById("showAddFormBtn");
const addForm = document.getElementById("addForm");
const saveBtn = document.getElementById("saveLocationBtn");
const cancelBtn = document.getElementById("cancelAddBtn");
const input = document.getElementById("locationName");
const msg = document.getElementById("msg");
const list = document.getElementById("locationList");

// modal parts
const editModal = new bootstrap.Modal(document.getElementById("editModal"));
const editInput = document.getElementById("editLocationName");
const saveEditBtn = document.getElementById("saveEditBtn");
const editMsg = document.getElementById("editMsg");
let editId = null;

// add form
showAddBtn.addEventListener("click", () => {
  addForm.style.display = "block";
  showAddBtn.style.display = "none";
});

// cancel add
cancelBtn.addEventListener("click", () => {
  addForm.style.display = "none";
  showAddBtn.style.display = "inline-block";
  input.value = "";
  msg.textContent = "";
});


// save location
saveBtn.addEventListener("click", () => {
  const name = input.value.trim();
  if (name === "") {
    msg.textContent = "Please enter a location name.";
    return;
  }

  fetch("/api/add_location", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({location_name: name})
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      const div = document.createElement("div");
      div.className = "col-md-4 mb-3";
      div.innerHTML = `
        <div class="card text-center p-3 shadow-sm" data-id="${data.id}">
          <h5 class="card-title locationName">${data.location_name}</h5>
          <a href="/location/${data.id}" class="btn btn-outline-primary btn-sm mt-2">View</a>
          <button class="btn btn-outline-warning btn-sm mt-2 editLocationBtn">Edit</button>
        </div>`;
      list.appendChild(div);

      input.value = "";
      msg.textContent = "";
      addForm.style.display = "none";
      showAddBtn.style.display = "inline-block";
    } else {
      msg.textContent = data.error || "Error adding location.";
    }
  })
  .catch(() => msg.textContent = "Something went wrong.");
});

// edit location
list.addEventListener("click", e => {
  if (e.target.classList.contains("editLocationBtn")) {
    const card = e.target.closest(".card");
    editId = card.dataset.id;
    editInput.value = card.querySelector(".locationName").textContent;
    editMsg.textContent = "";
    editModal.show();
  }
});

// save edit
saveEditBtn.addEventListener("click", () => {
  const name = editInput.value.trim();
  if (name === "") {
    editMsg.textContent = "Name cannot be empty.";
    return;
  }

  fetch(`/api/update_location/${editId}`, {
    method: "PUT",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({location_name: name})
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      const card = document.querySelector(`.card[data-id="${editId}"]`);
      card.querySelector(".locationName").textContent = data.location_name;
      editModal.hide();
    } else {
      editMsg.textContent = data.error || "Error updating.";
    }
  })
  .catch(() => editMsg.textContent = "Error while updating.");
});

// scroll to about
document.querySelectorAll("#scrollBtn").forEach(btn => {
  btn.addEventListener("click", () => {
    document.getElementById("features").scrollIntoView({ behavior: "smooth" });
  });
});
