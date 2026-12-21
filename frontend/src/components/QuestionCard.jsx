import { useState } from "react";

function QuestionCard({ question, number }) {
    const [showSolution, setShowSolution] = useState(false);

    return (
        <div>
            <h3>Question {number}</h3>

            <p>Topic: {question.topic}</p>
            <p>Difficulty: {question.difficulty}</p>
            <p>{question.question}</p>

            <button
                onClick={() => setShowSolution(!showSolution)}
            >
                {showSolution ? "Hide Solution" : "Reveal Solution"}
            </button>

            {showSolution && (
                <div>
                    <h4>Solution</h4>
                    <p>{question.solution}</p>
                </div>
            )}

            <hr />
        </div>
    );
}

export default QuestionCard;