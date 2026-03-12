.catch(error => {
    console.error(error)
    alert("Server error")
}) const API = "http://127.0.0.1:5000"

function register() {

    let name = document.getElementById("name").value
    let email = document.getElementById("email").value
    let password = document.getElementById("password").value

    fetch(API + "/api/user/register", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name, email, password })
        })
        .then(res => res.json())
        .then(data => {
            alert("Registered Successfully")
            window.location = "/"
        })

}

function login() {

    let email = document.getElementById("email").value
    let password = document.getElementById("password").value

    fetch(API + "/api/user/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        })
        .then(res => res.json())
        .then(data => {

            if (data.token) {

                localStorage.setItem("token", data.token)

                window.location = "/dashboard"

            } else {

                alert("Login Failed")

            }

        })

}

function logout() {

    localStorage.removeItem("token")

    window.location = "/"

}

function uploadFile() {

    let file = document.getElementById("fileInput").files[0]

    let formData = new FormData()

    formData.append("file", file)

    fetch(API + "/api/file/upload", {
            method: "POST",
            headers: {
                "Authorization": "Bearer " + localStorage.getItem("token")
            },
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            alert("File uploaded")
            loadFiles()
        })

}

function loadFiles() {

    fetch(API + "/api/file/list", {
            headers: {
                "Authorization": "Bearer " + localStorage.getItem("token")
            }
        })
        .then(res => res.json())
        .then(data => {

            let list = document.getElementById("fileList")

            list.innerHTML = ""

            data.files.forEach(file => {

                let li = document.createElement("li")

                li.innerHTML = file.filename +
                    ` <button onclick="downloadFile('${file._id}')">Download</button>`

                list.appendChild(li)

            })

        })

}

function downloadFile(id) {

    fetch(API + "/api/file/download/" + id, {
            headers: {
                "Authorization": "Bearer " + localStorage.getItem("token")
            }
        })
        .then(res => res.blob())
        .then(blob => {

            let url = window.URL.createObjectURL(blob)

            let a = document.createElement("a")

            a.href = url
            a.download = "file"

            a.click()

        })

}

if (window.location.pathname == "/dashboard") {

    loadFiles()

}