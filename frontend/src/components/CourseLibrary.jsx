import { useEffect, useRef, useState } from "react";
import { createCourse, getCourses, getCourseMistakes, getCourseProgress } from "../api";
import PracticeSetList from "./PracticeSetList";

function CourseProgress({ courseId, sets }) {
    const [result, setResult] = useState(null);
    const [version, setVersion] = useState(0);

    useEffect(() => {
        const controller = new AbortController();
        getCourseProgress(courseId, controller.signal)
            .then(progress => setResult({ sets, progress }))
            .catch(() => {
                if (!controller.signal.aborted) setResult({ sets, error: true });
            });
        return () => controller.abort();
    }, [courseId, sets, version]);

    const current = result?.sets === sets ? result : null;
    return (
        <section className="panel sheet course-progress">
            <h2>Topic progress</h2>
            <p>Correct answers out of all inital attempts and retries.</p>
            {!current ? <p role="status">Loading progress…</p> : current.error ? (
                <div role="alert">
                    <p>Couldn’t load topic progress.</p>
                    <button onClick={() => { setResult(null); setVersion(v => v + 1); }}>Retry</button>
                </div>
            ) : current.progress.topics.length === 0 ? (
                <p>Record an attempt in this course to see your progress here.</p>
            ) : (
                <ul>{current.progress.topics.map(({ topic, correct, attempted }) => (
                    <li key={topic}>
                        <strong>{topic}</strong>
                        <span>
                            {correct} of {attempted} correct · {Math.round(100 * correct / attempted)}%
                        </span>
                    </li>
                ))}</ul>
            )}
        </section>
    );
}

function MistakeReview({ courseId, onStart }) {
    const request = useRef(null);
    const [status, setStatus] = useState("idle");

    useEffect(() => () => request.current?.abort(), []);

    async function startReview() {
        const controller = new AbortController();
        request.current = controller;
        setStatus("loading");
        try {
            const { course, questions } = await getCourseMistakes(courseId, controller.signal);
            if (controller.signal.aborted) return;
            if (questions.length === 0) {
                setStatus("empty");
                return;
            }
            onStart({ course: course.name, questions, isReview: true });
        } catch {
            if (!controller.signal.aborted) setStatus("error");
        }
    }

    return (
        <section className="panel sheet">
            <h2>Mistake review</h2>
            <p>Retry questions you last got wrong.</p>
            <button className="primary" onClick={startReview} disabled={status === "loading"}>
                {status === "loading" ? "Loading mistakes…" : "Review mistakes"}
            </button>
            {status === "empty" && <p role="status">No mistakes to review for this course.</p>}
            {status === "error" && <p role="alert">Couldn’t load mistakes. Try again.</p>}
        </section>
    );
}

export default function CourseLibrary({ sets, filter, setFilter, onSelected, onAssigned, onReview }) {
    const [courses, setCourses] = useState(null);
    const [listError, setListError] = useState(false);
    const [version, setVersion] = useState(0);
    const [formError, setFormError] = useState("");
    const [saving, setSaving] = useState(false);

    useEffect(() => {
        const controller = new AbortController();
        getCourses(controller.signal).then(setCourses).catch(() => {
            if (!controller.signal.aborted) setListError(true);
        });
        return () => controller.abort();
    }, [version]);

    async function addCourse(event) {
        event.preventDefault();
        const form = event.currentTarget;
        const name = new FormData(form).get("name").trim();
        if (!name) return;

        setSaving(true);
        setFormError("");
        try {
            const course = await createCourse(name);
            setCourses(previous => [...previous, course].sort((a, b) => a.name.localeCompare(b.name)));
            form.reset();
        } catch (error) {
            setFormError(error instanceof SyntaxError ? "Couldn’t create the course. Try again." : error.message);
        } finally {
            setSaving(false);
        }
    }

    const courseId = Number(filter);
    const visibleSets = sets.filter(set =>
        filter === "all" || set.course_id === (filter === "unassigned" ? null : courseId)
    );

    return (
        <>
            <h1>Your library</h1>
            <section className="panel course-controls">
                <label>Show sets
                    <select value={filter} onChange={event => setFilter(event.target.value)}>
                        <option value="all">All practice sets</option>
                        <option value="unassigned">Unassigned</option>
                        {courses?.map(course => <option value={course.id} key={course.id}>{course.name}</option>)}
                    </select>
                </label>
                <form onSubmit={addCourse}>
                    <label>Course name
                        <input name="name" placeholder="e.g. MATH 115" maxLength={100} required/>
                    </label>
                    <button className="primary" disabled={!courses || saving}>{saving ? "Adding…" : "Add course"}</button>
                </form>
                {formError && <p role="alert">{formError}</p>}
                {listError ? <p role="alert">Couldn’t load courses. <button onClick={() => {
                    setListError(false);
                    setVersion(v => v + 1);
                }}>Retry</button></p> : !courses && <p role="status">Loading courses…</p>}
            </section>
            {courseId > 0 && <CourseProgress key={courseId} courseId={courseId} sets={sets}/>}
            {courseId > 0 && <MistakeReview key={courseId} courseId={courseId} onStart={onReview}/>}
            <div className="section-title"><h2>Practice sets</h2></div>
            <PracticeSetList sets={visibleSets} courses={courses} onSelected={onSelected}
                onAssigned={onAssigned}
                emptyText={filter === "all" ? undefined : "No sets here. Use All practice sets to find and assign a set."}/>
        </>
    );
}
