
import { useEffect, useState } from "react";

const API = "http://127.0.0.1:8000";

function DocumentLibrary({
  selectedDocument,
  setSelectedDocument,
  refreshKey,
  onRefresh
}) {

  const [documents, setDocuments] = useState([]);
  const [error, setError] = useState("");
  const [deleting, setDeleting] = useState(false);

  useEffect(() => {

    const controller = new AbortController();

    async function loadDocuments() {

      try {
        const response = await fetch(
          `${API}/documents`,
          { signal: controller.signal }
        );

        if (!response.ok) {
          throw new Error("Could not load documents.");
        }

        const data = await response.json();

        setDocuments(data.documents);
        setError("");

      } catch (err) {

        if (err.name !== "AbortError") {
          setError(err.message);
        }
      }
    }

    loadDocuments();

    return () => controller.abort();

  }, [refreshKey]);


  async function deleteDocument(document) {

    const confirmed = window.confirm(
      `Delete ${document.filename} from the knowledge base?`
    );

    if (!confirmed) return;

    setDeleting(true);
    setError("");

    try {

      const response = await fetch(
        `${API}/documents/${document.document_id}`,
        { method: "DELETE" }
      );

      if (!response.ok) {
        throw new Error("Could not delete document.");
      }

      if (selectedDocument === document.document_id) {
        setSelectedDocument("");
      }

      onRefresh();

    } catch (err) {
      setError(err.message);

    } finally {
      setDeleting(false);
    }
  }


  return (

    <section className="document-library">

      <h2>Knowledge Base ({documents.length})</h2>

      <button type="button" onClick={onRefresh}>
        Refresh
      </button>

      {error && (
        <p className="error">{error}</p>
      )}

      {documents.length === 0 && (
        <p>No documents available.</p>
      )}

      {documents.map((document) => (

        <div
          className="document-row"
          key={document.document_id}
        >

          <div>
            <strong>{document.filename}</strong>
            <p>{document.chunks} indexed chunks</p>
          </div>

          <button
            className="delete-button"
            disabled={deleting}
            onClick={() => deleteDocument(document)}
          >
            Delete
          </button>

        </div>

      ))}

      <label htmlFor="document-select">
        Search within
      </label>

      <select
        id="document-select"
        value={selectedDocument}
        onChange={(event) =>
          setSelectedDocument(event.target.value)
        }
      >

        <option value="">All documents</option>

        {documents.map((document) => (

          <option
            key={document.document_id}
            value={document.document_id}
          >
            {document.filename}
          </option>

        ))}

      </select>

    </section>
  );
}

export default DocumentLibrary;
