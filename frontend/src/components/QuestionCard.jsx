import { useState } from "react";
import { ArrowRight, Check, X } from "lucide-react";
import katex from "katex";
import "katex/dist/katex.min.css";
import { createAttempt } from "../api";

function FormulaText({ text }) {
    const parts = text.split(/(\$\$[\s\S]+?\$\$|\\\[[\s\S]+?\\\]|\\\(.+?\\\)|\$[^$\n]+?\$)/g);
    return <div className="math">{parts.map((part, index) => {
        if (index % 2 === 0) return part;
        const displayMode = part.startsWith("$$") || part.startsWith("\\[");
        const width = displayMode || part.startsWith("\\(") ? 2 : 1;
        const html = katex.renderToString(part.slice(width, -width), {
            displayMode, throwOnError: false, trust: false, maxSize: 10,
        });
        return <span key={index} dangerouslySetInnerHTML={{ __html: html }}/>;
    })}</div>;
}

function QuestionCard({ question, number, total, onSaved, onNext }) {
    const [showSolution, setShowSolution] = useState(false);
    const [status, setStatus] = useState("idle");

    async function handleAttempt(isCorrect) {
        setStatus("saving");
        try {
            await createAttempt(question.id, isCorrect);
            setStatus(isCorrect ? "right" : "wrong");
            onSaved(isCorrect);
        } catch {
            setStatus("error");
        }
    }

    const saved = status === "right" || status === "wrong";
    return (
        <article className="panel sheet">
            <div className="eyebrow">Question {number} of {total} · {question.difficulty}</div>
            <h2>{question.topic}</h2>
            <FormulaText text={question.question}/>
            <button className="outline" onClick={() => setShowSolution(!showSolution)} aria-expanded={showSolution}>
                {showSolution ? "Hide solution" : "Reveal solution"}
            </button>
            {showSolution && <section className="solution">
                <h3>Worked solution</h3>
                <FormulaText text={question.solution}/>
            </section>}
            <div role="status">
                {saved && <p>Attempt saved · Marked {status}</p>}
                {status === "saving" && <p>Saving…</p>}
                {status === "error" && <p>Couldn’t confirm the save. Check your connection and try again.</p>}
            </div>
            {showSolution && !saved && <div className="actions">
                <button disabled={status === "saving"} className="outline" onClick={() => handleAttempt(false)}>
                    <X size={17}/>Got it wrong
                </button>
                <button disabled={status === "saving"} className="primary" onClick={() => handleAttempt(true)}>
                    <Check size={17}/>Got it right
                </button>
            </div>}
            {saved && <button className="primary" onClick={onNext}>
                {number === total ? "View results" : "Next question"} <ArrowRight size={17}/>
            </button>}
        </article>
    );
}

export default QuestionCard;
