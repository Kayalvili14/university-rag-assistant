
import { useState } from "react";
import "./App.css";
import PdfUpload from "./PdfUpload";
import DocumentLibrary from "./DocumentLibrary";
function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [selectedDocument, setSelectedDocument] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  function refreshDocuments() {
   setRefreshKey((previous) => previous + 1);
  }
  
async function handleSubmit(event) {
  event.preventDefault();

  const currentQuestion = question.trim();

  if (!currentQuestion || loading) return;

  setMessages((previous) => [
    ...previous,
    {
      role: "user",
      content: currentQuestion
    }
  ]);

  setQuestion("");
  setLoading(true);
  setError("");

  try {
    const response = await fetch(
      "http://127.0.0.1:8000/ask",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          question: currentQuestion,
          document_id: selectedDocument || null
        })
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : "Failed to generate an answer."
      );
    }

    setMessages((previous) => [
      ...previous,
      {
        role: "assistant",
        content: data.answer,
        sources: data.sources
      }
    ]);

  } catch (err) {
    setError(err.message);

  } finally {
    setLoading(false);
  }
}

  return (
    <div className="app">

      <header className="header">
        <h1>University Study Assistant</h1>
        <p>AI-powered academic assistant</p>
      </header>
      <PdfUpload onUploaded={refreshDocuments} />

     <DocumentLibrary
         selectedDocument={selectedDocument}
         setSelectedDocument={setSelectedDocument}
          refreshKey={refreshKey}
         onRefresh={refreshDocuments}
      />

      <main className="chat">

        {messages.length === 0 && (
          <div className="welcome">
            <h2>How can I help you study?</h2>
            <p>
              Ask a question about your lecture materials.
            </p>
          </div>
        )}

        {messages.map((message, index) => (
          <article
            key={index}
            className={`message ${message.role}`}
          >
            <strong>
              {message.role === "user"
                ? "You"
                : "Study Assistant"}
            </strong>

            <p>{message.content}</p>

            {message.sources?.length > 0 && (
              <div className="sources">
                <h4>Retrieved sources</h4>

                <ul>
                  {message.sources.map((source, i) => (
                    <li key={i}>{source}</li>
                  ))}
                </ul>
              </div>
            )}
          </article>
        ))}

        {loading && (
          <p className="loading">
            Searching lectures and generating an answer...
          </p>
        )}

        {error && (
          <p className="error" role="alert">{error}</p>
        )}

      </main>

      <form className="question-form" onSubmit={handleSubmit}>

        <textarea
          value={question}
          onChange={(event) =>
            setQuestion(event.target.value)
          }
          placeholder="Ask a question about your lecture..."
          maxLength={2000}
          rows={2}
          aria-label="Your question"
          required
        />

        <button
          type="submit"
          disabled={loading || !question.trim()}
        >
          {loading ? "Processing..." : "Send"}
        </button>

      </form>
    </div>
  );
}

export default App;
