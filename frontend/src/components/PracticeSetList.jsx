import { useState, useEffect } from "react";
import { getPracticeSets, getPracticeSet } from "../api";

function PracticeSetList({ onSelected }) {
    const [sets, setSets] = useState([]);
    const [error, setError] = useState(null);
    const [isLoading, setIsLoading] = useState(true);

    useEffect(() => {
        async function loadSets() {
            try {
                const data = await getPracticeSets();
                setSets(data);
            } catch (err) {
                setError(err.message);
            } finally {
                setIsLoading(false);
            }
        }

        loadSets();
    }, []);

    async function handleSelect(id) {
        setError(null);

        try {
            const data = await getPracticeSet(id);
            onSelected(data);
        } catch (err) {
            setError(err.message);
        }
    }

    return (
        <div>
            <h2>Saved Practice Sets</h2>

            {isLoading && <p>Loading practice sets...</p>}

            {error && <p>{error}</p>}

            {sets.map((set) => (
                <div key={set.id}>
                    <p>{set.course}</p>
                    <p>Pages {set.start_page} - {set.end_page}</p>
                    <p>Difficulty: {set.requested_difficulty}</p>

                    <button onClick={() => handleSelect(set.id)}>
                        Open Practice Set
                    </button>

                    <hr />
                </div>
            ))}
        </div>
    );
}

export default PracticeSetList;