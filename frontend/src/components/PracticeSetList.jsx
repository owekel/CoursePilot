import { ArrowUpRight, BookOpen } from "lucide-react";

function PracticeSetList({ sets, onSelected }) {
    if (!sets.length) {
        return <div className="empty">Start the sample or create a set from a PDF. Your sets will appear here.</div>;
    }
    return (
        <section className="panel">
            {sets.map(set => (
                <button key={set.id} className="row" onClick={() => onSelected(set.id)}>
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
            ))}
        </section>
    );
}

export default PracticeSetList;
