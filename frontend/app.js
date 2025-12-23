async function uploadFile() {
  const apiKey = document.getElementById("apiKey").value;
  const fileInput = document.getElementById("fileInput");
  const output = document.getElementById("output");

  if (!apiKey || fileInput.files.length === 0) {
    alert("API key and file are required");
    return;
  }

  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  output.textContent = "Processing...";

  try {
    const response = await fetch("http://127.0.0.1:8000/v1/file-to-text", {
      method: "POST",
      headers: {
        "X-API-Key": apiKey
      },
      body: formData
    });

    const data = await response.json();
    output.textContent = JSON.stringify(data, null, 2);

  } catch (error) {
    output.textContent = "Error: " + error.message;
  }
}
