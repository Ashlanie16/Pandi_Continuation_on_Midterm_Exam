const api = "http://127.0.0.1:8000";

// the JWT is kept in localStorage so you stay logged in between pages
function auth() {
  return { headers: { Authorization: "Bearer " + localStorage.getItem("token") } };
}

function show(text) {
  document.getElementById("message").innerHTML = text;
}

// shows the reason the server gave for an error
function showError(error) {
  const response = error.response;
  if (!response) {
    show("Cannot reach the server. Check that it is running.");
  } else if (response.status === 401) {
    show(response.data.detail + ". <a href='login.html'>Go to log in</a>");
  } else if (response.data.detail) {
    show(response.data.detail);
  } else {
    show("Something went wrong. Try again.");
  }
}

function getAccount() {
  return {
    username: document.getElementById("username").value,
    password: document.getElementById("password").value
  };
}

// ===== sign up, log in, log out =====
async function signup() {
  try {
    const response = await axios.post(api + "/signup", getAccount());
    show(response.data.message);
  } catch (error) {
    showError(error);
  }
}

async function login() {
  try {
    const response = await axios.post(api + "/login", getAccount());
    show(response.data.message);
    if (response.data.token) {
      localStorage.setItem("token", response.data.token);
      document.getElementById("next").innerHTML = "<a href='feed.html'>Go to your feed</a>";
    }
  } catch (error) {
    showError(error);
  }
}

function logout() {
  localStorage.removeItem("token");
  show("Logged out");
}

// ===== posts =====
async function loadPosts(onlyMine) {
  try {
    const response = await axios.get(api + "/posts/", auth());
    const posts = response.data.posts;
    let html = "";
    // newest first
    for (let i = posts.length - 1; i >= 0; i--) {
      const post = posts[i];
      if (onlyMine && !post.mine) {
        continue;
      }
      html += "<div class='card'><h3>" + post.author + "</h3>";
      html += "<p>" + post.text + "</p>";
      html += "<button onclick='likePost(" + post.id + ", " + onlyMine + ")'>Like (" + post.likes + ")</button>";
      if (post.mine) {
        html += "<button onclick='deletePost(" + post.id + ", " + onlyMine + ")'>Delete</button>";
      }
      html += "</div>";
    }
    document.getElementById("posts").innerHTML = html;
  } catch (error) {
    showError(error);
  }
}

async function createPost() {
  const data = {
    text: document.getElementById("text").value,
    anonymous: document.getElementById("anonymous").checked
  };
  try {
    const response = await axios.post(api + "/posts/", data, auth());
    show(response.data.message);
    loadPosts(false);
  } catch (error) {
    showError(error);
  }
}

async function likePost(id, onlyMine) {
  try {
    await axios.post(api + "/posts/" + id + "/like", {}, auth());
    loadPosts(onlyMine);
  } catch (error) {
    showError(error);
  }
}

async function deletePost(id, onlyMine) {
  try {
    await axios.delete(api + "/posts/" + id, auth());
    loadPosts(onlyMine);
  } catch (error) {
    showError(error);
  }
}

// ===== profile and settings =====
async function loadProfile() {
  try {
    const response = await axios.get(api + "/me", auth());
    document.getElementById("name").innerHTML = response.data.username;
    document.getElementById("bio").value = response.data.bio;
  } catch (error) {
    showError(error);
  }
}

async function loadSettings() {
  try {
    const response = await axios.get(api + "/me", auth());
    document.getElementById("private").checked = response.data.private;
  } catch (error) {
    showError(error);
  }
}

async function saveBio() {
  const data = { bio: document.getElementById("bio").value };
  try {
    const response = await axios.put(api + "/me/bio", data, auth());
    show(response.data.message);
  } catch (error) {
    showError(error);
  }
}

async function savePrivacy() {
  const data = { private: document.getElementById("private").checked };
  try {
    const response = await axios.put(api + "/me/privacy", data, auth());
    show(response.data.message);
  } catch (error) {
    showError(error);
  }
}

async function deleteMyPosts() {
  if (!document.getElementById("sure").checked) {
    show("Tick 'I am sure' first");
    return;
  }
  try {
    const response = await axios.delete(api + "/me/posts", auth());
    show(response.data.message);
  } catch (error) {
    showError(error);
  }
}

async function deleteAccount() {
  if (!document.getElementById("sure").checked) {
    show("Tick 'I am sure' first");
    return;
  }
  try {
    const response = await axios.delete(api + "/me", auth());
    localStorage.removeItem("token");
    show(response.data.message);
  } catch (error) {
    showError(error);
  }
}
