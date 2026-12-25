const BASE_URL = "http://127.0.0.1:8000";

export async function generatePracticeSet(
    selectedFile,
    startPage,
    endPage,
    numQuestions,
    difficulty,
    target
) {
    const formData = new FormData();

    formData.append("pdf", selectedFile);
    formData.append("start_page", startPage);
    formData.append("end_page", endPage);
    formData.append("num_questions", numQuestions);
    formData.append("difficulty", difficulty);
    if (target) {
        formData.append("target_topic", target.recommendation.topic);
        formData.append("course_id", target.course.id);
    }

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

async function courseRequest(path, options) {
    const response = await fetch(`${BASE_URL}${path}`, options);
    const data = await response.json();
    if (!response.ok) {
        throw new Error(typeof data.detail === "string" ? data.detail : "The request failed. Try again.");
    }
    return data;
}

export function getCourses(signal) {
    return courseRequest("/courses", { signal });
}

export function createCourse(name) {
    return courseRequest("/courses", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name }),
    });
}

export function assignPracticeSet(id, courseId) {
    return courseRequest(`/practice-sets/${id}/course`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ course_id: courseId }),
    });
}

export function getCourseProgress(id, signal) {
    return courseRequest(`/courses/${id}/progress`, { signal });
}

export function getCourseMistakes(id, signal) {
    return courseRequest(`/courses/${id}/mistakes`, { signal });
}

export function getTargetedPractice(id, signal) {
    return courseRequest(`/courses/${id}/targeted-practice`, { signal });
}
