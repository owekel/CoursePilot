import QuestionCard from "./QuestionCard";

function PracticeSet({ practiceSet }) {
    return (
        <div>
            <h2>{practiceSet.course}</h2>
            
            <p>
                Pages {practiceSet.start_page} - {practiceSet.end_page}
            </p>

            <p>
                Difficulty: {practiceSet.requested_difficulty}
            </p>

            <p>
                Questions: {practiceSet.questions.length}
            </p>

            <p>
                Hard Questions: {practiceSet.questions.filter(question => question.difficulty === "hard").length}
            </p>

            {practiceSet.questions.map((question, index) => (
                <QuestionCard
                    key={index}
                    question={question}
                    number={index + 1}
                />
            ))}
        </div>
    );
}

export default PracticeSet;