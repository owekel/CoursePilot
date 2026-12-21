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
        const error = await response.json();
        throw new Error(error.detail || "Generation failed");
    }

    return await response.json();
}


export async function getPracticeSets() {
    const response = await fetch(
        `${BASE_URL}/practice-sets`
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