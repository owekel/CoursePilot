import { useState } from "react";
import { ArrowLeft, ArrowRight } from "lucide-react";
import QuestionCard from "./QuestionCard";

function PracticeSet({ practiceSet, onExit }) {
    const { course, questions, isReview, targetTopic, hasRetry } = practiceSet;
    const [results, setResults] = useState([]);
    const [index, setIndex] = useState(0);
    const complete = index === questions.length;
    const retryCount = hasRetry ? 1 : 0;
    const freshCount = questions.length - retryCount;
    const title = targetTopic ? `Targeted practice · ${targetTopic}` :
        isReview ? `Mistake review · ${course}` : course;
    return (
        <section className="study">
            <button onClick={onExit}><ArrowLeft size={16}/>Library</button>
            <h1>{title}</h1>
            {targetTopic && !complete && <p>{index < retryCount ? "Retry your missed question" : `New question ${index + 1 - retryCount} of ${freshCount}`}</p>}
            {practiceSet.start_page && <p>Pages {practiceSet.start_page}–{practiceSet.end_page} · {practiceSet.requested_difficulty} difficulty · {questions.filter(q => q.difficulty === "hard").length} hard</p>}
            <progress value={results.length} max={questions.length} aria-label="Questions rated"/>
            {complete ? (
                <section className="panel sheet">
                    <div className="eyebrow">Session complete</div>
                    {targetTopic ? (
                        <>
                            <h2>{results.slice(retryCount).filter(Boolean).length} of {freshCount} new questions marked right</h2>
                            {hasRetry && <p>Missed question retry: {results[0] ? "Marked right" : "Still needs review"}</p>}
                        </>
                    ) : <h2>{results.filter(Boolean).length} of {questions.length} marked right</h2>}
                    {isReview && <p>Questions you marked wrong are still in the review queue.</p>}
                    {!targetTopic && questions.map((question, i) =>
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
