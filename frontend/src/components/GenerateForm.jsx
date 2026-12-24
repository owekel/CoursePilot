import { useState } from "react";
import { generatePracticeSet } from "../api";

function GenerateForm({ onGenerated }) {
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState("");

    async function handleSubmit(event) {
        event.preventDefault();
        const form = new FormData(event.currentTarget);
        const pdf = form.get("pdf");
        const start = Number(form.get("start"));
        const end = Number(form.get("end"));
        if (end < start || end - start >= 10) {
            setError("Choose 1–10 consecutive pages in ascending order.");
            return;
        }
        if (pdf.size > 20 * 1024 * 1024) {
            setError("Choose a PDF up to 20 MB.");
            return;
        }
        setIsLoading(true);
        setError("");
        try {
            const data = await generatePracticeSet(pdf, start, end, form.get("count"), form.get("difficulty"));
            onGenerated(data.practice_set);
        } catch (err) {
            setError(err.message);
        } finally {
            setIsLoading(false);
        }
    }

    return (
        <section className="study">
            <h1>New practice set</h1>
            <form className="panel sheet" onSubmit={handleSubmit}>
                <label>Course PDF · up to 20 MB
                    <input name="pdf" type="file" accept=".pdf" required />
                </label>
                <p>Choose up to 10 consecutive pages. CoursePilot sends images of those pages to Gemini for generation.</p>
                <div className="fields">
                    <label>First page<input name="start" type="number" min="1" defaultValue="1" required/></label>
                    <label>Last page<input name="end" type="number" min="1" defaultValue="1" required/></label>
                    <label>Questions<input name="count" type="number" min="1" max="10" defaultValue="5" required/></label>
                    <label>Difficulty
                        <select name="difficulty" defaultValue="medium">
                            {["easy", "medium", "hard", "mixed"].map(level =>
                                <option key={level} value={level}>{level}</option>)}
                        </select>
                    </label>
                </div>
                {error && <p role="alert">{error}</p>}
                <button className="primary" disabled={isLoading}>
                    {isLoading ? "Generating…" : "Generate questions"}
                </button>
            </form>
        </section>
    );
}

export default GenerateForm;
