
import { useState } from "react";

function PdfUpload({ onUploaded }) {

  const [files, setFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [results, setResults] = useState([]);

  async function uploadFiles() {

    if (files.length === 0 || uploading) return;

    setUploading(true);
    setResults([]);

    for (const file of files) {

      const formData = new FormData();
      formData.append("file", file);

      try {

        const response = await fetch(
          "http://127.0.0.1:8000/upload",
          {
            method: "POST",
            body: formData
          }
        );

        const data = await response.json();

        if (!response.ok) {
          throw new Error(
            typeof data.detail === "string"
              ? data.detail
              : "Upload failed"
          );
        }

        setResults((previous) => [
          ...previous,
          {
            filename: file.name,
            success: true,
            message: `${data.chunks} chunks indexed`
          }
        ]);

      } catch (error) {

        setResults((previous) => [
          ...previous,
          {
            filename: file.name,
            success: false,
            message: error.message
          }
        ]);

      }
    }

    setUploading(false);
    onUploaded?.();
  }

  return (

    <section className="upload-section">

      <h2>Lecture materials</h2>

      <p>Upload PDFs to expand your knowledge base.</p>

      <input
        type="file"
        accept=".pdf,application/pdf"
        multiple
        disabled={uploading}
        onChange={(event) =>
          setFiles(Array.from(event.target.files))
        }
      />

      <button
        type="button"
        onClick={uploadFiles}
        disabled={uploading || files.length === 0}
      >
        {uploading ? "Indexing documents..." : "Upload PDFs"}
      </button>

      <div aria-live="polite">

        {results.map((result, index) => (

          <div
            key={index}
            className={
              result.success
                ? "upload-success"
                : "upload-error"
            }
          >
            <strong>{result.filename}</strong>
            <p>{result.message}</p>
          </div>

        ))}

      </div>

    </section>

  );
}

export default PdfUpload;
