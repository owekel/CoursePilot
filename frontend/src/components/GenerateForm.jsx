
import { generatePracticeSet } from "../api";
import { useState } from "react";

function GenerateForm({ onGenerated }) {
    const [selectedFile, setSelectedFile] = useState(null);
    const [difficulty, setDifficulty] = useState("medium");
    const [numQuestions, setNumQuestions] = useState(5);
    const [startPage, setStartPage] = useState(1);
    const [endPage, setEndPage] = useState(1);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState(null);

async function handleSubmit(event) {
    event.preventDefault();

    setIsLoading(true);
    setError(null);
    onGenerated(null);

    try {
        const data = await generatePracticeSet(
            selectedFile,
            startPage,
            endPage,
            numQuestions,
            difficulty
        );

        onGenerated(data.practice_set);

    } catch (err) {
        setError(err.message);

    } finally {
        setIsLoading(false);
    }
}

    return (
        <form onSubmit={handleSubmit}>
            <div>
                <label>Upload PDF</label>
                <input
                    type="file"
                    accept=".pdf"
                    onChange={(event) =>
                        setSelectedFile(event.target.files[0] ?? null)
                    }
                    required
                />
            </div>

            <div>
                <label>Difficulty</label>
                <select
                    value={difficulty}
                    onChange={(event) =>
                        setDifficulty(event.target.value)
                    }
                >
                    <option value="easy">Easy</option>
                    <option value="medium">Medium</option>
                    <option value="hard">Hard</option>
                    <option value="mixed">Mixed</option>
                </select>
            </div>

            <div>
                <label>Number of questions</label>
                <input
                    type="number"
                    min="1"
                    value={numQuestions}
                    onChange={(event) =>
                        setNumQuestions(event.target.value)
                    }
                    required
                />
            </div>

            <div>
                <label>Start Page</label>
                <input
                    type="number"
                    min="1"
                    value={startPage}
                    onChange={(event) =>
                        setStartPage(event.target.value)
                    }
                    required
                />
            </div>

            <div>
                <label>End Page</label>
                <input
                    type="number"
                    min="1"
                    value={endPage}
                    onChange={(event) =>
                        setEndPage(event.target.value)
                    }
                    required
                />
            </div>

            <button type="submit" disabled={isLoading}>
                {isLoading ? "Generating..." : "Generate Questions"}
            </button>

            {error && <p>{error}</p>}
            
        </form>
    );
}

export default GenerateForm;