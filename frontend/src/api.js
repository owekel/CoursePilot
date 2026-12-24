const BASE_URL = "http://127.0.0.1:8000";

export async function generatePracticeSet(
    selectedFile,
    startPage,
    endPage,
    numQuestions,
    difficulty
) {
    const formData = new FormData();

    formData.append("pdf", selectedFile);
    formData.append("start_page", startPage);
    formData.append("end_page", endPage);
    formData.append("num_questions", numQuestions);
    formData.append("difficulty", difficulty);

    const response = await fetch(
        `${BASE_URL}/practice-sets/generate`,
        {
            method: "POST",
            body: formData
        }
    );

    if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(typeof error.detail === "string" ? error.detail : "Generation failed. Check the PDF and try again.");
    }

    return await response.json();
}


export async function getPracticeSets(signal) {
    const response = await fetch(
        `${BASE_URL}/practice-sets`, { signal }
    );

    if (!response.ok) {
        throw new Error("Failed to load practice sets");
    }

    return await response.json();
}


export async function getPracticeSet(id) {
    const response = await fetch(
        `${BASE_URL}/practice-sets/${id}`
    );

    if (!response.ok) {
        throw new Error("Failed to load practice set");
    }

    return await response.json();
}

export async function createAttempt(questionId, isCorrect) {
    const response = await fetch(`${BASE_URL}/attempts`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            question_id: questionId,
            is_correct: isCorrect,
        }),
    });

    if (!response.ok) {
        throw new Error("Failed to save attempt");
    }

    return response.json();
}

export async function createSample() {
    const response = await fetch(`${BASE_URL}/practice-sets/sample`, { method: "POST" });
    if (!response.ok) throw new Error("Could not create the sample set.");
    return response.json();
}
