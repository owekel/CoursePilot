import { useState } from "react";
import { ArrowUpRight, BookOpen } from "lucide-react";
import { assignPracticeSet } from "../api";

function CoursePicker({ set, courses, onAssigned }) {
    const [status, setStatus] = useState("");
    const [saving, setSaving] = useState(false);

    async function assign(event) {
        const courseId = event.target.value === "" ? null : Number(event.target.value);
        setSaving(true);
        setStatus("Saving…");
        try {
            const result = await assignPracticeSet(set.id, courseId);
            onAssigned(result.id, result.course_id);
            setStatus("Saved");
        } catch {
            setStatus("Couldn’t save the course assignment. Try again.");
        } finally {
            setSaving(false);
        }
    }

    return (
        <div className="course-picker">
            <label>Assign course
                <select aria-label={`Assign course for ${set.course}`} value={set.course_id ?? ""}
                    disabled={saving} onChange={assign}>
                    <option value="">Unassigned</option>
                    {courses.map(course => <option key={course.id} value={course.id}>{course.name}</option>)}
                </select>
            </label>
            <small role="status">{status}</small>
        </div>
    );
}

function PracticeSetList({ sets, courses, onSelected, onAssigned, emptyText }) {
    if (!sets.length) {
        return <div className="empty">{emptyText ?? "Start the sample or create a set from a PDF. Your sets will appear here."}</div>;
    }
    return (
        <section className="panel set-list">
            {sets.map(set => (
                <div key={set.id} className="set-row">
                    <button className="row" onClick={() => onSelected(set.id)}>
                        <span className="icon"><BookOpen size={21}/></span>
                        <span className="details">
                            <strong>{set.course}</strong>
                            <small>{[
                                set.start_page && `Pages ${set.start_page}–${set.end_page}`,
                                set.requested_count && `${set.requested_count} question${set.requested_count === 1 ? "" : "s"}`,
                                set.requested_difficulty,
                            ].filter(Boolean).join("  ·  ")}</small>
                        </span>
                        <small>{set.created_at?.slice(0, 10)}</small>
                        <ArrowUpRight size={19}/>
                    </button>
                    {courses?.length > 0 && <CoursePicker set={set} courses={courses} onAssigned={onAssigned}/>}
                </div>
            ))}
        </section>
    );
}

export default PracticeSetList;
