import { useState } from "react";
import GenerateForm from "./components/GenerateForm";
import PracticeSet from "./components/PracticeSet";
import PracticeSetList from "./components/PracticeSetList";

function App() {
    const [practiceSet, setPracticeSet] = useState(null);

    return (
        <div>
            <h1>CoursePilot</h1>
            <p>Generate practice questions from your course notes.</p>

            <GenerateForm onGenerated={setPracticeSet} />

            <PracticeSetList onSelected={setPracticeSet} />

            {practiceSet && (
                <PracticeSet practiceSet={practiceSet} />
            )}
        </div>
    );
}

export default App;