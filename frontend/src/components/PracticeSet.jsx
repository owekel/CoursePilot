import { useState } from "react";
import { ArrowLeft, ArrowRight } from "lucide-react";
import QuestionCard from "./QuestionCard";

function PracticeSet({ practiceSet, onExit }) {
    const { course, questions, isReview } = practiceSet;
    const [results, setResults] = useState([]);
    const [index, setIndex] = useState(0);
    const complete = index === questions.length;
    return (
        <section className="study">
            <button onClick={onExit}><ArrowLeft size={16}/>Library</button>
            <h1>{isReview ? `Mistake review · ${course}` : course}</h1>
            {practiceSet.start_page && <p>Pages {practiceSet.start_page}–{practiceSet.end_page} · {practiceSet.requested_difficulty} difficulty · {questions.filter(q => q.difficulty === "hard").length} hard</p>}
            <progress value={results.length} max={questions.length} aria-label="Questions rated"/>
            {complete ? (
                <section className="panel sheet">
                    <div className="eyebrow">Session complete</div>
                    <h2>{results.filter(Boolean).length} of {questions.length} marked right</h2>
                    {isReview && <p>Questions you marked wrong are still in the review queue.</p>}
                    {questions.map((question, i) =>
                        <p key={question.id}>{i + 1}. {question.topic} · {results[i] ? "Correct" : "Review"}</p>
                    )}
                    <button className="primary" onClick={onExit}>Back to library <ArrowRight size={17}/></button>
                </section>
            ) : (
                <QuestionCard key={questions[index].id} question={questions[index]}
                    number={index + 1} total={questions.length}
                    onSaved={correct => setResults(previous => [...previous, correct])}
                    onNext={() => setIndex(index + 1)}/>
            )}
        </section>
    );
}

export default PracticeSet;
