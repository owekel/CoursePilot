import { useState } from "react";
import { generatePracticeSet } from "../api";

function GenerateForm({ onGenerated, target }) {
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState("");
    const recommendation = target?.recommendation;
    const countNeeded = recommendation ? 2 - recommendation.fresh_questions.length : null;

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
            const data = await generatePracticeSet(
                pdf, start, end, countNeeded ?? form.get("count"), form.get("difficulty"), target,
            );
            onGenerated(recommendation ? {
                course: target.course.name,
                targetTopic: recommendation.topic,
                hasRetry: Boolean(recommendation.retry_question),
                questions: [
                    recommendation.retry_question,
                    ...recommendation.fresh_questions,
                    ...data.practice_set.questions,
                ].filter(Boolean),
            } : data.practice_set);
        } catch (err) {
            setError(err.message);
        } finally {
            setIsLoading(false);
        }
    }

    return (
        <section className="study">
            <h1>{recommendation ? `Generate practice · ${recommendation.topic}` : "New practice set"}</h1>
            <form className="panel sheet" onSubmit={handleSubmit}>
                {recommendation && <p>
                    {target.course.name} · {countNeeded} new {countNeeded === 1 ? "question" : "questions"}.
                    {" "}Choose pages that cover {recommendation.topic}.
                </p>}
                <label>Course PDF · up to 20 MB
                    <input name="pdf" type="file" accept=".pdf" required />
                </label>
                <p>Choose up to 10 consecutive pages. CoursePilot sends images of those pages to Gemini for generation.</p>
                <div className="fields">
                    <label>First page<input name="start" type="number" min="1" defaultValue="1" required/></label>
                    <label>Last page<input name="end" type="number" min="1" defaultValue="1" required/></label>
                    {!recommendation && <label>Questions<input name="count" type="number" min="1" max="10" defaultValue="5" required/></label>}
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
